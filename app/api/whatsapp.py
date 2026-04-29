# app/api/whatsapp.py  (updated – integrates AI orchestrator for auto-reply)

from fastapi import APIRouter, Request, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database import get_db
from app.crud.whatsapp import (
    get_or_create_thread,
    add_message,
    link_thread_to_guest,
    get_thread_messages,
    list_threads,
    archive_thread,
)
from app.crud.guest import search_guests
from app.services.ai_orchestrator import process_message
from app.schemas.whatsapp import (
    WhatsAppWebhookPayload,
    WhatsAppMessageResponse,
    WhatsAppThreadResponse,
)

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])


@router.post("/webhook", status_code=200)
async def whatsapp_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Receive incoming WhatsApp messages from Twilio/WhatsApp Cloud API.
    Expected JSON payload: { "From": "+2126...", "Body": "message text" }
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    phone = body.get("From", "")
    content = body.get("Body", "")

    if not phone or not content:
        raise HTTPException(status_code=400, detail="Missing 'From' or 'Body'")

    # Get or create thread for this phone number
    thread = await get_or_create_thread(db, phone)

    # Store incoming message
    await add_message(db, thread.id, direction="in", content=content)

    # Auto-link to guest if phone matches
    guest = await search_guests(db, phone, limit=1)
    if guest and not thread.guest_id:
        await link_thread_to_guest(db, thread.id, guest[0].id)

    # Run AI orchestrator to extract intent and generate reply
    ai_result = await process_message(content)

    # If the orchestrator gave us an immediate response, send it back
    if ai_result.get("response"):
        reply_text = ai_result["response"]
        # TODO: Actually send the WhatsApp message via external API
        await add_message(db, thread.id, direction="out", content=reply_text)
        # Return the reply so the webhook can optionally send it now
        return {
            "status": "replied",
            "reply": reply_text,
            "intent": ai_result.get("intent"),
        }

    # If intent is high-confidence booking with extracted entities, auto-create?
    if ai_result.get("intent") == "booking" and ai_result.get("confidence", 0) > 0.8:
        # In production: the receptionist would confirm first.
        # For now, we just log the entities.
        return {
            "status": "pending_booking",
            "entities": ai_result.get("entities"),
            "response": ai_result.get("response"),
        }

    return {"status": "received"}


@router.get("/threads", response_model=list[WhatsAppThreadResponse])
async def list_whatsapp_threads(
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """List WhatsApp conversation threads, newest first."""
    threads = await list_threads(db, archived=archived)
    return [
        WhatsAppThreadResponse(
            id=t.id,
            phone_number=t.phone_number,
            guest_id=t.guest_id,
            last_message=t.last_message.isoformat() if t.last_message else None,
            archived=t.archived,
        )
        for t in threads
    ]


@router.get("/threads/{thread_id}/messages", response_model=list[WhatsAppMessageResponse])
async def get_thread_messages_endpoint(
    thread_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get messages for a specific thread (newest first)."""
    messages = await get_thread_messages(db, thread_id)
    return [
        WhatsAppMessageResponse(
            id=m.id,
            thread_id=m.thread_id,
            direction=m.direction,
            content=m.content,
            sent_at=m.sent_at.isoformat() if m.sent_at else None,
            is_read=m.is_read,
        )
        for m in messages
    ]


@router.post("/threads/{thread_id}/archive")
async def archive_thread_endpoint(
    thread_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Archive a conversation thread."""
    success = await archive_thread(db, thread_id)
    if not success:
        raise HTTPException(status_code=404, detail="Thread not found")
    return {"status": "archived"}


@router.post("/send", status_code=200)
async def send_message(
    phone: str,
    message: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Send an outbound WhatsApp message.
    (In production, this would call Twilio/WhatsApp API; here we just log it.)
    """
    thread = await get_or_create_thread(db, phone)
    await add_message(db, thread.id, direction="out", content=message)
    return {"status": "logged", "thread_id": thread.id}