from datetime import datetime

from .database import TIME_FORMAT, open_db, query_all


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
            connection.execute("SELECT value FROM total_cash WHERE key = 'cash'").fetchone()[0]
        )
        connection.execute(
            "UPDATE total_cash SET value = ? WHERE key = 'cash'", (str(cash + total),)
        )
        connection.commit()
    finally:
        connection.close()


def get_transactions():
    return query_all("SELECT * FROM transactions ORDER BY id DESC")


def get_gross_profit():
    row = query_all("SELECT COALESCE(SUM(total), 0) AS total FROM transactions")
    return int(row[0]["total"])
