# app/crud/task.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
from datetime import date
from typing import List, Optional

from app.models import Task, Booking


async def create_task(
    db: AsyncSession,
    task_type: str,
    due_date: date,
    assigned_to: Optional[int] = None,
    booking_id: Optional[int] = None,
    notes: Optional[str] = None,
) -> Task:
    task = Task(
        assigned_to=assigned_to,
        task_type=task_type,
        booking_id=booking_id,
        due_date=due_date,
        notes=notes,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def get_tasks_for_date(
    db: AsyncSession,
    target_date: date,
    completed: Optional[bool] = None,
) -> List[Task]:
    stmt = select(Task).where(Task.due_date == target_date)
    if completed is not None:
        stmt = stmt.where(Task.completed == completed)
    stmt = stmt.options(
        selectinload(Task.booking).selectinload(Booking.room)
    )
    stmt = stmt.order_by(Task.id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def mark_task_completed(db: AsyncSession, task_id: int) -> Optional[Task]:
    task = await db.get(Task, task_id)
    if not task:
        return None
    task.completed = True
    await db.commit()
    await db.refresh(task)
    return task


async def auto_create_cleaning_task(db: AsyncSession, checkout_booking: Booking) -> Task:
    """Create a cleaning task for the room that just had a checkout."""
    return await create_task(
        db,
        task_type="clean",
        due_date=checkout_booking.check_out,
        booking_id=checkout_booking.id,
        notes=f"Clean room after {checkout_booking.booking_ref} checkout",
    )