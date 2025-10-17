from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from app.utils import preprocessor
from app.nlp import summarizer_gemini
import os
import pandas as pd
from datetime import datetime

# Initialize API router with prefix and tags
router = APIRouter(prefix="/summarize_email", tags=["summarize_email"])

# Pydantic model for image items
class ImageItem(BaseModel):
    type: Literal["url", "base64"]
    value: str
    mime_type: Optional[str] = None

# Pydantic model for email request payload
class EmailReq(BaseModel):
    text: str = Field("", description="Customer support email")
    images: Optional[List[ImageItem]] = None

# Pydantic model for email response
class EmailRes(BaseModel):
    summary: str
    intents: List[str]
    images_received: bool
    content_image: str

# Save result to CSV
def save_to_csv(result: Dict[str, Any], text: str):
    output_path = '/home/ducanhhh/email_nlp_project/artifacts/Output_Synthesis.csv'
    data = {
        'ts': [datetime.utcnow().isoformat() + "Z"],
        'text': [text],
        'summary': [result['summary']],
        'intents': [', '.join(result['intents'])],
        'images_received': [result['images_received']],
        'content_image': [result['content_image']]
    }
    df = pd.DataFrame(data)
    if os.path.exists(output_path):
        df.to_csv(output_path, mode='a', header=False, index=False)
    else:
        df.to_csv(output_path, index=False)

# API endpoint to summarize email and classify intent
@router.post("", response_model=EmailRes, response_model_exclude_none=True)
def summarize_email(payload: EmailReq, request: Request) -> EmailRes:
    # Validate input: require at least text or one image
    if not payload.text and not payload.images:
        raise HTTPException(400, "Require at least text or one image")

    text = preprocessor.clean_text(payload.text)
    images = [i.model_dump() for i in payload.images or []]
    gem = summarizer_gemini.summarize_and_intent(text, images)

    result = EmailRes(
        summary=gem.get("summary", ""),
        intents=gem.get("intents", ["other"]),
        images_received=gem.get("images_received", False),
        content_image=gem.get("content_image", "No images or image does not match summary")
    )

    # Save to CSV
    save_to_csv(result.model_dump(), payload.text)

    return result
