"""
database.py
------------
Handles thread-safe SQLite database operations for the Student Academic Portal.
Implements structured academic identification patterns and safe database context management.
"""

import os
import sqlite3

DB_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_FOLDER, "academic_portal.db")
ACADEMIC_YEAR = 2026

MONTH_LABELS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

SAMPLE_STUDENT_PROFILES = [
    ("Mohamed S Kamara", "Male", "Computer Science", 78.5, "Active", "+232 76 100 201"),
    ("Fatmata Sesay", "Female", "Business Administration", 84.0, "Active", "+232 77 100 202"),
    ("Ibrahim Conteh", "Male", "Information Technology", 65.2, "Active", "+232 78 100 203"),
    ("Aminata Bangura", "Female", "Software Engineering", 91.3, "Active", "+232 76 100 204"),
    ("Abdul Koroma", "Male", "Accounting", 58.7, "Pending", "+232 77 100 205"),
    ("Isatu Turay", "Female", "Computer Science", 73.4, "Active", "+232 78 100 206"),
    ("Foday Mansaray", "Male", "Business Administration", 69.9, "Inactive", "+232 76 100 207"),
    ("Mariama Jalloh", "Female", "Information Technology", 88.1, "Active", "+232 77 100 208"),
    ("Sahr Kpaka", "Male", "Software Engineering", 54.6, "Pending", "+232 78 100 209"),
    ("Adama Sankoh", "Female", "Accounting", 76.8, "Active", "+232 76 100 210"),
    ("Alusine Fofanah", "Male", "Computer Science", 81.2, "Active", "+232 77 100 211"),
    ("Hawa Kallon", "Female", "Business Administration", 63.5, "Inactive", "+232 78 100 212"),
    ("Mustapha Bah", "Male", "Information Technology", 95.0, "Active", "+232 76 100 213"),
    ("Yeabu Kanu", "Female", "Software Engineering", 70.1, "Active", "+232 77 100 214"),
    ("Sorie Gbla", "Male", "Accounting", 59.4, "Pending", "+232 78 100 215"),
    ("Kadiatu Sheriff", "Female", "Computer Science", 87.6, "Active", "+232 76 100 216"),
    ("Lamin Vandi", "Male", "Business Administration", 66.3, "Active", "+232 77 100 217"),
    ("Zainab Kargbo", "Female", "Information Technology", 92.7, "Active", "+232 78 100 218"),
    ("Joseph Lebbie", "Male", "Software Engineering", 61.8, "Inactive", "+232 76 100 219"),
    ("Memunatu Suma", "Female", "Accounting", 79.0, "Active", "+232 77 100 220"),
]

ENROLLMENT_DATES_2026 = [
    "2026-01-08", "2026-01-22", "2026-02-05", "2026-02-18",
    "2026-03-03", "2026-03-20", "2026-04-07", "2026-04-21",
    "2026-05-10", "2026-05-24", "2026-06-12", "2026-06-16",
    "2026-07-02", "2026-07-15", "2026-08-08", "2026-08-19",
    "2026-09-10", "2026-10-05", "2026-11-11", "2026-12-03",
]


def generate_student_id(primary_key, date_enrolled_str):
    """Generates a professional, structured institutional identification number string."""
    try:
        year = datetime.strptime(date_enrolled_str, "%Y-%m-%d").year
    except Exception:
        year = ACADEMIC_YEAR
    return f"LUCT/{year}/{primary_key:04d}"


def connect_db():
    os.makedirs(DB_FOLDER, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                gender TEXT NOT NULL,
                course TEXT NOT NULL,
                average_score REAL NOT NULL,
                status TEXT NOT NULL,
                contact TEXT NOT NULL,
                date_enrolled DATE NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)
        connection.commit()


def seed_students_if_empty():
    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM students")
        if cursor.fetchone()["total"] == 0:
            payload = [(*p, d) for p, d in zip(SAMPLE_STUDENT_PROFILES, ENROLLMENT_DATES_2026)]
            cursor.executemany("""
                INSERT INTO students (full_name, gender, course, average_score, status, contact, date_enrolled)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, payload)
            connection.commit()


def query_students(keyword=None, gender=None, status=None, date_from=None, date_to=None):
    conditions = []
    parameters = []

    if keyword := (keyword or "").strip():
        pattern = f"%{keyword}%"
        conditions.append("(full_name LIKE ? OR course LIKE ? OR status LIKE ? OR CAST(id AS TEXT) LIKE ?)")
        parameters.extend([pattern, pattern, pattern, pattern])

    if gender and gender != "All":
        conditions.append("gender = ?")
        parameters.append(gender)

    if status and status != "All":
        conditions.append("status = ?")
        parameters.append(status)

    if date_from:
        conditions.append("date_enrolled >= ?")
        parameters.append(date_from)

    if date_to:
        conditions.append("date_enrolled <= ?")
        parameters.append(date_to)

    query = "SELECT * FROM students"
    if conditions:
        query += f" WHERE {' AND '.join(conditions)}"
    query += " ORDER BY date_enrolled DESC"

    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute(query, parameters)

        results = []
        for row in cursor.fetchall():
            record = dict(row)
            # Attach computed institutional ID string
            record["student_id"] = generate_student_id(record["id"], record["date_enrolled"])
            results.append(record)
        return results


def filter_students(gender=None, status=None, date_from=None, date_to=None):
    return query_students(gender=gender, status=status, date_from=date_from, date_to=date_to)


def count_by_status():
    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT status, COUNT(*) AS total FROM students GROUP BY status")
        counts = {row["status"]: row["total"] for row in cursor.fetchall()}
    return {s: counts.get(s, 0) for s in ["Active", "Inactive", "Pending"]}


def count_by_gender():
    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT gender, COUNT(*) AS total FROM students GROUP BY gender")
        counts = {row["gender"]: row["total"] for row in cursor.fetchall()}
    return {g: counts.get(g, 0) for g in ["Male", "Female"]}


def monthly_enrollment_counts(year=ACADEMIC_YEAR):
    with connect_db() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT CAST(strftime('%m', date_enrolled) AS INTEGER) AS month_num, COUNT(*) AS total
            FROM students
            WHERE strftime('%Y', date_enrolled) = ?
            GROUP BY month_num
            ORDER BY month_num
        """, (str(year),))
        counts = {row["month_num"]: row["total"] for row in cursor.fetchall()}
    return [(MONTH_LABELS[i], counts.get(i + 1, 0)) for i in range(12)]