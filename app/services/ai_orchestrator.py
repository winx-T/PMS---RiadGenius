# app/services/ai_orchestrator.py
"""
AI Orchestrator placeholder for multi-agent system integration.

In the planned Phase 6, this module will:
1. Receive raw WhatsApp messages
2. Classify intent (booking inquiry, service request, availability check, general)
3. Extract entities (dates, room type, guests)
4. Run availability checks via CRUD
5. Generate a response or create a booking

For now, it provides a simple keyword-based fallback that covers the most
common requests and returns structured actions that the webhook can execute.
"""

from datetime import date, timedelta
from typing import Optional, Dict, Any
import re


def parse_date(text: str) -> Optional[date]:
    """Very naive date parser – will be replaced by AI/LLM."""
    today = date.today()
    text_lower = text.lower()
    if "aujourd'hui" in text_lower or "today" in text_lower:
        return today
    if "demain" in text_lower or "tomorrow" in text_lower:
        return today + timedelta(days=1)
    # Try YYYY-MM-DD
    match = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if match:
        try:
            return date.fromisoformat(match.group(0))
        except ValueError:
            pass
    return None


def extract_intent_and_entities(message: str) -> Dict[str, Any]:
    """
    Simple keyword-based intent extraction.
    Returns a dict with:
        intent: "availability", "booking", "service", "unknown"
        entities: dict with extracted dates, guests, room_type, etc.
        confidence: float 0-1
    """
    lower = message.lower().strip()
    result = {
        "intent": "unknown",
        "entities": {},
        "confidence": 0.0,
        "response": None,
    }

    # Availability intent
    if any(w in lower for w in ["disponible", "available", "dispo", "chambre libre", "free room"]):
        result["intent"] = "availability"
        result["confidence"] = 0.7
        # Try to find dates
        check_in = parse_date(lower)
        if check_in:
            result["entities"]["check_in"] = check_in.isoformat()
            result["entities"]["check_out"] = (check_in + timedelta(days=1)).isoformat()
        # Room type
        for t in ["standard", "deluxe", "suite", "single"]:
            if t in lower:
                result["entities"]["room_type"] = t
                break
        result["response"] = "I'll check availability. Let me look that up for you."
        return result

    # Booking intent
    if any(w in lower for w in ["réserver", "book", "reservation", "je veux", "pour"]):
        result["intent"] = "booking"
        result["confidence"] = 0.6
        result["entities"]["guest_name"] = "WhatsApp Guest"  # placeholder
        check_in = parse_date(lower)
        if check_in:
            result["entities"]["check_in"] = check_in.isoformat()
        # Extract number of guests
        match = re.search(r"(\d+)\s*(personne|people|guest|adult)", lower)
        if match:
            result["entities"]["adults"] = int(match.group(1))
        # Room type
        for t in ["standard", "deluxe", "suite", "single"]:
            if t in lower:
                result["entities"]["room_type"] = t
                break
        result["response"] = "I'd be happy to make a booking. Let me check availability first."
        return result

    # Service intent
    if any(w in lower for w in ["dîner", "dinner", "transfert", "transfer", "navette", "guide", "tour", "hammam"]):
        result["intent"] = "service"
        result["confidence"] = 0.5
        result["response"] = "We offer dinner, transfers, and guided tours. I can help you book."
        return result

    # Greetings / unknown
    if any(w in lower for w in ["bonjour", "hello", "salam", "salut", "hi"]):
        result["intent"] = "greeting"
        result["confidence"] = 1.0
        result["response"] = (
            "Hello from RiadGenius! I can help you with:\n"
            "- Check room availability\n"
            "- Book a room\n"
            "- Reserve a dinner table\n"
            "- Order a service (transfer, tour)\n"
            "What can I do for you?"
        )
        return result

    # Fallback
    result["response"] = "I'm not sure I understood. Could you rephrase? I can help with rooms, dinner, transfers."
    return result


async def process_message(message: str) -> Dict[str, Any]:
    """
    Main entry point. In the future, this will call the multi-agent system.
    For now, it uses the keyword extractor above.
    Returns a dict that the webhook can act upon.
    """
    extracted = extract_intent_and_entities(message)

    # Here you would eventually call your agent pipeline:
    # result = await agent_orchestrator.run(message)
    # return result

    return extracted