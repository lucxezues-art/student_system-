"""
auth.py
-------
Handles user authentication: creating the default account and checking
login credentials. Passwords are stored as SHA-256 hashes, never as
plain text, to satisfy the "ethical use of user data / basic privacy"
requirement in the project brief.
"""

import hashlib
import database


def hash_password(plain_password):
    """Return a SHA-256 hash of the given password."""
    return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def seed_default_user():
    """Create one default login (admin / admin123) the first time the app runs."""
    connection = database.connect_db()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) AS total FROM users")
    existing_count = cursor.fetchone()["total"]

    if existing_count == 0:
        default_username = "admin"
        default_password_hash = hash_password("admin123")
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (default_username, default_password_hash)
        )
        connection.commit()

    connection.close()


def validate_login(username, password):
    """
    Check the given username/password against the users table.
    Returns True if they match a stored account, otherwise False.
    """
    if not username or not password:
        return False

    connection = database.connect_db()
    cursor = connection.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return False

    return row["password_hash"] == hash_password(password)
