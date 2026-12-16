from .database import execute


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
