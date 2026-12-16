import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parents[1] / "vending.db"
TIME_FORMAT = "%d-%m-%Y %H:%M"


class VendingError(Exception):
    def __init__(self, code, **data):
        super().__init__(code)
        self.code = code
        self.data = data


def open_db():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    connection = open_db()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                stock INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                items TEXT NOT NULL,
                total INTEGER NOT NULL,
                paid INTEGER NOT NULL,
                change_amount INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS total_cash (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def query_all(sql, params=()):
    connection = open_db()
    try:
        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def execute(sql, params=()):
    connection = open_db()
    try:
        connection.execute(sql, params)
        connection.commit()
    finally:
        connection.close()
