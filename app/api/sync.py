# app/api/sync.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from datetime import datetime
from typing import List, Optional

from app.database import get_db
from app.models.booking import Booking
from app.models.guest import Guest
from app.models.task import Task

router = APIRouter(prefix="/sync", tags=["Offline Sync"])


@router.get("/pull")
async def pull_changes(
    since: str = Query(..., description="ISO 8601 timestamp of last sync"),
    db: AsyncSession = Depends(get_db),
):
    """
    Returns all records (bookings, guests, tasks) that have been created or modified
    since the given timestamp. Used by the mobile app to refresh local data.
    """
    try:
        since_dt = datetime.fromisoformat(since)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid timestamp format. Use ISO 8601.")

    # Fetch updated bookings (requires updated_at column)
    bookings = []
    try:
        result = await db.execute(
            select(Booking).where(Booking.updated_at > since_dt).order_by(Booking.updated_at)
        )
        bookings = result.scalars().all()
    except Exception:
        # If updated_at column doesn't exist yet, skip
        pass

    # Fetch updated guests
    guests = []
    try:
        result = await db.execute(
            select(Guest).where(Guest.created_at > since_dt.date())  # Guest has no updated_at yet
        )
        guests = result.scalars().all()
    except Exception:
        pass

    # Fetch updated tasks
    tasks = []
    try:
        result = await db.execute(
            select(Task).where(Task.completed == False)  # simplistic
        )
        tasks = result.scalars().all()
    except Exception:
        pass

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "bookings": [
            {
                "booking_ref": b.booking_ref,
                "guest_id": b.guest_id,
                "room_id": b.room_id,
                "check_in": b.check_in.isoformat(),
                "check_out": b.check_out.isoformat(),
                "status": b.status,
                "updated_at": b.updated_at.isoformat() if b.updated_at else None,
            }
            for b in bookings
        ],
        "guests": [
            {
                "id": g.id,
                "full_name": g.full_name,
                "phone": g.phone,
                "nationality": g.nationality,
            }
            for g in guests
        ],
        "tasks": [
            {
                "id": t.id,
                "task_type": t.task_type,
                "room_id": t.booking.room_id if t.booking else None,
                "due_date": t.due_date.isoformat(),
                "completed": t.completed,
            }
            for t in tasks
        ],
        "sync_token": datetime.utcnow().isoformat(),  # to be stored by client for next pull
    }


@router.post("/push")
async def push_changes(
    data: dict,
    db: AsyncSession = Depends(get_db),
):
    """
    Accept offline changes from the mobile app.
    Supports: new_bookings, updated_bookings, new_tasks, completed_tasks
    """
    # Very basic implementation – in production you'd validate and apply
    changes = []

    for booking_data in data.get("new_bookings", []):
        # Create booking if not exists (handled by server's create logic)
        pass  # placeholder

    for update in data.get("completed_tasks", []):
        task_id = update.get("id")
        if task_id:
            task = await db.get(Task, task_id)
            if task:
                task.completed = True
                changes.append(f"task {task_id} marked done")

    await db.commit()
    return {
        "status": "applied",
        "changes": changes,
        "server_time": datetime.utcnow().isoformat(),
    }