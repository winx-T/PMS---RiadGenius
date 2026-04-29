# scripts/seed.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import asyncio
from sqlalchemy import text
from app.database import AsyncSessionLocal

ROOMS = [
    {"room_number": "R1", "type": "Standard", "capacity": 2, "base_price": 500, "high_season_price": 650, "peak_price": 750},
    {"room_number": "R2", "type": "Standard", "capacity": 2, "base_price": 500, "high_season_price": 650, "peak_price": 750},
    {"room_number": "R3", "type": "Deluxe", "capacity": 3, "base_price": 800, "high_season_price": 1040, "peak_price": 1200},
    {"room_number": "R4", "type": "Deluxe", "capacity": 3, "base_price": 800, "high_season_price": 1040, "peak_price": 1200},
    {"room_number": "R5", "type": "Suite", "capacity": 4, "base_price": 1200, "high_season_price": 1560, "peak_price": 1800},
    {"room_number": "R6", "type": "Suite", "capacity": 4, "base_price": 1200, "high_season_price": 1560, "peak_price": 1800},
    {"room_number": "R7", "type": "Single", "capacity": 1, "base_price": 350, "high_season_price": 455, "peak_price": 525},
    {"room_number": "R8", "type": "Deluxe", "capacity": 2, "base_price": 900, "high_season_price": 1170, "peak_price": 1350},
]

TABLES = [
    {"table_number": "T01", "seats": 2, "location": "intérieur"},
    {"table_number": "T02", "seats": 2, "location": "intérieur"},
    {"table_number": "T03", "seats": 2, "location": "intérieur"},
    {"table_number": "T04", "seats": 2, "location": "intérieur"},
    {"table_number": "T05", "seats": 2, "location": "terrasse"},
    {"table_number": "T06", "seats": 2, "location": "terrasse"},
    {"table_number": "T07", "seats": 4, "location": "intérieur"},
    {"table_number": "T08", "seats": 4, "location": "intérieur"},
    {"table_number": "T09", "seats": 4, "location": "terrasse"},
    {"table_number": "T10", "seats": 4, "location": "terrasse"},
    {"table_number": "T11", "seats": 6, "location": "intérieur"},
    {"table_number": "T12", "seats": 6, "location": "terrasse"},
]

SERVICES = [
    {"name": "airport_transfer", "description": "Airport transfer (one way)", "price": 150},
    {"name": "guided_tour", "description": "Half-day guided tour", "price": 300},
    {"name": "dinner", "description": "Dinner (per person)", "price": 150},
]

STAFF = [
    {"name": "Yasmine", "role": "manager", "phone": "0600000001", "pin_code": "1234"},
    {"name": "Hassan", "role": "receptionist", "phone": "0600000002", "pin_code": "5678"},
    {"name": "Fatima", "role": "housekeeping", "phone": "0600000003", "pin_code": "9012"},
    {"name": "Mohammed", "role": "cook", "phone": "0600000004", "pin_code": "3456"},
]


async def seed():
    async with AsyncSessionLocal() as db:
        # Rooms (cast the SELECT parameter to match VARCHAR column)
        for room in ROOMS:
            await db.execute(
                text("""
                    INSERT INTO rooms (room_number, type, capacity, base_price, high_season_price, peak_price)
                    SELECT CAST(:room_number AS VARCHAR), :type, :capacity, :base_price, :high_season_price, :peak_price
                    WHERE NOT EXISTS (SELECT 1 FROM rooms WHERE room_number = :room_number)
                """),
                room,
            )
        await db.flush()

        # Restaurant tables
        for table in TABLES:
            await db.execute(
                text("""
                    INSERT INTO restaurant_tables (table_number, seats, location)
                    SELECT CAST(:table_number AS VARCHAR), :seats, :location
                    WHERE NOT EXISTS (SELECT 1 FROM restaurant_tables WHERE table_number = :table_number)
                """),
                table,
            )
        await db.flush()

        # Services
        for service in SERVICES:
            await db.execute(
                text("""
                    INSERT INTO services (name, description, price)
                    SELECT CAST(:name AS VARCHAR), :description, :price
                    WHERE NOT EXISTS (SELECT 1 FROM services WHERE name = :name)
                """),
                service,
            )
        await db.flush()

        # Staff
        for staff in STAFF:
            await db.execute(
                text("""
                    INSERT INTO staff (name, role, phone, pin_code)
                    SELECT :name, :role, CAST(:phone AS VARCHAR), :pin_code
                    WHERE NOT EXISTS (SELECT 1 FROM staff WHERE phone = :phone)
                """),
                staff,
            )

        await db.commit()
        print("✅ Seed complete – 8 rooms, 12 tables, 3 services, 4 staff members.")


if __name__ == "__main__":
    asyncio.run(seed())