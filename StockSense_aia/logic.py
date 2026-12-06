# -*- coding: utf-8 -*-
"""Shared StockSense procedures. Data lives in TinyDB on the phone.

Product: id^name^category^price^stock^minimum^expiry^code^active
Sale:    id^date^time^cashier^total^cash^change^items
User:    username^password^role^displayName
Items:   Name xqty @price;Name xqty @price
"""

import json
from pathlib import Path

from data import CATEGORIES, PRODUCTS, SALES, items_text, sale_total
from dsl import (
    ADD, ADD_DAYS, ADDITEMS, AND, BOOL, CALL, CALLR, CMP, EMPTY, EMPTY_TEXT, FOREACH,
    FORMAT_DATE, FORRANGE, FUN, GLOBAL, IF, ITEM, JOIN, LENGTH, MCMP, MUL, N, NOT, NOW,
    OPEN, OR, PROC, REPLACE, REPLACEITEM, ROUND, SPLIT, STARTS, SUB, T, TINY, TINY_LIST,
    TINY_NUM, TINY_STORE, TXT, chain, gv, sv,
)


def _load_openai_key():
    path = Path(__file__).resolve().parent.parent / "secrets.local.json"
    if not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    return data.get("stocksense", "") or ""


OPENAI_KEY = _load_openai_key()


def F(row, i):
    idx = N(i) if isinstance(i, int) else i
    return CALLR("field", ["row", "index"], [row, idx])


def AS_TEXT(v):
    return JOIN([T(""), v])


def ID_EQ(a, b):
    return CMP("EQUAL", AS_TEXT(a), AS_TEXT(b))


def GE_TEXT(left, right):
    return OR(CMP("GT", left(), right()), CMP("EQUAL", left(), right()))


def LE_TEXT(left, right):
    return OR(CMP("LT", left(), right()), CMP("EQUAL", left(), right()))


def PACK(idv, name, cat, price, stock, minn, expiry, code, active):
    return CALLR(
        "packProduct",
        ["id", "name", "cat", "price", "stock", "minn", "expiry", "code", "active"],
        [idv, name, cat, price, stock, minn, expiry, code, active],
    )


def WRITE(idv, record):
    return CALL("writeProduct", ["id", "record"], [idv, record])


def COUNT(name, start, end):
    return CALL(
        "countUnits",
        ["name", "startOff", "endOff"],
        [name, N(start) if isinstance(start, int) else start, N(end) if isinstance(end, int) else end],
    )


def SUGGEST(stock, minn, sold):
    return CALL("calcSuggest", ["stock", "minn", "sold"], [stock, minn, sold])


def signed(body):
    return IF(EMPTY_TEXT(gv("sessionUser")), OPEN("Screen1"), body)


def any_empty(names):
    expr = EMPTY_TEXT(TXT(names[0]))
    for name in names[1:]:
        expr = OR(expr, EMPTY_TEXT(TXT(name)))
    return expr


def common_globals():
    return [
        GLOBAL("users", EMPTY()),
        GLOBAL("products", EMPTY()),
        GLOBAL("sales", EMPTY()),
        GLOBAL("nextProduct", N(1)),
        GLOBAL("nextSale", N(1)),
        GLOBAL("nearDays", N(7)),
        GLOBAL("storeName", T("StockSense Store")),
        GLOBAL("openaiKey", T("")),
        GLOBAL("modelName", T("gpt-4o-mini")),
        GLOBAL("categories", T("")),
        GLOBAL("sessionUser", T("")),
        GLOBAL("sessionName", T("")),
        GLOBAL("sessionRole", T("")),
        GLOBAL("seedFlag", T("")),
        GLOBAL("dataReady", BOOL(False)),
        GLOBAL("unitTally", N(0)),
        GLOBAL("suggest", N(0)),
        GLOBAL("fill", N(0)),
        GLOBAL("cover", N(0)),
        GLOBAL("hit", T("")),
        GLOBAL("found", N(0)),
        GLOBAL("flag", T("")),
    ]


def _seed_body():
    steps = [
        sv("users", LIST_USERS()),
        TINY_STORE("users", gv("users")),
        sv("products", EMPTY()),
    ]
    for i, product in enumerate(PRODUCTS, 1):
        name, cat, price, stock, mn, off, code = product
        steps.append(ADDITEMS(gv("products"), JOIN([
            T(str(i)), T("^"), T(name), T("^"), T(cat), T("^"), T(str(price)), T("^"),
            T(str(stock)), T("^"), T(str(mn)), T("^"),
            CALLR("iso", ["offset"], [N(off)]), T("^"), T(code), T("^"), T("1"),
        ])))
    steps.append(TINY_STORE("products", gv("products")))
    steps.append(sv("sales", EMPTY()))
    for i, sale in enumerate(SALES, 1):
        off, when, cashier, cash, items = sale
        total = sale_total(items)
        steps.append(ADDITEMS(gv("sales"), JOIN([
            T(str(i)), T("^"), CALLR("iso", ["offset"], [N(off)]), T("^"), T(when), T("^"),
            T(cashier), T("^"), T(str(total)), T("^"), T(str(cash)), T("^"),
            T(str(cash - total)), T("^"), T(items_text(items)),
        ])))
    steps.extend([
        TINY_STORE("sales", gv("sales")),
        sv("nextProduct", N(len(PRODUCTS) + 1)),
        sv("nextSale", N(len(SALES) + 1)),
        TINY_STORE("nextProduct", gv("nextProduct")),
        TINY_STORE("nextSale", gv("nextSale")),
        sv("nearDays", N(7)),
        TINY_STORE("nearDays", gv("nearDays")),
        sv("storeName", T("StockSense Store")),
        TINY_STORE("storeName", gv("storeName")),
        sv("categories", T(CATEGORIES)),
        TINY_STORE("categories", gv("categories")),
        sv("openaiKey", T(OPENAI_KEY)),
        TINY_STORE("openaiKey", gv("openaiKey")),
        sv("modelName", T("gpt-4o-mini")),
        TINY_STORE("seeded", T("yes")),
    ])
    return chain(*steps)


def LIST_USERS():
    from dsl import LIST
    return LIST([
        T("owner^owner123^owner^Store Owner"),
        T("cashier^cashier123^cashier^Cashier"),
        T("admin^admin123^admin^Administrator"),
    ])


def _load_body():
    return chain(
        sv("seedFlag", TINY("seeded", "")),
        IF(NOT(CONTAINS_YES()), CALL("seedStore", [], [])),
        sv("users", TINY_LIST("users")),
        sv("products", TINY_LIST("products")),
        sv("sales", TINY_LIST("sales")),
        sv("nextProduct", TINY_NUM("nextProduct", 1)),
        sv("nextSale", TINY_NUM("nextSale", 1)),
        sv("nearDays", TINY_NUM("nearDays", 7)),
        sv("storeName", TINY("storeName", "StockSense Store")),
        sv("categories", TINY("categories", CATEGORIES)),
        sv("openaiKey", TINY("openaiKey", "")),
        IF(EMPTY_TEXT(gv("openaiKey")), sv("openaiKey", T(OPENAI_KEY))),
        sv("modelName", T("gpt-4o-mini")),
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("sessionRole", TINY("sessionRole", "")),
        sv("dataReady", BOOL(True)),
    )


def CONTAINS_YES():
    from dsl import CONTAINS
    return CONTAINS(gv("seedFlag"), T("yes"))


def common_procs():
    from dsl import G, GP
    return [
        FUN("field", ["row", "index"], ITEM(SPLIT(GP("row"), T("^")), GP("index"))),
        FUN("iso", ["offset"], FORMAT_DATE(ADD_DAYS(NOW(), GP("offset")), "yyyy-MM-dd")),
        FUN("todayIso", [], CALLR("iso", ["offset"], [N(0)])),
        FUN("isExpired", ["expiry"], AND(
            NOT(EMPTY_TEXT(GP("expiry"))),
            CMP("LT", GP("expiry"), CALLR("todayIso", [], [])),
        )),
        FUN("isSoon", ["expiry"], AND(
            NOT(EMPTY_TEXT(GP("expiry"))),
            AND(
                NOT(CALLR("isExpired", ["expiry"], [GP("expiry")])),
                AND(
                    GE_TEXT(lambda: GP("expiry"), lambda: CALLR("todayIso", [], [])),
                    LE_TEXT(lambda: GP("expiry"), lambda: CALLR("iso", ["offset"], [gv("nearDays")])),
                ),
            ),
        )),
        FUN("inWindow", ["date", "startOff", "endOff"], AND(
            GE_TEXT(lambda: GP("date"), lambda: CALLR("iso", ["offset"], [GP("startOff")])),
            LE_TEXT(lambda: GP("date"), lambda: CALLR("iso", ["offset"], [GP("endOff")])),
        )),
        FUN("esc", ["raw"], REPLACE(
            REPLACE(REPLACE(GP("raw"), T("\\"), T("\\\\")), T('"'), T('\\"')),
            T("\n"), T(" "),
        )),
        FUN("packProduct", ["id", "name", "cat", "price", "stock", "minn", "expiry", "code", "active"], JOIN([
            GP("id"), T("^"), GP("name"), T("^"), GP("cat"), T("^"), GP("price"), T("^"),
            GP("stock"), T("^"), GP("minn"), T("^"), GP("expiry"), T("^"), GP("code"), T("^"), GP("active"),
        ])),
        PROC("countUnits", ["name", "startOff", "endOff"], chain(
            sv("unitTally", N(0)),
            FOREACH("saleRow", gv("sales"), IF(
                CALLR("inWindow", ["date", "startOff", "endOff"], [F(G("saleRow"), 2), GP("startOff"), GP("endOff")]),
                FOREACH("line", SPLIT(F(G("saleRow"), 8), T(";")), IF(
                    MCMP("EQ", STARTS(G("line"), JOIN([GP("name"), T(" x")])), N(1)),
                    sv("unitTally", ADD(
                        gv("unitTally"),
                        ITEM(SPLIT(ITEM(SPLIT(G("line"), T(" x")), N(2)), T(" @")), N(1)),
                    )),
                )),
            )),
        )),
        PROC("calcSuggest", ["stock", "minn", "sold"], chain(
            sv("fill", SUB(GP("minn"), GP("stock"))),
            IF(MCMP("LT", gv("fill"), N(0)), sv("fill", N(0))),
            sv("cover", ROUND(SUB(MUL(GP("sold"), N(2)), GP("stock")))),
            IF(
                MCMP("GT", gv("cover"), gv("fill")),
                sv("suggest", gv("cover")),
                sv("suggest", gv("fill")),
            ),
            IF(MCMP("LT", gv("suggest"), N(0)), sv("suggest", N(0))),
        )),
        PROC("findProduct", ["id"], chain(
            sv("hit", T("")),
            FOREACH("prod", gv("products"), IF(
                ID_EQ(F(G("prod"), 1), GP("id")),
                sv("hit", G("prod")),
            )),
        )),
        PROC("writeProduct", ["id", "record"], chain(
            FORRANGE("wj", N(1), LENGTH(gv("products")), N(1), IF(
                ID_EQ(F(ITEM(gv("products"), G("wj")), 1), GP("id")),
                REPLACEITEM(gv("products"), G("wj"), GP("record")),
            )),
            TINY_STORE("products", gv("products")),
        )),
        PROC("saveProducts", [], TINY_STORE("products", gv("products"))),
        PROC("saveSales", [], TINY_STORE("sales", gv("sales"))),
        PROC("saveUsers", [], TINY_STORE("users", gv("users"))),
        PROC("seedStore", [], _seed_body()),
        PROC("loadStore", [], _load_body()),
    ]


def assemble(extra_globals, extra_procs, extra_events):
    blocks = []
    blocks.extend(common_globals())
    blocks.extend(extra_globals)
    blocks.extend(common_procs())
    blocks.extend(extra_procs)
    blocks.extend(extra_events)
    return "\n".join(blocks)
