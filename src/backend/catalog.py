from .database import query_all


def get_products():
    return query_all("SELECT * FROM products ORDER BY code")


def get_product_by_id(product_id):
    product = query_all("SELECT * FROM products WHERE id = ?", (product_id,))
    return product[0] if product else None


def get_product_by_code(code):
    product = query_all("SELECT * FROM products WHERE code = ?", (code,))
    return product[0] if product else None
