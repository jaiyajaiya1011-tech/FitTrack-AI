import sqlite3
import hashlib
import os

DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "fittrack.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                height REAL NOT NULL,
                weight REAL NOT NULL,
                goal TEXT NOT NULL,
                experience TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)


def register_user(
    name, age, gender, height, weight,
    goal, experience, password, email
):
    try:
        with get_connection() as connection:
            cursor = connection.execute("""
                INSERT INTO users (
                    name, age, gender, height, weight,
                    goal, experience, email, password_hash
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                name,
                age,
                gender,
                height,
                weight,
                goal,
                experience,
                email.strip().lower(),
                hash_password(password)
            ))

            return cursor.lastrowid

    except sqlite3.IntegrityError:
        return None


def login_user(email, password):
    with get_connection() as connection:
        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email.strip().lower(),)).fetchone()

    if user and user["password_hash"] == hash_password(password):
        return dict(user)

    return None


def get_user(user_id):
    with get_connection() as connection:
        user = connection.execute("""
            SELECT id, name, age, gender, height, weight,
                   goal, experience, email
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    return dict(user) if user else None


def update_weight(user_id, weight):
    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE users
            SET weight = ?
            WHERE id = ?
        """, (weight, user_id))

        return cursor.rowcount > 0


if __name__ == "__main__":
    init_db()
    print("FitTrack AI database initialized successfully!")