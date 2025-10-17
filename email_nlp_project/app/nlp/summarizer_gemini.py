import os, json, base64, requests, re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY in .env")

# Configure Gemini client and initialize the generative model
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(GEMINI_MODEL)

SYSTEM_PROMPT = """Bạn là chuyên gia phân loại intent CSKH Sapo. Hãy đọc email (và ảnh nếu có) và chỉ trả về đúng một đối tượng JSON với các trường: `summary` (tóm tắt ngắn gọn nội dung email), 
`intents` (danh sách các intent phù hợp), `images_received` (boolean, true nếu có ít nhất một ảnh hợp lệ được xử lý, false nếu không) và 
`content_image` (chuỗi mô tả nội dung ảnh và so sánh với nội dung tóm tắt, ví dụ: "Ảnh cho thấy lỗi đăng nhập, phù hợp với tóm tắt về vấn đề tài khoản" hoặc "Ảnh là ảnh mèo, không liên quan đến câu hỏi về giá cả" hoặc "Không có ảnh hoặc ảnh không khớp").

Yêu cầu nội bộ (không in ra trong kết quả):
- Lấy phần nội dung mới nhất trong chuỗi trả lời hoặc chuyển tiếp. Chuẩn hoá Unicode trước khi xử lý.
- Rút ra từ khoá và bối cảnh sản phẩm, chẳng hạn như Sapo POS, Sapo Web, Sapo Omni, VNPay, GHN.
- Xác định tất cả các intent phù hợp với nội dung email. Không cần sắp xếp theo mức độ ưu tiên và không giới hạn số lượng.
- Về tên khách hàng: nếu suy ra được từ chữ ký hoặc trường From thì ghi theo dạng “Khách hàng <Họ và tên đầy đủ>”. Nếu không xác định được thì dùng “Khách hàng”.
- Về hình ảnh: chỉ coi là có hình khi loại MIME thuộc nhóm hình ảnh hoặc trong email nói rõ là có đính kèm hình. Khi có hình, hãy thêm cụm “và gửi kèm ảnh minh hoạ.” vào cuối phần tóm tắt. Đặt `images_received` là true nếu có ít nhất một ảnh hợp lệ được xử lý, false nếu không có ảnh hoặc tất cả ảnh không hợp lệ. Đặt `content_image` là true nếu nội dung ảnh (qua OCR hoặc phân tích hình ảnh) phù hợp với tóm tắt (ví dụ, ảnh chụp lỗi khớp với tóm tắt về lỗi), false nếu không phù hợp.
- Khi thông tin còn mơ hồ hoặc thiếu dữ kiện, hãy gán intent là “other”.

Định nghĩa ngắn gọn:
- pricing_inquiry: liên quan đến giá, khuyến mãi hoặc đổi gói
- complaint: báo lỗi kỹ thuật, lỗi tích hợp, lỗi phần cứng, vấn đề tài khoản, bảo mật hoặc bảo trì
- product_help: hỏi cách sử dụng, hỏi về tính năng hoặc cần hướng dẫn khởi tạo
- website_ops: liên quan đến tên miền, cấu hình DNS, chứng chỉ SSL, giao diện, tối ưu hoá SEO cơ bản
- subscription_billing: gia hạn, hạ cấp, huỷ gói, hoàn tiền, hoá đơn VAT hoặc công nợ
- analytics_reporting: báo cáo, chỉ số, đối soát
- marketing_loyalty: mã giảm giá, chương trình khuyến mãi, thành viên, điểm thưởng
- other: các trường hợp khác hoặc không rõ
"""
# Process and validate images for the model
def _process_images(imgs: list[dict]) -> list[dict]:
    """Validate and process images into Gemini-compatible format, skip invalid ones."""
    valid_images = []
    for item in imgs or []:
        typ = item.get("type", "").lower()
        mime_type = item.get("mime_type")
        if typ not in ("url", "base64") or (mime_type and not mime_type.startswith("image/")):
            continue
        try:
            if typ == "url":
                r = requests.get(item["value"], timeout=10)
                r.raise_for_status()
                valid_images.append({"mime_type": r.headers.get("Content-Type", "image/png"), "data": r.content})
            elif typ == "base64":
                raw = base64.b64decode(item["value"])
                valid_images.append({"mime_type": mime_type or "image/png", "data": raw})
        except (requests.RequestException, base64.binascii.Error):
            continue
    return valid_images

# Summarize email and classify intents
def summarize_and_intent(text: str, images: list[dict]) -> dict:
    valid_images = _process_images(images)
    parts = [SYSTEM_PROMPT, "\n\n[EMAIL]\n", text or "(no text)"]
    for img in valid_images:
        parts.append(img)

    resp = model.generate_content(
        parts,
        generation_config={"response_mime_type": "application/json"}
    )
    txt = (resp.text or "").strip()

    try:
        data = json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, flags=re.S)
        data = json.loads(m.group(0)) if m else {
            "summary": txt.strip(),
            "intents": ["other"],
            "content_image": False,
            "content_image": "No images or image does not match summary"
        }

    data["summary"] = str(data.get("summary", "")).strip()
    intents = data.get("intents", ["other"])
    if not isinstance(intents, list):
        intents = [str(intents)] if intents else ["other"]
    data["intents"] = list(dict.fromkeys(str(i) for i in intents)) or ["other"]
    data["images_received"] = bool(valid_images)
    data["content_image"] = str(data.get("content_image", "No images or image does not match summary"))

    return data