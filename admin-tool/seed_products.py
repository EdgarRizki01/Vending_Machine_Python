import argparse
import sqlite3
from pathlib import Path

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

PRODUCTS = (
    ("01", "Aqua 600ml", 3000, 20),
    ("02", "Teh Botol", 5000, 15),
    ("03", "Kopi Susu", 4000, 12),
    ("04", "Chitato", 10000, 8),
    ("05", "Oreo", 8000, 10),
    ("06", "Indomie", 12000, 6),
    ("07", "Beng Beng", 2000, 25),
    ("08", "Good Time", 3000, 18),
    ("09", "Pocari Sweat", 7000, 14),
    ("10", "Sprite", 6000, 16),
    ("11", "Taro", 5000, 20),
    ("12", "Silverqueen", 15000, 7),
)


def seed_products(db_path, replace=False):
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    try:
        connection.executescript(SCHEMA)
        created = 0
        updated = 0
        skipped = 0
        for code, name, price, stock in PRODUCTS:
            row = connection.execute(
                "SELECT id FROM products WHERE code = ?", (code,)
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT INTO products (code, name, price, stock) VALUES (?, ?, ?, ?)",
                    (code, name, price, stock),
                )
                created += 1
            elif replace:
                connection.execute(
                    "UPDATE products SET name = ?, price = ?, stock = ? WHERE code = ?",
                    (name, price, stock, code),
                )
                updated += 1
            else:
                skipped += 1
        connection.commit()
        return created, updated, skipped
    finally:
        connection.close()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Isi database vending machine dengan data dummy produk."
    )
    parser.add_argument(
        "--db", type=Path, default=DB_PATH, help="Lokasi file database."
    )
    parser.add_argument(
        "--replace",
        action="store_true",
        help="Timpa nama, harga, dan stok produk dengan kode yang sama.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    db_path = args.db.expanduser()
    created, updated, skipped = seed_products(db_path, replace=args.replace)
    location = db_path.resolve()

    print(f"Database: {location}")
    print(f"Ditambahkan: {created}, diperbarui: {updated}, dilewati: {skipped}.")
    if skipped and not updated:
        print("Kode yang sudah ada tidak ditimpa. Gunakan --replace untuk memperbarui.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
