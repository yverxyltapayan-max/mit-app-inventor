# -*- coding: utf-8 -*-
"""Sample store used by the first-run seed and the local checks."""

PRODUCTS = [
    ("Cola 1.5L", "Beverages", 65, 4, 10, 180, "480001"),
    ("Instant Noodles Beef", "Snacks", 15, 40, 12, 90, "480002"),
    ("Canned Tuna", "Canned Goods", 32, 3, 8, 3, "480003"),
    ("Bar Soap", "Personal Care", 42, 18, 6, 365, "480004"),
    ("Evaporated Milk", "Dairy", 28, 2, 6, -2, "480005"),
    ("Cheese Chips", "Snacks", 22, 25, 10, 5, "480006"),
    ("Powdered Milk", "Dairy", 12, 30, 15, 200, "480007"),
    ("Dishwashing Liquid", "Household", 18, 1, 5, 100, "480008"),
]

# offset days, time, cashier, cash, items (name, qty, price)
SALES = [
    (0, "09:15", "cashier", 300, [("Cola 1.5L", 3, 65), ("Cheese Chips", 2, 22)]),
    (-1, "14:10", "cashier", 500, [("Cola 1.5L", 4, 65), ("Canned Tuna", 2, 32), ("Instant Noodles Beef", 5, 15)]),
    (-2, "11:00", "owner", 200, [("Dishwashing Liquid", 2, 18), ("Bar Soap", 1, 42), ("Powdered Milk", 3, 12)]),
    (-3, "16:40", "cashier", 500, [("Cola 1.5L", 5, 65), ("Cheese Chips", 4, 22)]),
    (-6, "10:05", "cashier", 200, [("Instant Noodles Beef", 6, 15), ("Evaporated Milk", 1, 28)]),
]

CATEGORIES = "Beverages,Snacks,Canned Goods,Household,Personal Care,Dairy"


def items_text(items):
    return ";".join("%s x%d @%d" % (n, q, p) for n, q, p in items)


def sale_total(items):
    return sum(q * p for _n, q, p in items)


def suggest_qty(stock, minimum, sold7):
    fill = max(0, minimum - stock)
    cover = int(round(sold7 * 2 - stock))
    suggested = max(fill, cover)
    return max(0, suggested)


def self_check():
    assert sale_total(SALES[0][4]) == 239
    assert SALES[0][3] >= 239
    assert sale_total(SALES[1][4]) == 399
    assert sale_total(SALES[2][4]) == 114
    assert sale_total(SALES[3][4]) == 413
    assert sale_total(SALES[4][4]) == 118
    for sale in SALES:
        assert sale[3] >= sale_total(sale[4])
    sold = {}
    for off, _t, _c, _cash, items in SALES:
        if -7 <= off <= 0:
            for name, qty, _p in items:
                sold[name] = sold.get(name, 0) + qty
    assert sold["Cola 1.5L"] == 12
    assert suggest_qty(4, 10, 12) == 20
    assert suggest_qty(3, 8, 2) == 5
    assert suggest_qty(1, 5, 2) == 4
    week = sum(sale_total(s[4]) for s in SALES)
    assert week == 1283
    assert sale_total(SALES[0][4]) == 239
