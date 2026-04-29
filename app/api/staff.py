# app/api/staff.py
from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select as sa_select
from datetime import date, datetime
from typing import Optional

from app.database import get_db
from app.models import RestaurantTable
from app.crud.booking import (
    create_booking,
    get_booking_by_ref,
    update_booking,
    cancel_booking,
    checkin_booking,
    checkout_booking,
    list_today_arrivals,
    list_today_departures,
)

from app.crud.guest import create_guest, search_guests, get_guest_by_id
from app.crud.room import get_available_rooms, get_room_by_id
from app.crud.restaurant import allocate_tables, create_restaurant_booking, get_restaurant_bookings_by_date, get_restaurant_status
from app.crud.task import get_tasks_for_date, auto_create_cleaning_task

router = APIRouter(prefix="/staff", tags=["Staff Dashboard"])
templates = Jinja2Templates(directory="app/templates")


# ---------- Home ----------
@router.get("/", response_class=HTMLResponse)
async def staff_home(request: Request, db: AsyncSession = Depends(get_db)):
    today = date.today()
    arrivals = await list_today_arrivals(db, today)
    departures = await list_today_departures(db, today)
    tasks = await get_tasks_for_date(db, today)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "arrivals": arrivals,
        "departures": departures,
        "tasks": tasks,
    })


# ---------- List reservations ----------
@router.get("/reservations", response_class=HTMLResponse)
async def list_reservations(request: Request, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.booking import Booking
    result = await db.execute(select(Booking).order_by(Booking.created_at.desc()))
    bookings = result.scalars().all()
    res_list = []
    for b in bookings:
        room = await get_room_by_id(db, b.room_id)
        guest = await get_guest_by_id(db, b.guest_id)
        res_list.append({
            "booking_ref": b.booking_ref,
            "room_number": room.room_number if room else "?",
            "guest_name": guest.full_name if guest else "?",
            "check_in": b.check_in.isoformat(),
            "check_out": b.check_out.isoformat(),
            "status": b.status,
            "source": b.source,
        })
    return templates.TemplateResponse("reservations.html", {
        "request": request,
        "reservations": res_list,
    })


# ---------- Create reservation form ----------
@router.get("/create-reservation", response_class=HTMLResponse)
async def create_reservation_form(request: Request):
    return templates.TemplateResponse("create_reservation.html", {"request": request})


@router.post("/create-reservation")
async def create_reservation_submit(
    request: Request,
    full_name: str = Form(...),
    phone: str = Form(""),
    nationality: str = Form(""),
    room_type: str = Form(...),
    check_in: str = Form(...),
    check_out: str = Form(...),
    adults: int = Form(...),
    children: int = Form(0),
    extra_bed: bool = Form(False),
    source: str = Form("direct"),
    notes: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    guest = None
    if phone:
        results = await search_guests(db, phone, limit=1)
        guest = results[0] if results else None
    if not guest:
        guest = await create_guest(db, {
            "full_name": full_name,
            "phone": phone,
            "nationality": nationality,
        })

    ci = date.fromisoformat(check_in)
    co = date.fromisoformat(check_out)
    rooms = await get_available_rooms(db, ci, co, room_type)
    if not rooms:
        return templates.TemplateResponse("create_reservation.html", {
            "request": request,
            "error": "No room available for these dates and type.",
        })

    room = rooms[0]
    booking = await create_booking(db, {
        "guest_id": guest.id,
        "room_id": room.id,
        "check_in": ci,
        "check_out": co,
        "adults": adults,
        "children": children,
        "extra_bed": extra_bed,
        "source": source,
        "notes": notes,
    })
    return templates.TemplateResponse("create_reservation.html", {
        "request": request,
        "success": booking.booking_ref,
    })


# ---------- View single reservation ----------
@router.get("/reservations/{ref}", response_class=HTMLResponse)
async def view_reservation(request: Request, ref: str, db: AsyncSession = Depends(get_db)):
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(404, "Reservation not found")
    room = await get_room_by_id(db, booking.room_id)
    guest = await get_guest_by_id(db, booking.guest_id)
    return templates.TemplateResponse("reservation_detail.html", {
        "request": request,
        "res": {
            "booking_ref": booking.booking_ref,
            "room_number": room.room_number if room else "?",
            "guest_name": guest.full_name if guest else "?",
            "phone": guest.phone if guest else "",
            "check_in": booking.check_in.isoformat(),
            "check_out": booking.check_out.isoformat(),
            "adults": booking.adults,
            "children": booking.children,
            "extra_bed": booking.extra_bed,
            "status": booking.status,
            "source": booking.source,
            "notes": booking.notes,
        }
    })


# ---------- Edit reservation form ----------
@router.get("/reservations/{ref}/edit", response_class=HTMLResponse)
async def edit_reservation_form(request: Request, ref: str, db: AsyncSession = Depends(get_db)):
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(404, "Reservation not found")
    room = await get_room_by_id(db, booking.room_id)
    return templates.TemplateResponse("edit_reservation.html", {
        "request": request,
        "ref": ref,
        "res": {
            "room_number": room.room_number if room else "",
            "check_in": booking.check_in.isoformat(),
            "check_out": booking.check_out.isoformat(),
            "adults": booking.adults,
            "children": booking.children,
            "extra_bed": booking.extra_bed,
            "notes": booking.notes,
        }
    })


@router.post("/reservations/{ref}/edit")
async def edit_reservation_submit(
    ref: str,
    request: Request,
    new_check_in: str = Form(...),
    new_check_out: str = Form(...),
    new_room_type: str = Form(...),
    adults: int = Form(...),
    children: int = Form(0),
    extra_bed: bool = Form(False),
    notes: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    ci = date.fromisoformat(new_check_in)
    co = date.fromisoformat(new_check_out)
    if co <= ci:
        return templates.TemplateResponse("edit_reservation.html", {
            "request": request, "ref": ref, "error": "Check-out must be after check-in"
        })

    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(404)

    rooms = await get_available_rooms(db, ci, co, new_room_type)
    available_ids = {r.id for r in rooms}
    if booking.room_id not in available_ids and not any(r.id != booking.room_id for r in rooms):
        return templates.TemplateResponse("edit_reservation.html", {
            "request": request, "ref": ref, "error": "No available room for these dates/type"
        })

    new_room_id = booking.room_id
    if booking.room_id not in available_ids:
        new_room_id = [r.id for r in rooms if r.id != booking.room_id][0]

    updates = {
        "check_in": ci,
        "check_out": co,
        "room_id": new_room_id,
        "adults": adults,
        "children": children,
        "extra_bed": extra_bed,
        "notes": notes,
    }
    await update_booking(db, ref, updates)
    return RedirectResponse(url=f"/staff/reservations/{ref}", status_code=303)


# ---------- Check-in / Check-out / Cancel ----------
@router.post("/reservations/{ref}/checkin")
async def staff_checkin(ref: str, db: AsyncSession = Depends(get_db)):
    booking = await checkin_booking(db, ref)
    if not booking:
        raise HTTPException(409, "Cannot check in")
    return RedirectResponse(url=f"/staff/reservations/{ref}", status_code=303)


@router.post("/reservations/{ref}/checkout")
async def staff_checkout(ref: str, db: AsyncSession = Depends(get_db)):
    booking = await get_booking_by_ref(db, ref)
    if not booking:
        raise HTTPException(404)
    booking = await checkout_booking(db, ref)
    if not booking:
        raise HTTPException(409, "Cannot check out")
    await auto_create_cleaning_task(db, booking)
    return RedirectResponse(url=f"/staff/reservations/{ref}", status_code=303)


@router.post("/reservations/{ref}/cancel")
async def staff_cancel(ref: str, db: AsyncSession = Depends(get_db)):
    booking = await cancel_booking(db, ref)
    if not booking:
        raise HTTPException(404)
    return RedirectResponse(url=f"/staff/reservations/{ref}", status_code=303)


# ---------- Restaurant status page ----------
@router.get("/restaurant", response_class=HTMLResponse)
async def restaurant_status_page(request: Request, date_str: str = None, db: AsyncSession = Depends(get_db)):
    target_date = date.fromisoformat(date_str) if date_str else date.today()
    status = await get_restaurant_status(db, target_date)
    bookings = await get_restaurant_bookings_by_date(db, target_date)

    # Map table IDs to human-readable table numbers
    all_tables = (await db.execute(sa_select(RestaurantTable))).scalars().all()
    table_map = {t.id: t.table_number for t in all_tables}

    return templates.TemplateResponse("restaurant.html", {
        "request": request,
        "date": target_date.isoformat(),
        "status": status,
        "bookings": bookings,
        "table_map": table_map,
    })


# ---------- Book restaurant form ----------
@router.get("/restaurant/book", response_class=HTMLResponse)
async def restaurant_booking_form(request: Request):
    return templates.TemplateResponse("restaurant_book.html", {"request": request})


@router.post("/restaurant/book")
async def create_restaurant_booking_submit(
    request: Request,
    guests: int = Form(...),
    date_str: str = Form(...),
    time_str: str = Form(None),
    notes: str = Form(""),
    guest_id: str = Form(""),
    db: AsyncSession = Depends(get_db),
):
    guest_id_int = int(guest_id) if guest_id.strip() else None

    booking_date = date.fromisoformat(date_str)
    try:
        booking_time = datetime.strptime(time_str, "%H:%M").time() if time_str and time_str.strip() else None
    except:
        booking_time = None

    table_ids = await allocate_tables(db, guests, booking_date)
    if not table_ids:
        return templates.TemplateResponse("restaurant_book.html", {
            "request": request,
            "error": "Not enough available tables for this number of guests.",
        })

    booking = await create_restaurant_booking(
        db=db,
        guest_id=guest_id_int,
        booking_date=booking_date,
        time_slot=booking_time,
        guests=guests,
        table_ids=table_ids,
        notes=notes,
    )
    return templates.TemplateResponse("restaurant_book.html", {
        "request": request,
        "success": f"Booking confirmed! Reference: {booking.booking_ref}",
        "table_ids": table_ids,
    })