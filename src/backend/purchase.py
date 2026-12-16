from datetime import datetime

from .cash import get_machine_cash
from .catalog import get_product_by_id
from .database import TIME_FORMAT, VendingError
from .transactions import save_purchase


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
