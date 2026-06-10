# OUM Learning Centre Room Booking System

A full-stack web application for booking rooms at Open University Malaysia (OUM) Learning Centres across Malaysia. Built with Flask, SQLite, and vanilla JavaScript.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Database Design](#database-design)
- [API Reference](#api-reference)
- [User Interface](#user-interface)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Usage Guide](#usage-guide)
- [Development Roadmap](#development-roadmap)
- [Deployment Guide](#deployment-guide)
- [Troubleshooting](#troubleshooting)

---

## Overview

The OUM Room Booking System allows staff and faculty to reserve rooms at any of the 26 OUM Learning Centres nationwide. The system provides:

- **Public booking form** for submitting room reservation requests
- **Admin dashboard** for approving, rejecting, and managing bookings
- **Analytics dashboard** with visual charts and statistics
- **Real-time conflict detection** to prevent double-bookings

---

## Features

### Public Features (No Login Required)

| Feature | Description |
|---------|-------------|
| Room Booking Form | Multi-step form with LC selection, room selection, date/time picker |
| Room Preview | Visual card showing room image, type, and capacity on selection |
| Client-Side Validation | Required fields, email format, time order validation |
| Overlap Detection | Server checks for conflicting bookings before creation |
| Responsive Design | Mobile-friendly layout (breakpoints at 1024px, 768px, 480px) |

### Admin Features (Login Required)

| Feature | Description |
|---------|-------------|
| Booking Management | Filterable table with approve/reject/delete actions |
| Advanced Filters | Filter by LC, status, date range, department |
| Booking Detail Modal | Click any row to view full booking details |
| Analytics Dashboard | 5 interactive Chart.js visualizations + summary stats |
| Session Management | Secure login/logout with session-based authentication |

### Analytics Charts

1. **Bookings by Department** — Doughnut chart showing distribution across faculties
2. **Bookings Over Time** — Line chart showing booking trends by date
3. **Bookings by Learning Centre** — Horizontal bar chart comparing LC usage
4. **Room Utilization** — Bar chart showing most-booked rooms
5. **Peak Booking Hours** — Bar chart showing busiest time slots

---

## System Architecture

### High-Level Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser (Client)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ index.html  │  │ admin.html  │  │  dashboard.html     │ │
│  │ (Booking)   │  │ (Manage)    │  │  (Analytics)        │ │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘ │
│         │                │                     │            │
│         └────────────────┼─────────────────────┘            │
│                          │                                  │
│              ┌───────────▼───────────┐                      │
│              │    app.js (Vanilla)   │                      │
│              │  - IndexPage Module   │                      │
│              │  - AdminPage Module   │                      │
│              │  - Dashboard Module   │                      │
│              └───────────┬───────────┘                      │
└──────────────────────────┼──────────────────────────────────┘
                           │ HTTP / REST API
┌──────────────────────────┼──────────────────────────────────┐
│                    Flask Application                          │
│  ┌───────────────────────▼───────────────────────────────┐  │
│  │                    app.py                              │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐  │  │
│  │  │ Page Routes │  │ API Routes  │  │ Auth Logic   │  │  │
│  │  └─────────────┘  └─────────────┘  └──────────────┘  │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          │                                  │
│              ┌───────────▼───────────┐                      │
│              │    config.py          │                      │
│              │  - Environment vars   │                      │
│              │  - DB configuration   │                      │
│              └───────────┬───────────┘                      │
└──────────────────────────┼──────────────────────────────────┘
                           │
              ┌────────────▼────────────┐
              │   SQLite (dev.db)       │
              │   or MariaDB (prod)     │
              └─────────────────────────┘
```

### Design Pattern

- **Backend:** Monolithic Flask application handling page rendering (Jinja2) and REST API
- **Frontend:** Vanilla JavaScript using IIFE module pattern (no frameworks)
- **Communication:** JSON-based REST API with `fetch()` calls
- **Authentication:** Session-based with Flask `session` object

---

## Tech Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend | Python | 3.x | Server-side language |
| Framework | Flask | 3.x | Web framework |
| Security | Werkzeug | — | Password hashing |
| Config | python-dotenv | — | Environment variables |
| Database | SQLite | — | Development database |
| Database | MariaDB | — | Production database (optional) |
| Frontend | Vanilla JS | ES6+ | Client-side logic |
| Charts | Chart.js | CDN | Data visualization |
| Fonts | Google Fonts | — | Inter + Poppins |
| CSS | Custom | — | Dark royal blue theme |

---

## Project Structure

```
room6/
├── app.py                  # Main Flask application (369 lines)
│                           # - Database helpers
│                           # - Authentication decorator
│                           # - Page routes (/, /login, /admin, /dashboard)
│                           # - API endpoints (CRUD for bookings, analytics)
│
├── config.py               # Configuration class (26 lines)
│                           # - Loads .env via python-dotenv
│                           # - SQLite/MariaDB switching
│                           # - Session timeout setting
│
├── schema.sql              # Database schema DDL (45 lines)
│                           # - learning_centres table
│                           # - rooms table
│                           # - bookings table
│                           # - admins table
│
├── seed.py                 # Database seeder (220 lines)
│                           # - 26 OUM Learning Centres
│                           # - 104 rooms (4 per LC)
│                           # - 28 sample bookings
│                           # - Default admin user
│
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in git)
├── .env.example            # Environment template
├── dev.db                  # SQLite database file
├── plan.md                 # Project plan and roadmap
│
├── templates/              # Jinja2 HTML templates
│   ├── index.html          # Public booking form (152 lines)
│   ├── login.html          # Admin login page (54 lines)
│   ├── admin.html          # Booking management (118 lines)
│   └── dashboard.html      # Analytics dashboard (141 lines)
│
└── static/
    ├── css/
    │   └── style.css       # Royal blue theme stylesheet (1093 lines)
    │                       # - CSS custom properties
    │                       # - Component styles (nav, forms, tables, modals)
    │                       # - Responsive breakpoints
    │                       # - Animations (toast, modal, spinner)
    │
    ├── js/
    │   └── app.js          # Frontend logic (715 lines)
    │                       # - IIFE module pattern
    │                       # - IndexPage: booking form handling
    │                       # - AdminPage: booking management
    │                       # - DashboardPage: Chart.js rendering
    │                       # - API wrapper, toast, modal utilities
    │
    └── images/rooms/       # Room type illustrations
        ├── discussion_room.svg
        ├── meeting_room.svg
        ├── training_room.svg
        └── computer_lab.svg
```

---

## Database Design

### Entity Relationship Diagram

```
┌─────────────────────┐       ┌─────────────────────┐
│  learning_centres   │       │       admins        │
├─────────────────────┤       ├─────────────────────┤
│ id (PK)             │◄──────│ lc_id (FK)          │
│ lc_name             │       │ id (PK)             │
│ state               │       │ username            │
│ address             │       │ password_hash       │
│ status              │       │ created_at          │
└──────────┬──────────┘       └─────────────────────┘
           │
           │ 1:N
           ▼
┌─────────────────────┐
│       rooms         │
├─────────────────────┤
│ id (PK)             │
│ lc_id (FK)          │
│ room_name           │
│ room_type           │
│ capacity            │
│ image_path          │
│ status              │
└──────────┬──────────┘
           │
           │ 1:N
           ▼
┌─────────────────────┐
│      bookings       │
├─────────────────────┤
│ id (PK)             │
│ room_id (FK)        │
│ name                │
│ department          │
│ email               │
│ phone               │
│ booking_date        │
│ start_time          │
│ end_time            │
│ purpose             │
│ status              │
│ created_at          │
│ updated_at          │
└─────────────────────┘
```

### Table Specifications

#### `learning_centres`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique LC identifier |
| lc_name | TEXT | NOT NULL | Learning centre name |
| state | TEXT | NOT NULL | Malaysian state |
| address | TEXT | — | Full address |
| status | TEXT | DEFAULT 'active' | active/inactive |

#### `rooms`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique room identifier |
| lc_id | INTEGER | NOT NULL, FK → learning_centres(id) | Parent LC |
| room_name | TEXT | NOT NULL | Room display name |
| room_type | TEXT | NOT NULL | Discussion/Meeting/Training/Computer Lab |
| capacity | INTEGER | NOT NULL | Maximum occupancy |
| image_path | TEXT | — | SVG image path |
| status | TEXT | DEFAULT 'active' | active/inactive |

#### `bookings`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique booking identifier |
| room_id | INTEGER | NOT NULL, FK → rooms(id) | Booked room |
| name | TEXT | NOT NULL | Booker's full name |
| department | TEXT | NOT NULL | Faculty/department |
| email | TEXT | NOT NULL | Contact email |
| phone | TEXT | NOT NULL | Contact phone |
| booking_date | TEXT | NOT NULL | Date (YYYY-MM-DD) |
| start_time | TEXT | NOT NULL | Start time (HH:MM) |
| end_time | TEXT | NOT NULL | End time (HH:MM) |
| purpose | TEXT | — | Booking purpose |
| status | TEXT | DEFAULT 'pending' | pending/approved/rejected |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Last update time |

#### `admins`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique admin identifier |
| username | TEXT | NOT NULL, UNIQUE | Login username |
| password_hash | TEXT | NOT NULL | Hashed password |
| lc_id | INTEGER | FK → learning_centres(id) | Assigned LC (optional) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Creation time |

### Seed Data Summary

| Data | Count | Details |
|------|-------|---------|
| Learning Centres | 26 | All Malaysian states + WP Labuan |
| Rooms | 104 | 4 room types × 26 LCs |
| Bookings | 28 | 10 pending, 12 approved, 6 rejected |
| Admins | 1 | username: `admin`, password: `admin123` |

**Room Types:**
| Type | Capacity | Image |
|------|----------|-------|
| Discussion Room | 10 | `discussion_room.svg` |
| Meeting Room | 20 | `meeting_room.svg` |
| Training Room | 30 | `training_room.svg` |
| Computer Lab | 40 | `computer_lab.svg` |

---

## API Reference

### Base URL
```
http://localhost:5000
```

### Endpoints

#### GET `/api/learning-centres`
Returns all active learning centres.

**Authentication:** Public

**Response:**
```json
[
  {
    "id": 1,
    "lc_name": "LC Kuala Lumpur",
    "state": "W.P. Kuala Lumpur",
    "address": "Jalan Tun Ismail, 50400 Kuala Lumpur",
    "status": "active"
  }
]
```

---

#### GET `/api/rooms/<lc_id>`
Returns all active rooms for a specific learning centre.

**Authentication:** Public

**Parameters:**
| Name | Type | Description |
|------|------|-------------|
| lc_id | integer | Learning centre ID (URL path) |

**Response:**
```json
[
  {
    "id": 1,
    "lc_id": 1,
    "room_name": "Discussion Room",
    "room_type": "Discussion",
    "capacity": 10,
    "image_path": "static/images/rooms/discussion_room.svg",
    "status": "active"
  }
]
```

---

#### POST `/api/bookings`
Creates a new booking request.

**Authentication:** Public

**Request Body (JSON):**
```json
{
  "name": "Ahmad bin Hassan",
  "department": "Faculty of IT",
  "email": "ahmad.hassan@oum.edu.my",
  "phone": "012-345 6789",
  "room_id": 1,
  "booking_date": "2026-06-15",
  "start_time": "09:00",
  "end_time": "11:00",
  "purpose": "Tutorial session"
}
```

**Required Fields:** name, department, email, phone, room_id, booking_date, start_time, end_time

**Response (201):**
```json
{
  "id": 29,
  "message": "Booking created successfully."
}
```

**Error Responses:**
| Status | Condition |
|--------|-----------|
| 400 | Missing required fields or invalid time order |
| 409 | Time slot overlaps with existing booking |

---

#### GET `/api/bookings`
Returns bookings with optional filters.

**Authentication:** Public (API level), Admin (UI level)

**Query Parameters:**
| Name | Type | Description |
|------|------|-------------|
| lc_id | integer | Filter by learning centre |
| status | string | Filter by status (pending/approved/rejected) |
| date_from | string | Filter bookings from date (YYYY-MM-DD) |
| date_to | string | Filter bookings until date (YYYY-MM-DD) |
| department | string | Filter by department |
| room_id | integer | Filter by room |

**Response:**
```json
[
  {
    "id": 1,
    "name": "Ahmad bin Hassan",
    "department": "Faculty of IT",
    "email": "ahmad.hassan@oum.edu.my",
    "phone": "012-345 6789",
    "room_id": 1,
    "booking_date": "2026-06-10",
    "start_time": "08:00",
    "end_time": "10:00",
    "purpose": "Tutorial session",
    "status": "pending",
    "room_name": "Discussion Room",
    "room_type": "Discussion",
    "capacity": 10,
    "image_path": "static/images/rooms/discussion_room.svg",
    "lc_name": "LC Kuala Lumpur",
    "state": "W.P. Kuala Lumpur",
    "created_at": "2026-06-10 08:00:00",
    "updated_at": "2026-06-10 08:00:00"
  }
]
```

---

#### PUT `/api/bookings/<booking_id>/status`
Updates booking status (approve/reject).

**Authentication:** Admin Required

**Request Body (JSON):**
```json
{
  "status": "approved"
}
```

**Valid Status Values:** `approved`, `rejected`, `pending`

**Response:**
```json
{
  "message": "Booking status updated to approved.",
  "id": 1
}
```

**Error Responses:**
| Status | Condition |
|--------|-----------|
| 400 | Invalid status value |
| 404 | Booking not found |

---

#### DELETE `/api/bookings/<booking_id>`
Deletes a booking permanently.

**Authentication:** Admin Required

**Response:**
```json
{
  "message": "Booking deleted.",
  "id": 1
}
```

**Error Responses:**
| Status | Condition |
|--------|-----------|
| 404 | Booking not found |

---

#### GET `/api/analytics`
Returns aggregated booking statistics.

**Authentication:** Admin Required

**Response:**
```json
{
  "total_bookings": 28,
  "by_status": {
    "pending": 10,
    "approved": 12,
    "rejected": 6
  },
  "by_department": [
    {"department": "Faculty of IT", "count": 8},
    {"department": "Faculty of Business", "count": 6}
  ],
  "by_lc": [
    {"lc_name": "LC Kuala Lumpur", "state": "W.P. Kuala Lumpur", "count": 5}
  ],
  "over_time": [
    {"booking_date": "2026-05-11", "count": 2}
  ],
  "by_room": [
    {"room_name": "Discussion Room", "room_type": "Discussion", "count": 10}
  ],
  "peak_hours": [
    {"start_time": "08:00", "count": 5}
  ]
}
```

---

## User Interface

### Theme: Royal Blue (Dark Mode)

The UI uses a dark theme with royal blue accents matching OUM's brand identity.

**Color Palette:**
| Role | Hex Code | Usage |
|------|----------|-------|
| Primary Deep | `#0d1f5c` | Gradient starts, deep backgrounds |
| Primary Dark | `#1a3a8a` | Buttons, borders |
| Primary Bright | `#2962ff` | Active states, highlights |
| Accent | `#2979ff` | Links, icons, charts |
| Accent Light | `#448aff` | Hover states |
| Accent Lighter | `#82b1ff` | Secondary highlights |
| Background | `#0a0f14` | Page background |
| Surface | `#1a2332` | Cards, panels |
| Text Primary | `#ffffff` | Headings |
| Text Secondary | `#a0aec0` | Body text |

**Typography:**
- **Body:** Inter (400, 500, 600, 700)
- **Headings:** Poppins (500, 600, 700)

### Page Screenshots

#### Public Booking Form (`/`)
- Hero section with "Book a Room" heading
- Multi-field booking form with validation
- Learning Centre and Room dropdowns with live preview
- Date/time pickers with min-date constraint

#### Admin Login (`/login`)
- Centered login card with OUM logo
- Username/password fields
- Error message display

#### Admin Panel (`/admin`)
- Filter bar (LC, status, date range, department)
- Sortable bookings table
- Inline approve/reject/delete actions
- Click-to-view detail modal

#### Analytics Dashboard (`/dashboard`)
- 4 summary stat cards (total, approved, rejected, pending)
- 5 Chart.js visualizations
- Filter by LC and date range

---

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Installation

```bash
# 1. Clone or navigate to the project directory
cd d:\Documents\Qoder\helmi\qoder\room6

# 2. Create a virtual environment (recommended)
py -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Configure environment variables (optional)
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux

# 5. Seed the database with sample data
py seed.py

# 6. Start the development server
py app.py

# Server runs at: http://127.0.0.1:5000
```

### Default Admin Credentials

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

> **Warning:** Change these credentials immediately in production.

---

## Configuration

### Environment Variables (`.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_TYPE` | `sqlite` | Database type: `sqlite` or `mariadb` |
| `DB_PATH` | `dev.db` | SQLite database file path |
| `SECRET_KEY` | `oum-room-booking-secret-key-2024` | Flask session secret |
| `SESSION_TIMEOUT` | `30` | Session timeout in minutes |
| `DB_HOST` | `localhost` | MariaDB host (if DB_TYPE=mariadb) |
| `DB_PORT` | `3306` | MariaDB port |
| `DB_NAME` | `oum_booking` | MariaDB database name |
| `DB_USER` | `root` | MariaDB username |
| `DB_PASSWORD` | — | MariaDB password |

### Example `.env` for Development
```env
DB_TYPE=sqlite
DB_PATH=dev.db
SECRET_KEY=change-this-to-a-random-string
SESSION_TIMEOUT=30
```

### Example `.env` for Production (MariaDB)
```env
DB_TYPE=mariadb
DB_HOST=db.oum.edu.my
DB_PORT=3306
DB_NAME=oum_booking
DB_USER=app_user
DB_PASSWORD=strong-password-here
SECRET_KEY=generate-a-long-random-secret
SESSION_TIMEOUT=30
```

---

## Usage Guide

### For Public Users

1. **Navigate** to `http://localhost:5000`
2. **Fill** in your personal details (name, department, email, phone)
3. **Select** a Learning Centre from the dropdown (26 available)
4. **Select** a Room (4 types per LC, preview card appears)
5. **Choose** booking date, start time, and end time
6. **Optionally** add a purpose/remark
7. **Click** "Submit Booking"
8. Your booking enters **pending** status awaiting admin approval

### For Administrators

1. **Login** at `http://localhost:5000/login`
2. **View** all bookings in the Admin panel (`/admin`)
3. **Filter** bookings by LC, status, date range, or department
4. **Approve/Reject** pending bookings with one click
5. **Click** any row to view full booking details
6. **Delete** any booking if needed
7. **Navigate** to Dashboard (`/dashboard`) for analytics
8. **View** charts showing booking trends, department usage, peak hours

---

## Development Roadmap

### Phase 1 — Core Improvements
- [ ] Add pagination to the bookings API and admin table
- [ ] Enforce server-side session timeout
- [ ] Protect `GET /api/bookings` with `@login_required`
- [ ] Add email notifications on booking status change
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

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `Python was not found` | Use `py` instead of `python` on Windows |
| `No module named 'flask'` | Run `pip install -r requirements.txt` |
| Database empty / no LCs | Run `py seed.py` to populate the database |
| LC dropdown empty | Check browser console for JS errors; ensure seed was run |
| `Address already in use` | Kill existing process on port 5000 or change port |
| Charts not rendering | Ensure internet connection (Chart.js loads from CDN) |
| Login fails | Default credentials: `admin` / `admin123`; re-run seed if needed |

### Checking Database Contents
```bash
py -c "import sqlite3; conn = sqlite3.connect('dev.db'); print('LCs:', conn.execute('SELECT COUNT(*) FROM learning_centres').fetchone()[0]); print('Rooms:', conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0]); print('Bookings:', conn.execute('SELECT COUNT(*) FROM bookings').fetchone()[0]); conn.close()"
```

### Resetting the Database
```bash
# Delete and recreate
del dev.db           # Windows
# rm dev.db          # macOS/Linux

# Re-seed
py seed.py

# Restart server
py app.py
```

---

## Deployment Guide

### Production Architecture

```
Internet
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                    Nginx (Port 80/443)                    │
│  - Reverse proxy                                         │
│  - SSL/TLS termination (Let's Encrypt)                   │
│  - Static file serving (/static/ → cached 30d)           │
│  - Security headers (X-Frame-Options, XSS-Protection)    │
└────────────────────┬────────────────────────────────────┘
                     │ proxy_pass
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Gunicorn WSGI (Port 8000)                    │
│  - 3 worker processes                                    │
│  - 120s timeout                                          │
│  - Access + error logging                                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  Flask Application                        │
│  - app.py (routes, API, auth)                            │
│  - config.py (environment)                               │
│  - Jinja2 templates + static assets                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  SQLite Database                          │
│  - production.db                                         │
│  - 26 LCs, 104 rooms, sample bookings                    │
└─────────────────────────────────────────────────────────┘
```

### Prerequisites

| Component | Purpose |
|-----------|--------|
| Ubuntu 20.04+ | Server OS |
| Python 3.8+ | Runtime |
| Nginx | Reverse proxy + static files |
| Gunicorn | Production WSGI server |
| Git | Version control / deployment |

### Step 1: Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python, Nginx, Git
sudo apt install -y python3 python3-pip python3-venv nginx git
```

### Step 2: Clone and Set Up Project

```bash
# Create app directory
sudo mkdir -p /var/www/oum-booking
cd /var/www/oum-booking

# Clone from GitHub
git clone https://github.com/YOUR_USERNAME/oum-room-booking.git .

# Set ownership
sudo chown -R $USER:$USER /var/www/oum-booking
```

### Step 3: Python Environment

```bash
cd /var/www/oum-booking

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies + Gunicorn
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

### Step 4: Configure Environment

```bash
cp .env.example .env
nano .env
```

Production `.env`:
```env
DB_TYPE=sqlite
DB_PATH=/var/www/oum-booking/production.db
SECRET_KEY=<generate-with-python3-c-secrets-token_hex-32>
SESSION_TIMEOUT=30
```

Generate a strong secret key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Step 5: Initialize Database with Sample Data

```bash
source /var/www/oum-booking/venv/bin/activate
cd /var/www/oum-booking

# Seed database
python3 seed.py

# Verify
python3 -c "
import sqlite3
conn = sqlite3.connect('production.db')
print('LCs:', conn.execute('SELECT COUNT(*) FROM learning_centres').fetchone()[0])
print('Rooms:', conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0])
print('Bookings:', conn.execute('SELECT COUNT(*) FROM bookings').fetchone()[0])
conn.close()
"
```

### Step 6: Create WSGI Entry Point

Create `/var/www/oum-booking/wsgi.py`:
```python
from app import app, init_db_if_needed

init_db_if_needed()

if __name__ == "__main__":
    app.run()
```

### Step 7: Test Gunicorn

```bash
source /var/www/oum-booking/venv/bin/activate
cd /var/www/oum-booking

# Test (Ctrl+C to stop)
gunicorn --bind 0.0.0.0:8000 --workers 3 wsgi:app
```

Visit `http://YOUR_SERVER_IP:8000` to verify, then stop with Ctrl+C.

### Step 8: Create Systemd Service

```bash
sudo nano /etc/systemd/system/oum-booking.service
```

```ini
[Unit]
Description=OUM Room Booking System
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/var/www/oum-booking
Environment="PATH=/var/www/oum-booking/venv/bin"
EnvironmentFile=/var/www/oum-booking/.env
ExecStart=/var/www/oum-booking/venv/bin/gunicorn \
    --bind 127.0.0.1:8000 \
    --workers 3 \
    --timeout 120 \
    --access-logfile /var/log/oum-booking/access.log \
    --error-logfile /var/log/oum-booking/error.log \
    wsgi:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo mkdir -p /var/log/oum-booking
sudo chown -R www-data:www-data /var/www/oum-booking
sudo chown -R www-data:www-data /var/log/oum-booking

sudo systemctl daemon-reload
sudo systemctl enable oum-booking
sudo systemctl start oum-booking
sudo systemctl status oum-booking
```

### Step 9: Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/oum-booking
```

```nginx
server {
    listen 80;
    server_name your-domain.com;    # Replace with domain or server IP

    # Static files (cached 30 days)
    location /static/ {
        alias /var/www/oum-booking/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Proxy to Gunicorn
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/oum-booking /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

### Step 10: File Permissions

```bash
sudo chown -R www-data:www-data /var/www/oum-booking/production.db
sudo chmod 664 /var/www/oum-booking/production.db
sudo chmod -R 755 /var/www/oum-booking/static/
```

### Step 11: (Optional) HTTPS with Let's Encrypt

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
sudo certbot renew --dry-run
```

### Step 12: Firewall

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

### Server Management Commands

| Action | Command |
|--------|--------|
| Check app status | `sudo systemctl status oum-booking` |
| Restart app | `sudo systemctl restart oum-booking` |
| View app logs | `sudo journalctl -u oum-booking -f` |
| View error log | `tail -f /var/log/oum-booking/error.log` |
| View access log | `tail -f /var/log/oum-booking/access.log` |
| Reload Nginx | `sudo systemctl reload nginx` |
| Reseed database | `cd /var/www/oum-booking && source venv/bin/activate && python3 seed.py` |

### Post-Deployment Checklist

- [ ] Change default admin password (`admin` / `admin123`)
- [ ] Set a strong `SECRET_KEY` in `.env`
- [ ] Verify static files load (CSS, JS, SVGs)
- [ ] Test booking form end-to-end
- [ ] Test admin login, approve/reject
- [ ] Set up HTTPS (if using a domain)
- [ ] Configure regular database backups

---

## License

This project is developed for Open University Malaysia (OUM) internal use.

---

*Document version: 1.1 — June 2026*
