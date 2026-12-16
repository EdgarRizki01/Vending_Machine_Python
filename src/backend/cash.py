from .database import VendingError, execute, query_all


def get_machine_cash():
    row = query_all("SELECT value FROM total_cash WHERE key = 'cash'")
    return int(row[0]["value"]) if row else 0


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
