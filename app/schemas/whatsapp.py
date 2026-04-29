# app/schemas/whatsapp.py
from pydantic import BaseModel
from typing import Optional


class WhatsAppWebhookPayload(BaseModel):
    From: str
    Body: str


class WhatsAppMessageResponse(BaseModel):
    id: int
    thread_id: int
    direction: str
    content: str
    sent_at: Optional[str] = None
    is_read: bool


class WhatsAppThreadResponse(BaseModel):
    id: int
    phone_number: str
    guest_id: Optional[int] = None
    last_message: Optional[str] = None
    archived: bool