# app/utils/preprocessor.py
import re
import html
import unicodedata
from typing import Final

# Export only the clean_text function
__all__ = ["clean_text"]

# Precompiled regex patterns for performance optimization
_TAG_RE: Final = re.compile(r"<[^>]+>")           # Matches simple HTML tags
_WS_RE: Final = re.compile(r"\s+")                # Matches any whitespace sequences
# Pattern for invisible/zero-width characters
_INVISIBLE_RE: Final = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF]")
# Pattern for control characters (excluding \t, \n, \r)
_CONTROL_RE: Final = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")
# Pattern for repeated punctuation marks
_MULTI_PUNCT_RE: Final = re.compile(r"([!?,;:.])\1{1,}")
# Pattern for whitespace before punctuation
_SPACE_BEFORE_PUNCT_RE: Final = re.compile(r"\s+([!?,;:.])")

# Normalize Unicode to NFC form for standard Vietnamese accents
def _normalize_unicode(text: str) -> str:
    # NFC keeps Vietnamese diacritics in standard form
    return unicodedata.normalize("NFC", text)

# Main function to clean email text
def clean_text(text: str) -> str:
    """
    Làm sạch chuỗi email ngắn gọn, thân thiện tiếng Việt:
      - decode HTML entities (&nbsp; -> space, &amp; -> &)
      - bỏ thẻ HTML
      - bỏ ký tự vô hình/điều khiển
      - bỏ khoảng trắng thừa trước dấu câu
      - gom dấu câu lặp lại thành 1
      - chuẩn hoá khoảng trắng

    Args:
        text: chuỗi đầu vào (có thể chứa HTML, entity, khoảng trắng lộn xộn)

    Returns:
        Chuỗi sạch, gọn, strip 2 đầu. Nếu `text` rỗng/falsy -> "".
    """
    # Return empty string if input is falsy
    if not text:
        return ""

    # Step 1: Normalize Unicode and decode entities
    text = _normalize_unicode(text)
    text = text.replace("\xa0", " ")  # Replace NBSP with space
    text = html.unescape(text)

    # Step 2: Remove HTML tags
    text = _TAG_RE.sub(" ", text)

    # Step 3: Remove invisible and control characters
    text = _INVISIBLE_RE.sub("", text)
    text = _CONTROL_RE.sub("", text)

    # Step 4: Remove spaces before punctuation and collapse repeated punctuation
    text = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", text)
    text = _MULTI_PUNCT_RE.sub(r"\1", text)

    # Step 5: Normalize whitespace (collapse tabs, newlines, multiple spaces)
    text = _WS_RE.sub(" ", text).strip()

    return text