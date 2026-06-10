import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from config import Config

DB_PATH = Config.DB_PATH if Config.DB_TYPE == 'sqlite' else 'dev.db'

LEARNING_CENTRES = [
    (1, 'LC Kuala Lumpur', 'W.P. Kuala Lumpur', 'Jalan Tun Ismail, 50400 Kuala Lumpur'),
    (2, 'LC Petaling Jaya', 'Selangor', 'Jalan University, 46200 Petaling Jaya'),
    (3, 'LC Shah Alam', 'Selangor', 'Seksyen 7, 40000 Shah Alam'),
    (4, 'LC Ipoh', 'Perak', 'Jalan Sultan Idris Shah, 30000 Ipoh'),
    (5, 'LC Penang', 'Pulau Pinang', 'Jalan Sultan Ahmad Shah, 10050 Georgetown'),
    (6, 'LC Johor Bahru', 'Johor', 'Jalan Ayer Molek, 80000 Johor Bahru'),
    (7, 'LC Melaka', 'Melaka', 'Jalan Merdeka, 75000 Melaka'),
    (8, 'LC Kuantan', 'Pahang', 'Jalan Beserah, 25200 Kuantan'),
    (9, 'LC Kota Bharu', 'Kelantan', 'Jalan Sultan Ibrahim, 15000 Kota Bharu'),
    (10, 'LC Kuala Terengganu', 'Terengganu', 'Jalan Sultan Mizan, 20000 Kuala Terengganu'),
    (11, 'LC Alor Setar', 'Kedah', 'Jalan Sultan Abdul Hamid, 05000 Alor Setar'),
    (12, 'LC Seremban', 'Negeri Sembilan', 'Jalan Dato\' Abdul Malek, 70000 Seremban'),
    (13, 'LC Kota Kinabalu', 'Sabah', 'Jalan Gaya, 88000 Kota Kinabalu'),
    (14, 'LC Sandakan', 'Sabah', 'Jalan Leila, 90000 Sandakan'),
    (15, 'LC Tawau', 'Sabah', 'Jalan Dunlop, 91000 Tawau'),
    (16, 'LC Kuching', 'Sarawak', 'Jalan Padungan, 93000 Kuching'),
    (17, 'LC Sibu', 'Sarawak', 'Jalan Kampung Nyabor, 96000 Sibu'),
    (18, 'LC Miri', 'Sarawak', 'Jalan Brooke, 98000 Miri'),
    (19, 'LC Taiping', 'Perak', 'Jalan Taming Sari, 34000 Taiping'),
    (20, 'LC Batu Pahat', 'Johor', 'Jalan Rahmat, 83000 Batu Pahat'),
    (21, 'LC Seri Iskandar', 'Perak', 'Jalan Iskandar, 32600 Seri Iskandar'),
    (22, 'LC Greenhill', 'Sabah', 'Jalan Greenhill, 88300 Kota Kinabalu'),
    (23, 'LC Temerloh', 'Pahang', 'Jalan Temerloh-Mentakab, 28000 Temerloh'),
    (24, 'LC Segamat', 'Johor', 'Jalan Genuang, 85000 Segamat'),
    (25, 'LC Mukah', 'Sarawak', 'Jalan Setia Raja, 96400 Mukah'),
    (26, 'LC Labuan', 'W.P. Labuan', 'Jalan Merdeka, 87000 Labuan'),
]

ROOM_TYPES = [
    ('Discussion Room', 'Discussion', 10, 'static/images/rooms/discussion_room.svg'),
    ('Meeting Room', 'Meeting', 20, 'static/images/rooms/meeting_room.svg'),
    ('Training Room', 'Training', 30, 'static/images/rooms/training_room.svg'),
    ('Computer Lab', 'Computer Lab', 40, 'static/images/rooms/computer_lab.svg'),
]

DEPARTMENTS = [
    'Faculty of IT',
    'Faculty of Business',
    'Faculty of Education',
    'Administration',
    'Student Affairs',
]

MALAYSIAN_NAMES = [
    'Ahmad bin Hassan', 'Siti Aminah binti Ismail', 'Raj Kumar a/l Muthu',
    'Lee Wei Ming', 'Nurul Hidayah binti Abdullah', 'Muhammad Firdaus bin Yusof',
    'Tan Siew Ling', 'Priya a/p Subramaniam', 'Lim Chong Wei',
    'Fatimah binti Omar', 'Kavitha a/p Rajan', 'Ong Kim Lai',
    'Mohd Azlan bin Ibrahim', 'Saraswathy a/p Narayanan', 'Wong Hock Seng',
    'Nur Aisyah binti Rahman', 'Siva a/l Kuppusamy', 'Chin Wai Fun',
    'Mohd Farid bin Ahmad', 'Lakshmi a/p Venugopal', 'Teoh Chye Hock',
    'Zainab binti Mohd', 'Arjun a/l Krishnan', 'Yap Sze Ling',
    'Hafiz bin Mohd Noor', 'Deepa a/p Chandran', 'Liew Kar Mee',
    'Siti Nurhaliza binti Md Noor', 'Vijay a/l Samy', 'Ho Siew Eng',
]

EMAILS = [
    'ahmad.hassan@oum.edu.my', 'siti.aminah@oum.edu.my', 'raj.kumar@oum.edu.my',
    'lee.weiming@oum.edu.my', 'nurul.hidayah@oum.edu.my', 'muhammad.firdaus@oum.edu.my',
    'tan.siewling@oum.edu.my', 'priya.subramaniam@oum.edu.my', 'lim.chongwei@oum.edu.my',
    'fatimah.omar@oum.edu.my', 'kavitha.rajan@oum.edu.my', 'ong.kimlai@oum.edu.my',
    'mohd.azlan@oum.edu.my', 'saraswathy.narayanan@oum.edu.my', 'wong.hockseng@oum.edu.my',
    'nur.aisyah@oum.edu.my', 'siva.kuppusamy@oum.edu.my', 'chin.waifun@oum.edu.my',
    'mohd.farid@oum.edu.my', 'lakshmi.venugopal@oum.edu.my', 'teoh.chyehock@oum.edu.my',
    'zainab.mohd@oum.edu.my', 'arjun.krishnan@oum.edu.my', 'yap.szeling@oum.edu.my',
    'hafiz.mohdnoor@oum.edu.my', 'deepa.chandran@oum.edu.my', 'liew.karmee@oum.edu.my',
    'siti.nurhaliza@oum.edu.my', 'vijay.samy@oum.edu.my', 'ho.sieweng@oum.edu.my',
]

PHONES = [
    '012-345 6789', '013-456 7890', '014-567 8901', '016-678 9012',
    '017-789 0123', '018-890 1234', '019-901 2345', '011-012 3456',
    '012-123 4567', '013-234 5678', '014-345 6789', '016-456 7890',
    '017-567 8901', '018-678 9012', '019-789 0123', '011-890 1234',
    '012-901 2345', '013-012 3456', '014-123 4567', '016-234 5678',
    '017-345 6789', '018-456 7890', '019-567 8901', '011-678 9012',
    '012-789 0123', '013-890 1234', '014-901 2345', '016-012 3456',
    '017-123 4567', '018-234 5678',
]

TIME_SLOTS = [
    ('08:00', '10:00'),
    ('10:00', '12:00'),
    ('12:00', '14:00'),
    ('14:00', '16:00'),
    ('16:00', '18:00'),
    ('09:00', '11:00'),
    ('11:00', '13:00'),
    ('13:00', '15:00'),
    ('15:00', '17:00'),
]

PURPOSES = [
    'Tutorial session', 'Staff meeting', 'Workshop', 'Exam preparation',
    'Student consultation', 'Project presentation', 'Seminar', 'Training program',
    'Committee meeting', 'Lecture', 'Group study session', 'Research discussion',
    'Faculty briefing', 'Orientation session', 'Team building activity',
]

BOOKINGS_DATA = [
    # ~10 pending
    (0, 0, 1, -5, 0, 0, 0, 'pending', 'Tutorial session'),
    (1, 1, 5, -3, 1, 1, 1, 'pending', 'Staff meeting'),
    (2, 2, 10, -1, 2, 2, 2, 'pending', 'Workshop'),
    (3, 3, 15, 0, 3, 3, 3, 'pending', 'Exam preparation'),
    (4, 4, 20, 1, 4, 0, 4, 'pending', 'Student consultation'),
    (5, 0, 3, 2, 5, 1, 5, 'pending', 'Project presentation'),
    (6, 1, 8, 3, 6, 2, 0, 'pending', 'Seminar'),
    (7, 2, 13, 5, 7, 3, 1, 'pending', 'Training program'),
    (8, 3, 18, 7, 8, 4, 2, 'pending', 'Committee meeting'),
    (9, 4, 23, 10, 0, 0, 3, 'pending', 'Lecture'),
    # ~12 approved
    (10, 0, 2, -30, 1, 1, 4, 'approved', 'Tutorial session'),
    (11, 1, 7, -28, 2, 2, 5, 'approved', 'Group study session'),
    (12, 2, 12, -25, 3, 3, 6, 'approved', 'Staff meeting'),
    (13, 3, 17, -20, 4, 4, 7, 'approved', 'Research discussion'),
    (14, 4, 22, -15, 5, 0, 8, 'approved', 'Workshop'),
    (15, 0, 1, -12, 6, 1, 0, 'approved', 'Faculty briefing'),
    (16, 1, 6, -10, 7, 2, 1, 'approved', 'Orientation session'),
    (17, 2, 11, -7, 8, 3, 2, 'approved', 'Team building activity'),
    (18, 3, 16, -5, 0, 4, 3, 'approved', 'Lecture'),
    (19, 4, 21, -3, 1, 0, 4, 'approved', 'Training program'),
    (20, 0, 4, -2, 2, 1, 5, 'approved', 'Project presentation'),
    (21, 1, 9, -1, 3, 2, 6, 'approved', 'Student consultation'),
    # ~6 rejected
    (22, 2, 14, -20, 4, 3, 7, 'rejected', 'Exam preparation'),
    (23, 3, 19, -15, 5, 4, 8, 'rejected', 'Seminar'),
    (24, 4, 24, -10, 6, 0, 0, 'rejected', 'Committee meeting'),
    (25, 0, 3, -8, 7, 1, 1, 'rejected', 'Workshop'),
    (26, 1, 8, -5, 8, 2, 2, 'rejected', 'Group study session'),
    (27, 2, 13, -3, 0, 3, 3, 'rejected', 'Faculty briefing'),
]


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed existing database: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    # Read and execute schema
    with open('schema.sql', 'r') as f:
        schema_sql = f.read()
    cursor.executescript(schema_sql)
    print("Database schema created.")

    # Insert learning centres
    for lc in LEARNING_CENTRES:
        cursor.execute(
            "INSERT INTO learning_centres (id, lc_name, state, address) VALUES (?, ?, ?, ?)",
            lc
        )
    print(f"Inserted {len(LEARNING_CENTRES)} learning centres.")

    # Insert rooms (4 per LC)
    room_id = 1
    for lc in LEARNING_CENTRES:
        lc_id = lc[0]
        for room in ROOM_TYPES:
            cursor.execute(
                "INSERT INTO rooms (id, lc_id, room_name, room_type, capacity, image_path) VALUES (?, ?, ?, ?, ?, ?)",
                (room_id, lc_id, room[0], room[1], room[2], room[3])
            )
            room_id += 1
    print(f"Inserted {(room_id - 1)} rooms.")

    # Insert default admin
    password_hash = generate_password_hash('admin123')
    cursor.execute(
        "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
        ('admin', password_hash)
    )
    print("Inserted default admin (username: admin, password: admin123).")

    # Insert sample bookings
    today = datetime.now().date()
    for booking in BOOKINGS_DATA:
        name_idx, dept_idx, lc_idx, day_offset, room_offset, phone_idx, time_idx, status, purpose = booking

        name = MALAYSIAN_NAMES[name_idx % len(MALAYSIAN_NAMES)]
        department = DEPARTMENTS[dept_idx % len(DEPARTMENTS)]
        lc_id = (lc_idx % 26) + 1
        booking_date = (today + timedelta(days=day_offset)).isoformat()

        # Calculate room_id: 4 rooms per LC, pick one
        room_base_id = (lc_id - 1) * 4 + 1
        room_id = room_base_id + (room_offset % 4)

        phone = PHONES[phone_idx % len(PHONES)]
        email = EMAILS[name_idx % len(EMAILS)]
        start_time, end_time = TIME_SLOTS[time_idx % len(TIME_SLOTS)]

        cursor.execute(
            """INSERT INTO bookings
               (name, department, email, phone, room_id, booking_date, start_time, end_time, purpose, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, department, email, phone, room_id, booking_date, start_time, end_time, purpose, status)
        )
    print(f"Inserted {len(BOOKINGS_DATA)} sample bookings.")

    conn.commit()
    conn.close()
    print(f"\nDatabase initialized successfully: {DB_PATH}")


if __name__ == '__main__':
    init_db()
