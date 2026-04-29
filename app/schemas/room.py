# app/schemas/room.py
from pydantic import BaseModel
from typing import List, Dict, Any


class RoomAvailabilityResponse(BaseModel):
    available: bool
    rooms: List[Dict[str, Any]]   # each dict: room_id, type, capacity, base_price, description
    check_in: str
    check_out: str