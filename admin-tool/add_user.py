import argparse
import getpass
import hashlib
import sqlite3
import sys
from pathlib import Path

DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"
PASSWORD_PREFIX = "vending::"
DB_PATH = Path(__file__).resolve().parent.parent / "src" / "vending.db"

SCHEMA = """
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


def hash_password(password):
    return hashlib.sha256((PASSWORD_PREFIX + password).encode("utf-8")).hexdigest()


def add_user(db_path, username, password, replace=False):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.executescript(SCHEMA)
        row = connection.execute(
            "SELECT id FROM admins WHERE username = ?", (username,)
        ).fetchone()
        password_hash = hash_password(password)
        if row and not replace:
            return "exists"
        if row:
            connection.execute(
                "UPDATE admins SET password_hash = ? WHERE username = ?",
                (password_hash, username),
            )
            status = "updated"
        else:
            connection.execute(
                "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                (username, password_hash),
            )
            status = "created"
        connection.commit()
        return status
    finally:
        connection.close()


def prompt_values():
    username = input(f"Username [{DEFAULT_USERNAME}]: ").strip()
    password = getpass.getpass(f"Password [{DEFAULT_PASSWORD}]: ")
    return username or DEFAULT_USERNAME, password or DEFAULT_PASSWORD


def parse_args():
    parser = argparse.ArgumentParser(
        description="Tambahkan user admin ke database vending machine."
    )
    parser.add_argument("--username", "-u", help="Username admin (default: admin).")
    parser.add_argument("--password", "-p", help="Password admin (default: admin123).")
    parser.add_argument(
        "--db", type=Path, default=DB_PATH, help="Lokasi file database."
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Ganti password jika username sudah ada.",
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Masukkan username dan password secara interaktif.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if args.interactive:
        username, password = prompt_values()
    else:
        username = (args.username or DEFAULT_USERNAME).strip()
        password = args.password if args.password is not None else DEFAULT_PASSWORD

    if not username:
        print("Username tidak boleh kosong.", file=sys.stderr)
        return 1
    if not password:
        print("Password tidak boleh kosong.", file=sys.stderr)
        return 1

    db_path = args.db.expanduser()
    status = add_user(db_path, username, password, replace=args.replace)
    location = db_path.resolve()

    if status == "exists":
        print(
            f"User '{username}' sudah ada di {location}. "
            "Gunakan --replace untuk mengganti password.",
            file=sys.stderr,
        )
        return 1
    if status == "updated":
        print(f"Password user '{username}' berhasil diperbarui di {location}.")
        return 0
    print(f"User '{username}' berhasil ditambahkan ke {location}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
