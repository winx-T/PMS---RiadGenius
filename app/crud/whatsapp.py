from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
from typing import Optional, List
from app.models.whatsapp_thread import WhatsAppThread
from app.models.whatsapp_message import WhatsAppMessage

async def get_or_create_thread(db: AsyncSession, phone_number: str) -> WhatsAppThread:
    """Get existing thread or create a new one."""
    result = await db.execute(select(WhatsAppThread).where(WhatsAppThread.phone_number == phone_number))
    thread = result.scalar_one_or_none()
    if not thread:
        thread = WhatsAppThread(phone_number=phone_number)
        db.add(thread)
        await db.commit()
        await db.refresh(thread)
    return thread

async def add_message(
    db: AsyncSession,
    thread_id: int,
    direction: str,  # 'in' or 'out'
    content: str,
) -> WhatsAppMessage:
    """Add a new message to a thread and update thread's last_message timestamp."""
    message = WhatsAppMessage(
        thread_id=thread_id,
        direction=direction,
        content=content,
        is_read=False,
    )
    db.add(message)
    # Update thread's last_message timestamp
    await db.execute(
        update(WhatsAppThread)
        .where(WhatsAppThread.id == thread_id)
        .values(last_message=datetime.now(timezone.utc))
    )
    await db.commit()
    await db.refresh(message)
    return message

async def get_thread_messages(
    db: AsyncSession,
    thread_id: int,
    limit: int = 50,
) -> List[WhatsAppMessage]:
    """Get recent messages for a thread, ordered oldest to newest."""
    result = await db.execute(
        select(WhatsAppMessage)
        .where(WhatsAppMessage.thread_id == thread_id)
        .order_by(WhatsAppMessage.sent_at)
        .limit(limit)
    )
    return result.scalars().all()

async def link_thread_to_guest(db: AsyncSession, thread_id: int, guest_id: int) -> bool:
    """Associate a WhatsApp thread with a guest profile."""
    thread = await db.get(WhatsAppThread, thread_id)
    if not thread:
        return False
    thread.guest_id = guest_id
    await db.commit()
    return True

async def mark_messages_read(db: AsyncSession, thread_id: int) -> None:
    """Mark all inbound messages as read for a given thread."""
    await db.execute(
        update(WhatsAppMessage)
        .where(
            WhatsAppMessage.thread_id == thread_id,
            WhatsAppMessage.direction == "in",
        )
        .values(is_read=True)
    )
    await db.commit()

async def list_threads(
    db: AsyncSession,
    archived: bool = False,
) -> List[WhatsAppThread]:
    """Get all threads, optionally excluding archived ones, ordered by last_message."""
    stmt = (
        select(WhatsAppThread)
        .where(WhatsAppThread.archived == archived)
        .order_by(WhatsAppThread.last_message.desc())
    )
    result = await db.execute(stmt)
    return result.scalars().all()
async def archive_thread(db: AsyncSession, thread_id: int) -> bool:
    thread = await db.get(WhatsAppThread, thread_id)
    if not thread:
        return False
    thread.archived = True
    await db.commit()
    return True