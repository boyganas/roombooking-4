# OUM Learning Centre Room Booking System

## Project Overview

A web-based room booking system for Open University Malaysia (OUM) Learning Centres across Malaysia. Users can browse learning centres, view available rooms, and submit booking requests. Administrators can manage (approve/reject/delete) bookings and view analytics dashboards.

---

## Architecture

### High-Level Design

```
Browser (HTML/CSS/JS)
    ↓ HTTP / REST API
Flask Application (app.py)
    ↓ SQLite / MariaDB
Database (dev.db)
```

- **Pattern:** Monolithic server-rendered app with a JSON API layer
- **Frontend:** Vanilla JavaScript (IIFE module pattern in `app.js`) consuming REST endpoints
- **Backend:** Flask (Python) handling both page rendering (Jinja2 templates) and API logic
- **Database:** SQLite for development, MariaDB for production (configurable via `.env`)

### Directory Structure

```
room6/
├── app.py              # Flask application — routes, API endpoints, auth
├── config.py           # Configuration from environment variables
├── schema.sql          # Database schema DDL
├── seed.py             # Database seeder with sample data
├── requirements.txt    # Python dependencies
├── .env / .env.example # Environment configuration
├── dev.db              # SQLite database (dev)
├── templates/
│   ├── index.html      # Public booking form page
│   ├── login.html      # Admin login page
│   ├── admin.html      # Admin booking management page
│   └── dashboard.html  # Analytics dashboard page
└── static/
    ├── css/style.css   # Dark green/cyan theme stylesheet
    ├── js/app.js       # Frontend logic (IndexPage, AdminPage, DashboardPage)
    └── images/rooms/   # SVG room type illustrations
```

---

## Tech Stack

| Layer        | Technology                            |
| ------------ | ------------------------------------- |
| Backend      | Python 3, Flask, Werkzeug             |
| Database     | SQLite (dev) / MariaDB (prod)         |
| Config       | python-dotenv                         |
| Frontend     | Vanilla JS, HTML5, CSS3               |
| Charts       | Chart.js (CDN)                        |
| Fonts        | Google Fonts (Inter, Poppins)         |
| Auth         | Session-based (Flask `session`)       |
| Passwords    | Werkzeug `generate_password_hash` / `check_password_hash` |

---

## Database Schema

| Table               | Key Columns                                       | Description                    |
| ------------------- | ------------------------------------------------- | ------------------------------ |
| `learning_centres`  | id, lc_name, state, address, status               | 26 OUM centres across Malaysia |
| `rooms`             | id, lc_id (FK), room_name, room_type, capacity    | 4 room types per LC (104 total)|
| `bookings`          | id, room_id (FK), name, department, email, phone, booking_date, start_time, end_time, purpose, status | Booking requests |
| `admins`            | id, username, password_hash, lc_id (FK)           | Admin users                    |

**Room Types:** Discussion Room (10 pax), Meeting Room (20 pax), Training Room (30 pax), Computer Lab (40 pax)

**Booking Statuses:** `pending`, `approved`, `rejected`

---

## Features

### Public (Unauthenticated)
- **Room Booking Form** (`/`) — Select LC → select room → fill personal details → pick date/time → submit
- **Room Preview** — Visual card showing room image, type, and capacity on selection
- **Client-side Validation** — Required fields, email format, time order
- **Overlap Detection** — Server checks for conflicting bookings before creation

### Admin (Authenticated)
- **Login/Logout** (`/login`, `/admin/logout`) — Session-based authentication
- **Booking Management** (`/admin`) — Filterable table (by LC, status, date range, department) with approve/reject/delete actions
- **Booking Detail Modal** — Click a row to view full booking details
- **Analytics Dashboard** (`/dashboard`) — Summary stats + 5 Chart.js visualizations:
  - Bookings by Department (Doughnut)
  - Bookings Over Time (Line)
  - Bookings by Learning Centre (Horizontal Bar)
  - Room Utilization (Bar)
  - Peak Booking Hours (Bar)

### API Endpoints

| Method   | Endpoint                              | Auth     | Description                 |
| -------- | ------------------------------------- | -------- | --------------------------- |
| GET      | `/api/learning-centres`               | Public   | List active learning centres |
| GET      | `/api/rooms/<lc_id>`                  | Public   | List rooms for a centre     |
| POST     | `/api/bookings`                       | Public   | Create a new booking        |
| GET      | `/api/bookings`                       | Public*  | List bookings (filterable)  |
| PUT      | `/api/bookings/<id>/status`           | Admin    | Approve/reject a booking    |
| DELETE   | `/api/bookings/<id>`                  | Admin    | Delete a booking            |
| GET      | `/api/analytics`                      | Admin    | Aggregated analytics data   |

*\*List bookings is technically public at the API level but only rendered in the admin page behind `@login_required`.*

---

## UI/UX

- **Theme:** Dark mode with green (`#0d4f3c`, `#1a7a5c`) and cyan (`#00bcd4`) accents
- **Responsive:** Mobile-friendly with breakpoints at 1024px, 768px, 480px
- **Components:** Toast notifications, modal dialogs, status badges, filter bars, stat cards
- **Fonts:** Inter (body), Poppins (headings)

---

## Development Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment (optional)
cp .env.example .env

# 3. Seed the database with sample data
python seed.py

# 4. Run the development server
python app.py
# → http://localhost:5000
```

**Default Admin Credentials:** `admin` / `admin123`

---

## Development Roadmap

### Phase 1 — Core Improvements
- [ ] Add pagination to the bookings API and admin table
- [ ] Add server-side session timeout (currently only configured, not enforced)
- [ ] Protect `GET /api/bookings` with `@login_required`
- [ ] Add email notifications on booking status change (approve/reject)
- [ ] Add booking edit/update capability

### Phase 2 — User & Access Management
- [ ] Multi-admin support with role-based access (super admin vs LC admin)
- [ ] LC-scoped admin access (admins only manage their assigned LC)
- [ ] User registration / self-service portal for staff
- [ ] Password reset functionality

### Phase 3 — Enhanced Booking
- [ ] Recurring bookings (weekly/monthly)
- [ ] Booking calendar view (daily/weekly/monthly)
- [ ] File attachments (e.g., approval letters)
- [ ] Booking cancellation by the original requester
- [ ] Waitlist / queue system for fully booked slots

### Phase 4 — Reporting & Analytics
- [ ] Export bookings to CSV / Excel
- [ ] Date-range filtering on the analytics API
- [ ] Room utilization percentage (based on available hours)
- [ ] Monthly/quarterly summary reports

### Phase 5 — Production Readiness
- [ ] Switch to MariaDB with SQLAlchemy ORM
- [ ] Add CSRF protection and rate limiting
- [ ] Input sanitization and SQL injection hardening
- [ ] HTTPS / TLS configuration
- [ ] Deployment via Gunicorn + Nginx (or Docker)
- [ ] CI/CD pipeline with automated testing
- [ ] Structured logging and error monitoring
