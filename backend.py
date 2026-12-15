"""Lapisan data dan logika bisnis vending machine."""

import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path

DB_FILE = Path(__file__).with_name("vending.db")
DEFAULT_CASH = 200_000
TIME_FORMAT = "%d-%m-%Y %H:%M"

SEED_PRODUCTS = (
    ("01", "Aqua 600ml", 3000, 12),
    ("02", "Teh Botol", 5000, 10),
    ("03", "Kopi Susu", 4000, 8),
    ("04", "Chitato", 10000, 6),
    ("05", "Oreo", 8000, 9),
    ("06", "Indomie", 12000, 5),
)


class VendingError(Exception):
    """Kesalahan logika bisnis dengan kode dan data pendukung."""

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
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        if connection.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            connection.executemany(
                "INSERT INTO products (code, name, price, stock) VALUES (?, ?, ?, ?)",
                SEED_PRODUCTS,
            )
        if not connection.execute("SELECT 1 FROM settings WHERE key = 'cash'").fetchone():
            connection.execute(
                "INSERT INTO settings (key, value) VALUES ('cash', ?)", (str(DEFAULT_CASH),)
            )
        if not connection.execute("SELECT 1 FROM admins WHERE username = 'admin'").fetchone():
            connection.execute(
                "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                ("admin", hash_password("admin123")),
            )
        connection.commit()
    finally:
        connection.close()


def hash_password(password):
    return hashlib.sha256(("vending::" + password).encode("utf-8")).hexdigest()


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


def check_admin(username, password):
    admin = query_all("SELECT * FROM admins WHERE username = ?", (username,))
    if not admin:
        return False
    return admin[0]["password_hash"] == hash_password(password)


def get_products():
    return query_all("SELECT * FROM products ORDER BY code")


def get_product_by_id(product_id):
    product = query_all("SELECT * FROM products WHERE id = ?", (product_id,))
    return product[0] if product else None


def get_product_by_code(code):
    product = query_all("SELECT * FROM products WHERE code = ?", (code,))
    return product[0] if product else None


def create_product(code, name, price, stock):
    execute(
        "INSERT INTO products (code, name, price, stock) VALUES (?, ?, ?, ?)",
        (code, name, price, stock),
    )


def update_product(product_id, code, name, price, stock):
    execute(
        "UPDATE products SET code = ?, name = ?, price = ?, stock = ? WHERE id = ?",
        (code, name, price, stock, product_id),
    )


def delete_product(product_id):
    execute("DELETE FROM products WHERE id = ?", (product_id,))


def get_machine_cash():
    row = query_all("SELECT value FROM settings WHERE key = 'cash'")
    return int(row[0]["value"]) if row else DEFAULT_CASH


def add_machine_cash(amount):
    execute(
        "UPDATE settings SET value = CAST(value AS INTEGER) + ? WHERE key = 'cash'",
        (amount,),
    )


def get_transactions():
    return query_all("SELECT * FROM transactions ORDER BY id DESC")


def cart_items(cart):
    items = []
    for product_id, quantity in cart.items():
        product = get_product_by_id(product_id)
        if product is not None:
            items.append((product, quantity))
    return items


def cart_total(items):
    return sum(product["price"] * quantity for product, quantity in items)


def add_to_cart(cart, product, quantity):
    if quantity < 1:
        raise VendingError("invalid_quantity")

    in_cart = cart.get(product["id"], 0)
    available = product["stock"] - in_cart
    if quantity > available:
        raise VendingError("insufficient_stock", available=available, name=product["name"])

    cart[product["id"]] = in_cart + quantity
    return cart[product["id"]]


def save_purchase(items, items_text, total, paid, change):
    connection = open_db()
    try:
        for product, quantity in items:
            connection.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (quantity, product["id"]),
            )
        connection.execute(
            "INSERT INTO transactions (items, total, paid, change_amount, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (items_text, total, paid, change, datetime.now().strftime(TIME_FORMAT)),
        )
        cash = int(
            connection.execute("SELECT value FROM settings WHERE key = 'cash'").fetchone()[0]
        )
        connection.execute(
            "UPDATE settings SET value = ? WHERE key = 'cash'", (str(cash + total),)
        )
        connection.commit()
    finally:
        connection.close()


def finalize_purchase(cart, paid):
    items = cart_items(cart)
    if not items:
        raise VendingError("empty_cart")

    total = cart_total(items)
    if paid < total:
        raise VendingError("underpaid", missing=total - paid)

    change = paid - total
    if change > get_machine_cash():
        raise VendingError("insufficient_cash", change=change)

    for product, quantity in items:
        if product["stock"] < quantity:
            raise VendingError("stock_changed", name=product["name"])

    items_text = ", ".join(
        f"{quantity}x {product['name']}" for product, quantity in items
    )
    save_purchase(items, items_text, total, paid, change)
    return {
        "items": items_text,
        "total": total,
        "paid": paid,
        "change": change,
        "time": datetime.now().strftime(TIME_FORMAT),
    }
