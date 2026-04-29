# 🏛️ RiadGenius PMS

**Property Management System for boutique riads in Marrakech**  
*Lightweight, AI-assisted, WhatsApp-integrated, and mobile-first.*

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🌟 Why RiadGenius?

Running a small riad in the medina is magical – but double bookings, lost WhatsApp messages, and paper records are not. RiadGenius replaces spreadsheets and channel‑manager chaos with a **single, elegant, mobile‑first dashboard** that unifies rooms, guests, restaurant tables, services, and staff tasks.

- **Designed for a real riad** – 8 rooms, 12 restaurant tables, seasonal pricing in MAD.
- **Receptionist-first** – every action ≤ 2 taps, works on a phone/tablet, offline‑tolerant.
- **WhatsApp is not an afterthought** – it’s a core booking channel with an integrated inbox.
- **Moroccan identity** – the UI reflects the beauty of zellige patterns, brass accents, and warm medina tones (with a full dark mode).

---

## ✨ Features

| Area | Capabilities |
|------|--------------|
| **Room Management** | 8 rooms (R1–R8) with types, capacities, seasonal pricing, and availability calendar. |
| **Unified Bookings** | Create, modify, check‑in, check‑out, and cancel reservations. Supports multiple sources (direct, Booking.com, WhatsApp, walk‑in). |
| **Guest Profiles** | Full name, nationality, passport/CIN, phone, email – stored securely for 5 years. |
| **Restaurant Management** | 12 tables (40 covers), auto‑allocation by party size, dinner booking with reference numbers. |
| **Service Bookings** | Airport transfers, guided tours, dinners bookable directly on a reservation. |
| **Housekeeping Tasks** | Auto‑generated cleaning tasks after checkout; task board with pending/done status. |
| **WhatsApp Inbox** | Webhook receiver, conversation threads linked to guests, simple intent detection for auto‑replies. |
| **Dashboard** | Today’s arrivals, departures, housekeeping tasks, and live stats with animated counters. |
| **API for Chatbots** | REST API with auto‑generated OpenAPI docs – ready for an AI multi‑agent system. |
| **Offline‑first** | Pull/push sync endpoints for a future mobile app (Flutter/React Native). |
| **Seasonal Pricing** | Per‑room base, high‑season (+30%), and peak (+50%) prices; extra bed fee. |
| **Dark Mode** | Full dark theme with gold accents, toggled with one click. |

---

## 🧱 Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Python 3.11+, FastAPI (async), SQLAlchemy 2.0 (async), Alembic |
| **Database** | PostgreSQL 15 (with asyncpg driver) |
| **Frontend** | Jinja2 templates + vanilla CSS (mobile‑first, dark mode, custom properties) |
| **Notifications** | WhatsApp Cloud API (webhook ready) |
| **Deployment** | Docker Compose (PostgreSQL + Adminer), single‑VPS capable |

---

## 📁 Project Structure

```
riadgenius_pms/
├── alembic/                  # Database migrations
│   ├── env.py
│   └── versions/
├── app/
│   ├── api/                  # REST endpoints & staff dashboard
│   │   ├── bookings.py
│   │   ├── rooms.py
│   │   ├── restaurant.py
│   │   ├── services.py
│   │   ├── staff.py
│   │   ├── sync.py
│   │   └── whatsapp.py
│   ├── crud/                 # Async database operations
│   │   ├── booking.py
│   │   ├── guest.py
│   │   ├── restaurant.py
│   │   ├── room.py
│   │   ├── service.py
│   │   ├── task.py
│   │   └── whatsapp.py
│   ├── models/               # SQLAlchemy ORM models (12 tables)
│   ├── schemas/              # Pydantic request/response models
│   ├── services/             # Business logic (AI orchestrator)
│   ├── static/               # CSS, JS
│   ├── templates/            # Jinja2 dashboard templates
│   ├── config.py
│   ├── database.py
│   └── main.py
├── scripts/
│   └── seed.py               # Populate initial data
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start (Docker — recommended)

### Prerequisites
- [Docker](https://docs.docker.com/get-docker/) & Docker Compose

### 1. Clone the repository
```bash
git clone https://github.com/winx-T/PMS---RiadGenius.git
cd PMS---RiadGenius
```

### 2. Start everything with one command
```bash
docker-compose up -d
```

The first time you run this, it will:
- Build the FastAPI application container
- Start PostgreSQL 15 + Adminer
- Automatically run database migrations (`alembic upgrade head`)
- Automatically seed the database (8 rooms, 12 tables, 3 services, 4 staff members)
- Start the PMS server on port 8000

### 3. Open the dashboard
| Service | URL |
|---------|-----|
| **Staff Dashboard** | [http://localhost:8000/staff](http://localhost:8000/staff) |
| **API Documentation** | [http://localhost:8000/docs](http://localhost:8000/docs) |
| **Database Browser (Adminer)** | [http://localhost:8080](http://localhost:8080) |

> 💡 **Adminer login:** System: `PostgreSQL`, Server: `db`, Username: `postgres`, Password: `postgres`, Database: `riadgenius_pms`

### 4. Stop the project
```bash
docker-compose down
```

### 🧪 Updating after pulling new changes
```bash
git pull
docker-compose up -d --build
```

---

## 💻 Local Development (without Docker)

### Prerequisites
- Python 3.11+
- PostgreSQL 15 (or use the Docker DB only: `docker-compose up -d db`)

### 1. Install dependencies
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env if your DB credentials differ (defaults work if using Docker DB)
```

### 3. Run migrations & seed
```bash
alembic upgrade head
python scripts/seed.py
```

### 4. Launch
```bash
uvicorn app.main:app --reload
```

---

## 📖 Usage

### Staff Dashboard (Receptionist’s best friend)
| Page | What it does |
|------|--------------|
| `/staff` | Today’s arrivals, departures, housekeeping tasks, live statistics |
| `/staff/reservations` | List all bookings with status, guest name, room number |
| `/staff/create-reservation` | Create a new booking – auto‑assigns cheapest available room |
| `/staff/reservations/{ref}` | View details, check‑in, check‑out, edit, cancel |
| `/staff/reservations/{ref}/edit` | Modify dates, room type, guests |
| `/staff/restaurant` | Restaurant status for any date – capacity, booked tables, dinner list |
| `/staff/restaurant/book` | Reserve tables – auto‑allocates seats using greedy algorithm |

### REST API (for integrations & chatbot)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/rooms/availability` | GET | Check room availability by date range and type |
| `/reservations` | POST | Create a new room booking |
| `/reservations/{ref}` | GET | Get booking details |
| `/reservations/{ref}` | PATCH | Modify an existing reservation |
| `/reservations/{ref}` | DELETE | Cancel a reservation |
| `/reservations/{ref}/checkin` | POST | Mark guest as checked in |
| `/reservations/{ref}/checkout` | POST | Mark guest as checked out |
| `/services/bookings` | POST | Add a service (transfer, tour, dinner) to a booking |
| `/restaurant/bookings` | POST | Book a dinner table |
| `/restaurant/status` | GET | Get restaurant occupancy for a date |
| `/whatsapp/webhook` | POST | Receive incoming WhatsApp messages |
| `/whatsapp/send` | POST | Send an outbound WhatsApp message (logs for now) |
| `/sync/pull` | GET | Get all changes since last sync (for mobile app) |
| `/sync/push` | POST | Accept offline changes from mobile app |

Full OpenAPI documentation available at `/docs`.

---

## ⚙️ Configuration

All settings are in `.env` (copy `.env.example`). Key variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@localhost:5432/riadgenius_pms` | PostgreSQL connection string |
| `API_KEY` | `""` | Optional API key for external endpoints. Empty = no authentication. |
| `DEBUG` | `false` | Enable debug logs and auto‑table creation (dev only). |

> 💡 When using Docker, the `DATABASE_URL` is set automatically in `docker-compose.yml` — no `.env` file needed.

---

## 📱 Mobile App Client (Future)

The `/sync/pull` and `/sync/push` endpoints are designed for a React Native / Flutter mobile app with SQLite local storage. The pull endpoint returns all updated `bookings`, `guests`, and `tasks` since a given timestamp, and the push endpoint accepts local changes (e.g., completed tasks, offline bookings). A service worker in the PWA dashboard can also provide limited offline capability.

---

## 🤖 AI Integration (Planned)

The `app/services/ai_orchestrator.py` contains a simple keyword‑based intent classifier. In Phase 6, it will be replaced with a full multi‑agent system (classification, RAG, decision, reservation) that can process natural language from WhatsApp and the dashboard. The orchestrator returns structured intents and entities which the webhook handler can directly execute (e.g., auto‑create a booking).

---

## 🌍 Deployment

For production:
1. Set `DEBUG=false`
2. Use a secure random `API_KEY`
3. Run behind a reverse proxy (Nginx) with HTTPS
4. Use a managed PostgreSQL service or a properly secured VPS
5. Set up a daily cron job for database backups
6. (Optional) Configure a real WhatsApp Business API provider (Twilio, Meta)

---

## 🤝 Contributing

This project is part of the **RiadGenius AI ecosystem**. Contributions are welcome:
- **Frontend**: Improve mobile UI/UX, add progressive web app features.
- **Backend**: Enhance restaurant allocation algorithm, add payment integration.
- **WhatsApp**: Implement full Meta Cloud API integration.
- **AI**: Connect a real LLM/agent pipeline.

Please open an issue or PR – we especially appreciate designs that maintain the Moroccan aesthetic.

---

## 📄 License

MIT License – free for personal and commercial use.  
Built with ❤️ in Marrakech.
