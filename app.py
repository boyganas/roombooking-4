import os
import sqlite3
from functools import wraps
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, jsonify, g
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

DB_PATH = Config.DB_PATH if Config.DB_TYPE == 'sqlite' else 'dev.db'


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    """Get a database connection for the current request context."""
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    """Close the database connection when the app context ends."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db_if_needed():
    """Auto-initialize the database from schema.sql if it doesn't exist."""
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON")
        with open('schema.sql', 'r') as f:
            conn.executescript(f.read())
        conn.close()


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def login_required(f):
    """Decorator to require login for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/admin/login', methods=['POST'])
def admin_login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')

    if not username or not password:
        return render_template('login.html', error='Username and password are required.')

    db = get_db()
    admin = db.execute(
        "SELECT * FROM admins WHERE username = ?", (username,)
    ).fetchone()

    if admin and check_password_hash(admin['password_hash'], password):
        session['admin_id'] = admin['id']
        session['admin_username'] = admin['username']
        session['admin_lc_id'] = admin['lc_id']
        return redirect(url_for('admin'))
    else:
        return render_template('login.html', error='Invalid username or password.')


@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/admin')
@login_required
def admin():
    return render_template('admin.html')


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')


# ---------------------------------------------------------------------------
# API routes – Learning Centres
# ---------------------------------------------------------------------------

@app.route('/api/learning-centres')
def api_learning_centres():
    db = get_db()
    centres = db.execute(
        "SELECT * FROM learning_centres WHERE status = 'active' ORDER BY lc_name"
    ).fetchall()
    return jsonify([dict(row) for row in centres])


# ---------------------------------------------------------------------------
# API routes – Rooms
# ---------------------------------------------------------------------------

@app.route('/api/rooms/<int:lc_id>')
def api_rooms(lc_id):
    db = get_db()
    rooms = db.execute(
        "SELECT * FROM rooms WHERE lc_id = ? AND status = 'active' ORDER BY room_name",
        (lc_id,)
    ).fetchall()
    return jsonify([dict(row) for row in rooms])


# ---------------------------------------------------------------------------
# API routes – Bookings
# ---------------------------------------------------------------------------

@app.route('/api/bookings', methods=['POST'])
def api_create_booking():
    data = request.get_json(silent=True) or request.form

    # Required fields
    required = ['name', 'department', 'email', 'phone', 'room_id', 'booking_date', 'start_time', 'end_time']
    missing = [f for f in required if not data.get(f)]
    if missing:
        return jsonify({'error': f'Missing required fields: {", ".join(missing)}'}), 400

    room_id = data['room_id']
    booking_date = data['booking_date']
    start_time = data['start_time']
    end_time = data['end_time']

    # Validate time order
    if start_time >= end_time:
        return jsonify({'error': 'End time must be after start time.'}), 400

    # Check time overlap with existing approved/pending bookings
    db = get_db()
    overlapping = db.execute(
        """SELECT id, name, start_time, end_time FROM bookings
           WHERE room_id = ?
             AND booking_date = ?
             AND status IN ('approved', 'pending')
             AND start_time < ?
             AND end_time > ?""",
        (room_id, booking_date, end_time, start_time)
    ).fetchall()

    if overlapping:
        conflict = overlapping[0]
        return jsonify({
            'error': f'Time slot overlaps with existing booking (ID: {conflict["id"]}, '
                     f'{conflict["name"]}, {conflict["start_time"]}-{conflict["end_time"]}).'
        }), 409

    cursor = db.execute(
        """INSERT INTO bookings
           (name, department, email, phone, room_id, booking_date, start_time, end_time, purpose, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')""",
        (
            data['name'], data['department'], data['email'], data['phone'],
            room_id, booking_date, start_time, end_time,
            data.get('purpose', '')
        )
    )
    db.commit()

    return jsonify({'id': cursor.lastrowid, 'message': 'Booking created successfully.'}), 201


@app.route('/api/bookings')
def api_list_bookings():
    db = get_db()

    query = """
        SELECT b.*, r.room_name, r.room_type, r.capacity, r.image_path,
               lc.lc_name, lc.state
        FROM bookings b
        JOIN rooms r ON b.room_id = r.id
        JOIN learning_centres lc ON r.lc_id = lc.id
        WHERE 1=1
    """
    params = []

    # Optional filters
    lc_id = request.args.get('lc_id')
    if lc_id:
        query += " AND r.lc_id = ?"
        params.append(lc_id)

    status = request.args.get('status')
    if status:
        query += " AND b.status = ?"
        params.append(status)

    date_from = request.args.get('date_from')
    if date_from:
        query += " AND b.booking_date >= ?"
        params.append(date_from)

    date_to = request.args.get('date_to')
    if date_to:
        query += " AND b.booking_date <= ?"
        params.append(date_to)

    department = request.args.get('department')
    if department:
        query += " AND b.department = ?"
        params.append(department)

    room_id = request.args.get('room_id')
    if room_id:
        query += " AND b.room_id = ?"
        params.append(room_id)

    query += " ORDER BY b.booking_date DESC, b.start_time ASC"

    bookings = db.execute(query, params).fetchall()
    return jsonify([dict(row) for row in bookings])


@app.route('/api/bookings/<int:booking_id>/status', methods=['PUT'])
@login_required
def api_update_booking_status(booking_id):
    data = request.get_json(silent=True) or {}
    new_status = data.get('status')

    if new_status not in ('approved', 'rejected', 'pending'):
        return jsonify({'error': 'Invalid status. Must be approved, rejected, or pending.'}), 400

    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()

    if not booking:
        return jsonify({'error': 'Booking not found.'}), 404

    now = datetime.now().isoformat()
    db.execute(
        "UPDATE bookings SET status = ?, updated_at = ? WHERE id = ?",
        (new_status, now, booking_id)
    )
    db.commit()

    return jsonify({'message': f'Booking status updated to {new_status}.', 'id': booking_id})


@app.route('/api/bookings/<int:booking_id>', methods=['DELETE'])
@login_required
def api_delete_booking(booking_id):
    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()

    if not booking:
        return jsonify({'error': 'Booking not found.'}), 404

    db.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    db.commit()

    return jsonify({'message': 'Booking deleted.', 'id': booking_id})


# ---------------------------------------------------------------------------
# API routes – Analytics (protected)
# ---------------------------------------------------------------------------

@app.route('/api/analytics')
@login_required
def api_analytics():
    db = get_db()

    # Total bookings
    total_bookings = db.execute("SELECT COUNT(*) as count FROM bookings").fetchone()['count']

    # By status
    by_status_rows = db.execute(
        "SELECT status, COUNT(*) as count FROM bookings GROUP BY status"
    ).fetchall()
    by_status = {row['status']: row['count'] for row in by_status_rows}

    # By department
    by_department_rows = db.execute(
        "SELECT department, COUNT(*) as count FROM bookings GROUP BY department ORDER BY count DESC"
    ).fetchall()
    by_department = [dict(row) for row in by_department_rows]

    # By learning centre
    by_lc_rows = db.execute(
        """SELECT lc.lc_name, lc.state, COUNT(*) as count
           FROM bookings b
           JOIN rooms r ON b.room_id = r.id
           JOIN learning_centres lc ON r.lc_id = lc.id
           GROUP BY lc.id
           ORDER BY count DESC"""
    ).fetchall()
    by_lc = [dict(row) for row in by_lc_rows]

    # Over time (by booking_date)
    over_time_rows = db.execute(
        "SELECT booking_date, COUNT(*) as count FROM bookings GROUP BY booking_date ORDER BY booking_date"
    ).fetchall()
    over_time = [dict(row) for row in over_time_rows]

    # By room
    by_room_rows = db.execute(
        """SELECT r.room_name, r.room_type, COUNT(*) as count
           FROM bookings b
           JOIN rooms r ON b.room_id = r.id
           GROUP BY r.id
           ORDER BY count DESC"""
    ).fetchall()
    by_room = [dict(row) for row in by_room_rows]

    # Peak hours
    peak_hours_rows = db.execute(
        "SELECT start_time, COUNT(*) as count FROM bookings GROUP BY start_time ORDER BY count DESC"
    ).fetchall()
    peak_hours = [dict(row) for row in peak_hours_rows]

    return jsonify({
        'total_bookings': total_bookings,
        'by_status': by_status,
        'by_department': by_department,
        'by_lc': by_lc,
        'over_time': over_time,
        'by_room': by_room,
        'peak_hours': peak_hours,
    })


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    init_db_if_needed()
    app.run(debug=True, port=5000)
