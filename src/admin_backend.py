import hashlib

from backend import VendingError, execute, get_machine_cash, query_all


def hash_password(password):
    return hashlib.sha256(("vending::" + password).encode("utf-8")).hexdigest()


def check_admin(username, password):
    admin = query_all("SELECT * FROM admins WHERE username = ?", (username,))
    if not admin:
        return False
    return admin[0]["password_hash"] == hash_password(password)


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


def add_machine_cash(amount):
    execute(
        "INSERT INTO total_cash (key, value) VALUES ('cash', ?)"
        " ON CONFLICT(key) DO UPDATE SET value = CAST(value AS INTEGER) + CAST(excluded.value AS INTEGER)",
        (str(amount),),
    )


def withdraw_machine_cash(amount):
    if amount < 1:
        raise VendingError("invalid_amount")

    cash = get_machine_cash()
    if amount > cash:
        raise VendingError("insufficient_balance", cash=cash)

    execute(
        "UPDATE total_cash SET value = CAST(value AS INTEGER) - ? WHERE key = 'cash'",
        (amount,),
    )
    return cash - amount


def get_transactions():
    return query_all("SELECT * FROM transactions ORDER BY id DESC")


def get_gross_profit():
    row = query_all("SELECT COALESCE(SUM(total), 0) AS total FROM transactions")
    return int(row[0]["total"])
