"""
database.py — SQLite database for VoiceCommander
Handles: user registration, login, score saving, leaderboard
"""
import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "game.db")


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create tables if they don't exist."""
    with _connect() as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT    UNIQUE NOT NULL,
                password    TEXT    NOT NULL,
                created_at  TEXT    NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                score       INTEGER NOT NULL,
                wave        INTEGER NOT NULL,
                played_at   TEXT    NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        con.commit()


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, password: str):
    """
    Register a new user.
    Returns (True, "OK") on success, or (False, error_message) on failure.
    """
    if not username.strip():
        return False, "Username cannot be empty."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    try:
        with _connect() as con:
            con.execute(
                "INSERT INTO users (username, password, created_at) VALUES (?, ?, ?)",
                (username.strip(), _hash(password), datetime.now().isoformat())
            )
            con.commit()
        return True, "Account created!"
    except sqlite3.IntegrityError:
        return False, "Username already taken."


def login_user(username: str, password: str):
    """
    Validate credentials.
    Returns user dict {id, username} on success, or None on failure.
    """
    with _connect() as con:
        row = con.execute(
            "SELECT id, username FROM users WHERE username=? AND password=?",
            (username.strip(), _hash(password))
        ).fetchone()
    if row:
        return {"id": row[0], "username": row[1]}
    return None


def save_score(user_id: int, score: int, wave: int):
    """Save a game score for a user."""
    with _connect() as con:
        con.execute(
            "INSERT INTO scores (user_id, score, wave, played_at) VALUES (?, ?, ?, ?)",
            (user_id, score, wave, datetime.now().isoformat())
        )
        con.commit()


def get_top10_scores():
    """
    Return global top-10 scores (best single game per entry).
    Each row: (rank, username, score, wave, played_at)
    """
    with _connect() as con:
        rows = con.execute("""
            SELECT u.username, s.score, s.wave, s.played_at
            FROM   scores s
            JOIN   users  u ON u.id = s.user_id
            ORDER  BY s.score DESC
            LIMIT  10
        """).fetchall()
    return rows


def get_user_best(user_id: int):
    """Return the personal best score for a user."""
    with _connect() as con:
        row = con.execute(
            "SELECT MAX(score) FROM scores WHERE user_id=?",
            (user_id,)
        ).fetchone()
    return row[0] if row and row[0] is not None else 0


def is_personal_best(user_id: int, score: int) -> bool:
    """Check if this score beats the user's previous best."""
    return score > get_user_best(user_id)
