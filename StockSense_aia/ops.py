# -*- coding: utf-8 -*-
"""POS, receipt, inventory, add product, expiry, restock, reports, and chat."""

from dsl import (
    ADD, ADDITEMS, ALERT, AND, BOOL, CALL, CALLR, CMP, EMPTY, EMPTY_TEXT, EVENT, FOREACH,
    FORMAT_TIME, FORRANGE, GETP, GLOBAL, IF, ITEM, JOIN, LABEL, LENGTH, LIST, LOOKUP, MCMP,
    METHOD, MUL, N, NOT, NOW, OPEN, OR, PROC, REMOVEITEM, REPLACE, REPLACEITEM, SETP, SPLIT,
    SUB, T, TINY, TINY_STORE, TXT, chain, gv, reset_ids, sv,
)
from logic import AS_TEXT, COUNT, F, ID_EQ, PACK, SUGGEST, WRITE, any_empty, assemble, signed
from ui import *


def build_pos():
    uid = Uid()
    write_scm("Screen_POS", "POS", [
        header(uid, "Mobile POS", "Search, cart, and payment"),
        textbox("txtSearch", "Search Product", uid),
        btn("btnFind", "Search", uid, SOFT, GREEN_DARK),
        listview("lstProducts", uid, 180),
        label("lblPick", "Select a product", uid, True, 14, GREEN),
        label("lblQty", "QUANTITY", uid, True, 11, MUTED),
        textbox("txtQty", "Quantity", uid, numbers=True, text="1"),
        btn("btnAdd", "Add", uid),
        card("CartCard", uid, [
            pad(uid, 8),
            label("lblCart", "Cart is empty", uid),
            label("lblTotal", "Total: PHP 0", uid, True, 18),
            pad(uid, 8),
        ]),
        label("lblPay", "PAYMENT", uid, True, 11, MUTED),
        textbox("txtCash", "Payment", uid, numbers=True),
        btn("btnChange", "Calculate Change", uid, SOFT, GREEN_DARK),
        label("lblChange", "Change: PHP 0", uid, True, 16),
        btn("btnPay", "Complete Sale", uid),
        btn("btnClear", "Clear Cart", uid, WHITE, GREEN_DARK),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    show = PROC("showProducts", [], chain(
        sv("shown", EMPTY()),
        sv("shownRaw", EMPTY()),
        FOREACH("prod", gv("products"), IF(
            AND(
                CMP("EQUAL", F(G("prod"), 9), T("1")),
                AND(
                    NOT(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)])),
                    MCMP("GT", F(G("prod"), 5), N(0)),
                ),
            ),
            IF(OR(
                EMPTY_TEXT(TXT("txtSearch")),
                CONTAINS_NAME(),
            ), chain(
                ADDITEMS(gv("shown"), JOIN([
                    F(G("prod"), 2), T(" | PHP "), F(G("prod"), 4), T(" | stock "), F(G("prod"), 5),
                ])),
                ADDITEMS(gv("shownRaw"), G("prod")),
            )),
        )),
        SETP("ListView", "lstProducts", "Elements", gv("shown")),
    ))
    render = PROC("renderCart", [], chain(
        sv("total", N(0)),
        sv("cartText", T("Cart is empty")),
        IF(MCMP("GT", LENGTH(gv("cart")), N(0)), chain(
            sv("cartText", T("")),
            FOREACH("cline", gv("cart"), chain(
                sv("total", ADD(gv("total"), MUL(F(G("cline"), 3), F(G("cline"), 4)))),
                sv("cartText", JOIN([
                    gv("cartText"), F(G("cline"), 2), T(" x"), F(G("cline"), 3), T("\n"),
                ])),
            )),
        )),
        LABEL("lblCart", gv("cartText")),
        LABEL("lblTotal", JOIN([T("Total: PHP "), gv("total")])),
    ))
    add = PROC("addToCart", [], IF(
        EMPTY_TEXT(gv("selectedRaw")),
        ALERT(T("Select a product first")),
        IF(OR(EMPTY_TEXT(TXT("txtQty")), MCMP("LTE", TXT("txtQty"), N(0))),
           ALERT(T("Enter a quantity of at least 1")),
           chain(
               sv("already", N(0)),
               FOREACH("cline", gv("cart"), IF(
                   ID_EQ(F(G("cline"), 1), F(gv("selectedRaw"), 1)),
                   sv("already", F(G("cline"), 3)),
               )),
               IF(MCMP("GT", ADD(gv("already"), TXT("txtQty")), F(gv("selectedRaw"), 5)),
                  ALERT(T("Not enough stock")),
                  chain(
                      sv("merged", BOOL(False)),
                      FORRANGE("ci", N(1), LENGTH(gv("cart")), N(1), IF(
                          ID_EQ(F(ITEM(gv("cart"), G("ci")), 1), F(gv("selectedRaw"), 1)),
                          chain(
                              sv("merged", BOOL(True)),
                              REPLACEITEM(gv("cart"), G("ci"), JOIN([
                                  F(gv("selectedRaw"), 1), T("^"), F(gv("selectedRaw"), 2), T("^"),
                                  ADD(F(ITEM(gv("cart"), G("ci")), 3), TXT("txtQty")), T("^"),
                                  F(gv("selectedRaw"), 4),
                              ])),
                          ),
                      )),
                      IF(NOT(gv("merged")), ADDITEMS(gv("cart"), JOIN([
                          F(gv("selectedRaw"), 1), T("^"), F(gv("selectedRaw"), 2), T("^"),
                          TXT("txtQty"), T("^"), F(gv("selectedRaw"), 4),
                      ]))),
                      CALL("renderCart", [], []),
                  )),
           )),
    ))
    change = PROC("calcChange", [], IF(
        MCMP("LTE", LENGTH(gv("cart")), N(0)),
        ALERT(T("Cart is empty")),
        IF(OR(EMPTY_TEXT(TXT("txtCash")), MCMP("LT", TXT("txtCash"), gv("total"))),
           ALERT(T("Payment must cover the total")),
           chain(
               sv("change", SUB(TXT("txtCash"), gv("total"))),
               LABEL("lblChange", JOIN([T("Change: PHP "), gv("change")])),
           )),
    ))
    save_sale = chain(
        sv("change", SUB(TXT("txtCash"), gv("total"))),
        sv("itemsPretty", T("")),
        sv("itemsRaw", T("")),
        FOREACH("cLine", gv("cart"), chain(
            sv("itemsPretty", JOIN([
                gv("itemsPretty"), F(G("cLine"), 2), T(" x"), F(G("cLine"), 3),
                T("\n  PHP "), MUL(F(G("cLine"), 3), F(G("cLine"), 4)), T("\n"),
            ])),
            sv("itemsRaw", JOIN([
                gv("itemsRaw"), F(G("cLine"), 2), T(" x"), F(G("cLine"), 3),
                T(" @"), F(G("cLine"), 4), T(";"),
            ])),
        )),
        FOREACH("cSold", gv("cart"), FORRANGE("pSold", N(1), LENGTH(gv("products")), N(1), IF(
            ID_EQ(F(ITEM(gv("products"), G("pSold")), 1), F(G("cSold"), 1)),
            chain(
                sv("hit", ITEM(gv("products"), G("pSold"))),
                sv("newStock", SUB(F(gv("hit"), 5), F(G("cSold"), 3))),
                WRITE(F(G("cSold"), 1), PACK(
                    F(gv("hit"), 1), F(gv("hit"), 2), F(gv("hit"), 3), F(gv("hit"), 4),
                    gv("newStock"), F(gv("hit"), 6), F(gv("hit"), 7), F(gv("hit"), 8), F(gv("hit"), 9),
                )),
            ),
        ))),
        sv("saleRec", JOIN([
            AS_TEXT(gv("nextSale")), T("^"), CALLR("todayIso", [], []), T("^"),
            FORMAT_TIME(NOW()), T("^"), gv("sessionUser"), T("^"), gv("total"), T("^"),
            TXT("txtCash"), T("^"), gv("change"), T("^"), gv("itemsRaw"),
        ])),
        ADDITEMS(gv("sales"), gv("saleRec")),
        CALL("saveSales", [], []),
        sv("nextSale", ADD(gv("nextSale"), N(1))),
        TINY_STORE("nextSale", gv("nextSale")),
        sv("receiptText", JOIN([
            gv("storeName"), T("\n"), CALLR("todayIso", [], []), T(" "), FORMAT_TIME(NOW()), T("\n"),
            T("Cashier: "), gv("sessionName"), T("\n\n"), gv("itemsPretty"), T("\n"),
            T("Subtotal: PHP "), gv("total"), T("\n"),
            T("Total: PHP "), gv("total"), T("\n"),
            T("Payment: PHP "), TXT("txtCash"), T("\n"),
            T("Change: PHP "), gv("change"),
        ])),
        TINY_STORE("receiptText", gv("receiptText")),
        sv("cart", EMPTY()),
        OPEN("Screen_Receipt"),
    )
    pay = PROC("paySale", [], IF(
        MCMP("LTE", LENGTH(gv("cart")), N(0)),
        ALERT(T("Cart is empty")),
        IF(OR(EMPTY_TEXT(TXT("txtCash")), MCMP("LT", TXT("txtCash"), gv("total"))),
           ALERT(T("Payment must cover the total")),
           chain(
               sv("short", BOOL(False)),
               FOREACH("cCheck", gv("cart"), FORRANGE("pCheck", N(1), LENGTH(gv("products")), N(1), IF(
                   AND(
                       ID_EQ(F(ITEM(gv("products"), G("pCheck")), 1), F(G("cCheck"), 1)),
                       MCMP("GT", F(G("cCheck"), 3), F(ITEM(gv("products"), G("pCheck")), 5)),
                   ),
                   sv("short", BOOL(True)),
               ))),
               IF(gv("short"), ALERT(T("Not enough stock")), save_sale),
           )),
    ))
    clear = PROC("clearCart", [], chain(
        sv("cart", EMPTY()),
        sv("selectedRaw", T("")),
        SETP("TextBox", "txtCash", "Text", T("")),
        SETP("TextBox", "txtQty", "Text", T("1")),
        LABEL("lblChange", T("Change: PHP 0")),
        LABEL("lblPick", T("Select a product")),
        CALL("renderCart", [], []),
        CALL("showProducts", [], []),
    ))
    globals_ = [
        GLOBAL("shown", EMPTY()), GLOBAL("shownRaw", EMPTY()), GLOBAL("selectedRaw", T("")),
        GLOBAL("cart", EMPTY()), GLOBAL("total", N(0)), GLOBAL("cartText", T("")),
        GLOBAL("already", N(0)), GLOBAL("merged", BOOL(False)),
        GLOBAL("itemsPretty", T("")), GLOBAL("itemsRaw", T("")), GLOBAL("change", N(0)),
        GLOBAL("saleRec", T("")), GLOBAL("receiptText", T("")), GLOBAL("newStock", N(0)),
        GLOBAL("short", BOOL(False)),
    ]
    body = assemble(globals_, [show, render, add, change, pay, clear], [
        EVENT("Form", "Screen_POS", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(chain(
                sv("cart", EMPTY()),
                CALL("showProducts", [], []),
                CALL("renderCart", [], []),
            )),
        )),
        EVENT("Button", "btnFind", "Click", CALL("showProducts", [], [])),
        EVENT("ListView", "lstProducts", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstProducts", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("shownRaw"), GETP("ListView", "lstProducts", "SelectionIndex"))),
                LABEL("lblPick", JOIN([T("Selected: "), F(gv("selectedRaw"), 2)])),
            ),
        )),
        EVENT("Button", "btnAdd", "Click", CALL("addToCart", [], [])),
        EVENT("Button", "btnChange", "Click", CALL("calcChange", [], [])),
        EVENT("Button", "btnPay", "Click", CALL("paySale", [], [])),
        EVENT("Button", "btnClear", "Click", CALL("clearCart", [], [])),
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
    ])
    write_bky("Screen_POS", body)


def G(name):
    from dsl import G as _G
    return _G(name)


def CONTAINS_NAME():
    from dsl import CONTAINS
    return CONTAINS(F(G("prod"), 2), TXT("txtSearch"))


def build_receipt():
    uid = Uid()
    write_scm("Screen_Receipt", "Receipt", [
        header(uid, "Receipt", "Products, quantities, prices, and change"),
        card("ReceiptCard", uid, [
            pad(uid, 8),
            label("lblReceipt", "Receipt appears after a sale.", uid, False, 15),
            pad(uid, 8),
        ]),
        btn("btnPrint", "Print", uid),
        btn("btnShare", "Share", uid, SOFT, GREEN_DARK),
        btn("btnNew", "New Transaction", uid),
        btn("btnDash", "Back to Dashboard", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid, [_share_with(uid)]),
    ])
    reset_ids()
    show = PROC("showReceipt", [], chain(
        sv("receiptText", TINY("receiptText", "")),
        IF(EMPTY_TEXT(gv("receiptText")),
           LABEL("lblReceipt", T("Receipt appears after a sale.")),
           LABEL("lblReceipt", gv("receiptText"))),
    ))
    share = PROC("shareReceipt", [], IF(
        EMPTY_TEXT(gv("receiptText")),
        ALERT(T("Complete a sale first")),
        METHOD("Sharing", "Sharing1", "ShareMessage", [gv("receiptText")]),
    ))
    body = assemble(
        [GLOBAL("receiptText", T(""))],
        [show, share],
        [
            EVENT("Form", "Screen_Receipt", "Initialize", chain(
                CALL("loadStore", [], []),
                signed(CALL("showReceipt", [], [])),
            )),
            EVENT("Button", "btnPrint", "Click", CALL("shareReceipt", [], [])),
            EVENT("Button", "btnShare", "Click", CALL("shareReceipt", [], [])),
            EVENT("Button", "btnNew", "Click", chain(
                TINY_STORE("receiptText", T("")),
                OPEN("Screen_POS"),
            )),
            EVENT("Button", "btnDash", "Click", OPEN("Screen_Dashboard")),
        ],
    )
    write_bky("Screen_Receipt", body)


def _share_with(uid):
    return {"$Name": "Sharing1", "$Type": "Sharing", "$Version": "2", "Uuid": uid()}


def build_inventory():
    uid = Uid()
    write_scm("Screen_Inventory", "Inventory", [
        header(uid, "Inventory", "Product, stock, and status"),
        textbox("txtSearch", "Search Product", uid),
        btn("btnFind", "Search", uid, SOFT, GREEN_DARK),
        listview("lstProducts", uid, 200),
        label("lblPick", "Select a product", uid, True, 14, GREEN),
        label("lblQty", "STOCK QUANTITY", uid, True, 11, MUTED),
        textbox("txtStock", "Stock quantity", uid, numbers=True),
        btn("btnAdd", "Add Product", uid),
        btn("btnStock", "Update Stock", uid, SOFT, GREEN_DARK),
        btn("btnEdit", "Edit Product", uid),
        btn("btnDelete", "Delete Product", uid, WARN, WHITE),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    show = PROC("showList", [], chain(
        sv("shown", EMPTY()),
        sv("shownRaw", EMPTY()),
        FOREACH("prod", gv("products"), IF(
            AND(
                CMP("EQUAL", F(G("prod"), 9), T("1")),
                OR(EMPTY_TEXT(TXT("txtSearch")), CONTAINS_NAME()),
            ),
            chain(
                sv("flag", T("OK")),
                IF(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)]), sv("flag", T("EXPIRED"))),
                IF(AND(
                    NOT(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)])),
                    CALLR("isSoon", ["expiry"], [F(G("prod"), 7)]),
                ), sv("flag", T("EXPIRING"))),
                IF(AND(
                    NOT(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)])),
                    MCMP("LTE", F(G("prod"), 5), F(G("prod"), 6)),
                ), IF(
                    CMP("EQUAL", gv("flag"), T("EXPIRING")),
                    sv("flag", T("EXPIRING LOW")),
                    sv("flag", T("LOW")),
                )),
                ADDITEMS(gv("shown"), JOIN([
                    F(G("prod"), 2), T(" | stock "), F(G("prod"), 5), T(" | "), gv("flag"),
                ])),
                ADDITEMS(gv("shownRaw"), G("prod")),
            ),
        )),
        SETP("ListView", "lstProducts", "Elements", gv("shown")),
    ))
    update = PROC("updateStock", [], IF(
        EMPTY_TEXT(gv("selectedRaw")),
        ALERT(T("Select a product first")),
        IF(EMPTY_TEXT(TXT("txtStock")),
           ALERT(T("Enter the stock quantity")),
           chain(
               CALL("findProduct", ["id"], [gv("selectedId")]),
               WRITE(gv("selectedId"), PACK(
                   F(gv("hit"), 1), F(gv("hit"), 2), F(gv("hit"), 3), F(gv("hit"), 4),
                   TXT("txtStock"), F(gv("hit"), 6), F(gv("hit"), 7), F(gv("hit"), 8), F(gv("hit"), 9),
               )),
               CALL("showList", [], []),
               ALERT(T("Stock updated")),
           )),
    ))
    remove = PROC("removeSelected", [], chain(
        sv("found", N(0)),
        FORRANGE("pi", N(1), LENGTH(gv("products")), N(1), IF(
            ID_EQ(F(ITEM(gv("products"), G("pi")), 1), gv("selectedId")),
            sv("found", G("pi")),
        )),
        IF(MCMP("GT", gv("found"), N(0)), chain(
            REMOVEITEM(gv("products"), gv("found")),
            CALL("saveProducts", [], []),
            sv("selectedRaw", T("")),
            sv("selectedId", T("")),
            LABEL("lblPick", T("Select a product")),
            CALL("showList", [], []),
            ALERT(T("Product deleted")),
        )),
    ))
    globals_ = [
        GLOBAL("shown", EMPTY()), GLOBAL("shownRaw", EMPTY()),
        GLOBAL("selectedRaw", T("")), GLOBAL("selectedId", T("")),
        GLOBAL("confirmAction", T("")),
    ]
    body = assemble(globals_, [show, update, remove], [
        EVENT("Form", "Screen_Inventory", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(CALL("showList", [], [])),
        )),
        EVENT("Button", "btnFind", "Click", CALL("showList", [], [])),
        EVENT("ListView", "lstProducts", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstProducts", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("shownRaw"), GETP("ListView", "lstProducts", "SelectionIndex"))),
                sv("selectedId", F(gv("selectedRaw"), 1)),
                SETP("TextBox", "txtStock", "Text", F(gv("selectedRaw"), 5)),
                LABEL("lblPick", JOIN([T("Selected: "), F(gv("selectedRaw"), 2)])),
            ),
        )),
        EVENT("Button", "btnAdd", "Click", chain(
            TINY_STORE("editId", T("0")),
            OPEN("Screen_AddProduct"),
        )),
        EVENT("Button", "btnStock", "Click", CALL("updateStock", [], [])),
        EVENT("Button", "btnEdit", "Click", IF(
            EMPTY_TEXT(gv("selectedRaw")),
            ALERT(T("Select a product first")),
            chain(
                TINY_STORE("editId", gv("selectedId")),
                OPEN("Screen_AddProduct"),
            ),
        )),
        EVENT("Button", "btnDelete", "Click", IF(
            EMPTY_TEXT(gv("selectedRaw")),
            ALERT(T("Select a product first")),
            chain(
                sv("confirmAction", T("delete")),
                METHOD("Notifier", "Notifier1", "ShowChooseDialog", [
                    JOIN([T("Delete "), F(gv("selectedRaw"), 2), T("?")]),
                    T("Delete Product"),
                    T("Delete"),
                    T("Cancel"),
                    BOOL(False),
                ]),
            ),
        )),
        EVENT("Notifier", "Notifier1", "AfterChoosing", IF(
            AND(CMP("EQUAL", G("choice"), T("Delete")), CMP("EQUAL", gv("confirmAction"), T("delete"))),
            chain(
                sv("confirmAction", T("")),
                CALL("removeSelected", [], []),
            ),
            sv("confirmAction", T("")),
        )),
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
    ])
    write_bky("Screen_Inventory", body)


def build_add():
    uid = Uid()
    write_scm("Screen_AddProduct", "Add Product", [
        header(uid, "Add Product", "Name, price, stock, and expiration"),
        label("lblName", "PRODUCT NAME", uid, True, 11, MUTED),
        textbox("txtName", "Product name", uid),
        label("lblCat", "CATEGORY", uid, True, 11, MUTED),
        textbox("txtCategory", "Beverages, Snacks, Canned Goods, Household, Personal Care, Dairy", uid),
        label("lblPriceH", "PRICE", uid, True, 11, MUTED),
        textbox("txtPrice", "Price", uid, numbers=True),
        label("lblStockH", "STOCK QUANTITY", uid, True, 11, MUTED),
        textbox("txtStock", "Stock quantity", uid, numbers=True),
        label("lblMinH", "MINIMUM STOCK", uid, True, 11, MUTED),
        textbox("txtMin", "Minimum stock", uid, numbers=True),
        label("lblExpH", "EXPIRATION DATE", uid, True, 11, MUTED),
        datepicker("DatePicker1", "Expiration Date", uid),
        label("lblExpiry", "Expiration: not set", uid, False, 14, GREEN),
        pad(uid, 8),
        btn("btnSave", "Save Product", uid),
        btn("btnCancel", "Cancel", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    clear = PROC("clearForm", [], chain(
        SETP("TextBox", "txtName", "Text", T("")),
        SETP("TextBox", "txtCategory", "Text", T("")),
        SETP("TextBox", "txtPrice", "Text", T("")),
        SETP("TextBox", "txtStock", "Text", T("")),
        SETP("TextBox", "txtMin", "Text", T("")),
        sv("expiryText", T("")),
        sv("cleanCode", T("none")),
        sv("activeFlag", T("1")),
        LABEL("lblExpiry", T("Expiration: pick a date")),
    ))
    fill = PROC("fillForm", [], chain(
        sv("editId", TINY("editId", "0")),
        IF(OR(EMPTY_TEXT(gv("editId")), ID_EQ(gv("editId"), T("0"))),
           CALL("clearForm", [], []),
           chain(
               CALL("findProduct", ["id"], [gv("editId")]),
               IF(EMPTY_TEXT(gv("hit")),
                  chain(ALERT(T("That product is no longer in the store")), CALL("clearForm", [], [])),
                  chain(
                      SETP("TextBox", "txtName", "Text", F(gv("hit"), 2)),
                      SETP("TextBox", "txtCategory", "Text", F(gv("hit"), 3)),
                      SETP("TextBox", "txtPrice", "Text", F(gv("hit"), 4)),
                      SETP("TextBox", "txtStock", "Text", F(gv("hit"), 5)),
                      SETP("TextBox", "txtMin", "Text", F(gv("hit"), 6)),
                      sv("expiryText", F(gv("hit"), 7)),
                      sv("cleanCode", F(gv("hit"), 8)),
                      sv("activeFlag", F(gv("hit"), 9)),
                      LABEL("lblExpiry", JOIN([T("Expiration: "), gv("expiryText")])),
                  )),
           )),
    ))
    save = PROC("saveProduct", [], IF(
        OR(any_empty(["txtName", "txtCategory", "txtPrice", "txtStock", "txtMin"]), EMPTY_TEXT(gv("expiryText"))),
        ALERT(T("Fill every field and pick an expiration date")),
        IF(NOT(CONTAINS_DASH()),
           ALERT(T("Pick an expiration date")),
           chain(
               sv("cleanName", REPLACE(REPLACE(TXT("txtName"), T("^"), T(" ")), T(";"), T(" "))),
               sv("cleanCat", REPLACE(REPLACE(TXT("txtCategory"), T("^"), T(" ")), T(";"), T(" "))),
               IF(OR(EMPTY_TEXT(gv("editId")), ID_EQ(gv("editId"), T("0"))),
                  chain(
                      sv("editId", gv("nextProduct")),
                      sv("nextProduct", ADD(gv("editId"), N(1))),
                      TINY_STORE("nextProduct", gv("nextProduct")),
                      ADDITEMS(gv("products"), PACK(
                          gv("editId"), gv("cleanName"), gv("cleanCat"), TXT("txtPrice"),
                          TXT("txtStock"), TXT("txtMin"), gv("expiryText"), T("none"), T("1"),
                      )),
                      CALL("saveProducts", [], []),
                      ALERT(T("Product added")),
                  ),
                  chain(
                      WRITE(gv("editId"), PACK(
                          gv("editId"), gv("cleanName"), gv("cleanCat"), TXT("txtPrice"),
                          TXT("txtStock"), TXT("txtMin"), gv("expiryText"), gv("cleanCode"), gv("activeFlag"),
                      )),
                      ALERT(T("Product saved")),
                  )),
               TINY_STORE("editId", T("0")),
               OPEN("Screen_Inventory"),
           )),
    ))
    globals_ = [
        GLOBAL("editId", T("0")), GLOBAL("expiryText", T("")),
        GLOBAL("cleanName", T("")), GLOBAL("cleanCat", T("")),
        GLOBAL("cleanCode", T("none")), GLOBAL("activeFlag", T("1")),
    ]
    body = assemble(globals_, [clear, fill, save], [
        EVENT("Form", "Screen_AddProduct", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(CALL("fillForm", [], [])),
        )),
        EVENT("DatePicker", "DatePicker1", "AfterDateSet", chain(
            sv("expiryText", METHOD("Clock", "Clock1", "FormatDate", [
                GETP("DatePicker", "DatePicker1", "Instant"), T("yyyy-MM-dd"),
            ])),
            LABEL("lblExpiry", JOIN([T("Expiration: "), gv("expiryText")])),
        )),
        EVENT("Button", "btnSave", "Click", CALL("saveProduct", [], [])),
        EVENT("Button", "btnCancel", "Click", OPEN("Screen_Inventory")),
    ])
    write_bky("Screen_AddProduct", body)


def CONTAINS_DASH():
    from dsl import CONTAINS
    return CONTAINS(gv("expiryText"), T("-"))


def build_expiry():
    uid = Uid()
    write_scm("Screen_Expiry", "Expiry", [
        header(uid, "Expiry Monitoring", "Expired products and products expiring soon"),
        label("lblExpTitle", "EXPIRED PRODUCTS", uid, True, 13, WARN),
        listview("lstExpired", uid, 160),
        label("lblSoonTitle", "EXPIRING SOON", uid, True, 13, GREEN),
        listview("lstSoon", uid, 160),
        label("lblDetails", "Select a product", uid, False, 14),
        btn("btnRemove", "Remove Expired", uid, WARN, WHITE),
        btn("btnView", "View Product", uid, SOFT, GREEN_DARK),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    show = PROC("showExpiry", [], chain(
        sv("expShown", EMPTY()),
        sv("expRaw", EMPTY()),
        sv("soonShown", EMPTY()),
        sv("soonRaw", EMPTY()),
        FOREACH("prod", gv("products"), IF(
            CMP("EQUAL", F(G("prod"), 9), T("1")),
            chain(
                IF(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)]), chain(
                    ADDITEMS(gv("expShown"), JOIN([
                        F(G("prod"), 2), T(" | "), F(G("prod"), 7), T(" | stock "), F(G("prod"), 5),
                    ])),
                    ADDITEMS(gv("expRaw"), G("prod")),
                )),
                IF(CALLR("isSoon", ["expiry"], [F(G("prod"), 7)]), chain(
                    ADDITEMS(gv("soonShown"), JOIN([
                        F(G("prod"), 2), T(" | "), F(G("prod"), 7), T(" | stock "), F(G("prod"), 5),
                    ])),
                    ADDITEMS(gv("soonRaw"), G("prod")),
                )),
            ),
        )),
        SETP("ListView", "lstExpired", "Elements", gv("expShown")),
        SETP("ListView", "lstSoon", "Elements", gv("soonShown")),
    ))
    view = PROC("viewProduct", [], IF(
        EMPTY_TEXT(gv("selectedRaw")),
        ALERT(T("Select a product first")),
        LABEL("lblDetails", JOIN([
            F(gv("selectedRaw"), 2), T("\nCategory: "), F(gv("selectedRaw"), 3),
            T("\nPrice: PHP "), F(gv("selectedRaw"), 4),
            T("\nStock: "), F(gv("selectedRaw"), 5),
            T("\nMinimum: "), F(gv("selectedRaw"), 6),
            T("\nExpiration: "), F(gv("selectedRaw"), 7),
            T("\nStatus: "), gv("pickedFrom"),
        ])),
    ))
    remove = PROC("removeExpired", [], IF(
        OR(EMPTY_TEXT(gv("selectedRaw")), CMP("NEQ", gv("pickedFrom"), T("EXPIRED"))),
        ALERT(T("Select an expired product first")),
        chain(
            CALL("findProduct", ["id"], [gv("selectedId")]),
            WRITE(gv("selectedId"), PACK(
                F(gv("hit"), 1), F(gv("hit"), 2), F(gv("hit"), 3), F(gv("hit"), 4),
                F(gv("hit"), 5), F(gv("hit"), 6), F(gv("hit"), 7), F(gv("hit"), 8), T("0"),
            )),
            sv("selectedRaw", T("")),
            sv("selectedId", T("")),
            LABEL("lblDetails", T("Removed from active inventory")),
            CALL("showExpiry", [], []),
            ALERT(T("Removed from active inventory")),
        ),
    ))
    globals_ = [
        GLOBAL("expShown", EMPTY()), GLOBAL("expRaw", EMPTY()),
        GLOBAL("soonShown", EMPTY()), GLOBAL("soonRaw", EMPTY()),
        GLOBAL("selectedRaw", T("")), GLOBAL("selectedId", T("")),
        GLOBAL("pickedFrom", T("")),
    ]
    body = assemble(globals_, [show, view, remove], [
        EVENT("Form", "Screen_Expiry", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(CALL("showExpiry", [], [])),
        )),
        EVENT("ListView", "lstExpired", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstExpired", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("expRaw"), GETP("ListView", "lstExpired", "SelectionIndex"))),
                sv("selectedId", F(gv("selectedRaw"), 1)),
                sv("pickedFrom", T("EXPIRED")),
                LABEL("lblDetails", JOIN([T("Selected: "), F(gv("selectedRaw"), 2)])),
            ),
        )),
        EVENT("ListView", "lstSoon", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstSoon", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("soonRaw"), GETP("ListView", "lstSoon", "SelectionIndex"))),
                sv("selectedId", F(gv("selectedRaw"), 1)),
                sv("pickedFrom", T("EXPIRING")),
                LABEL("lblDetails", JOIN([T("Selected: "), F(gv("selectedRaw"), 2)])),
            ),
        )),
        EVENT("Button", "btnRemove", "Click", CALL("removeExpired", [], [])),
        EVENT("Button", "btnView", "Click", CALL("viewProduct", [], [])),
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
    ])
    write_bky("Screen_Expiry", body)


def build_restock():
    uid = Uid()
    write_scm("Screen_Restock", "Restocking", [
        header(uid, "Restocking", "Product, current stock, and suggested quantity"),
        listview("lstItems", uid, 220),
        card("ReasonCard", uid, [
            pad(uid, 8),
            label("lblReasonH", "REASON FOR RECOMMENDATION", uid, True, 11, MUTED),
            label("lblReason", "Select a product, then tap View Details.", uid, False, 15),
            pad(uid, 8),
        ]),
        btn("btnDetails", "View Details", uid, SOFT, GREEN_DARK),
        btn("btnMark", "Mark as Restocked", uid),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    build = PROC("buildRestock", [], chain(
        sv("maxSold", N(0)),
        sv("fastName", T("")),
        FOREACH("prod", gv("products"), IF(
            AND(CMP("EQUAL", F(G("prod"), 9), T("1")), NOT(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)]))),
            chain(
                COUNT(F(G("prod"), 2), -7, 0),
                IF(MCMP("GT", gv("unitTally"), gv("maxSold")), chain(
                    sv("maxSold", gv("unitTally")),
                    sv("fastName", F(G("prod"), 2)),
                )),
            ),
        )),
        sv("shown", EMPTY()),
        sv("shownRaw", EMPTY()),
        sv("suggests", EMPTY()),
        FOREACH("prod", gv("products"), IF(
            AND(CMP("EQUAL", F(G("prod"), 9), T("1")), NOT(CALLR("isExpired", ["expiry"], [F(G("prod"), 7)]))),
            chain(
                COUNT(F(G("prod"), 2), -7, 0),
                SUGGEST(F(G("prod"), 5), F(G("prod"), 6), gv("unitTally")),
                IF(MCMP("GT", gv("suggest"), N(0)), chain(
                    ADDITEMS(gv("shown"), JOIN([
                        F(G("prod"), 2), T(" | current "), F(G("prod"), 5), T(" | suggested "), gv("suggest"),
                    ])),
                    ADDITEMS(gv("shownRaw"), G("prod")),
                    ADDITEMS(gv("suggests"), gv("suggest")),
                )),
            ),
        )),
        SETP("ListView", "lstItems", "Elements", gv("shown")),
        IF(MCMP("LTE", LENGTH(gv("shown")), N(0)),
           LABEL("lblReason", T("No products need restocking.")),
           LABEL("lblReason", T("Select a product, then tap View Details."))),
        sv("selectedRaw", T("")),
        sv("pickQty", N(0)),
    ))
    details = PROC("viewDetails", [], IF(
        EMPTY_TEXT(gv("selectedRaw")),
        ALERT(T("Select a product first")),
        chain(
            COUNT(F(gv("selectedRaw"), 2), -7, 0),
            sv("reason", JOIN([
                F(gv("selectedRaw"), 2),
                T(". Current "), F(gv("selectedRaw"), 5),
                T(", minimum "), F(gv("selectedRaw"), 6),
                T(". Sold "), gv("unitTally"), T(" in 7 days. Buy "), gv("pickQty"),
                T(". This covers the minimum and about two weeks of recent sales."),
            ])),
            IF(AND(
                CMP("EQUAL", F(gv("selectedRaw"), 2), gv("fastName")),
                MCMP("GT", gv("maxSold"), N(0)),
            ), sv("reason", JOIN([gv("reason"), T(" Fast-moving product.")]))),
            LABEL("lblReason", gv("reason")),
        ),
    ))
    mark = PROC("markRestocked", [], IF(
        EMPTY_TEXT(gv("selectedRaw")),
        ALERT(T("Select a product first")),
        chain(
            CALL("findProduct", ["id"], [F(gv("selectedRaw"), 1)]),
            sv("newStock", ADD(F(gv("hit"), 5), gv("pickQty"))),
            WRITE(F(gv("hit"), 1), PACK(
                F(gv("hit"), 1), F(gv("hit"), 2), F(gv("hit"), 3), F(gv("hit"), 4),
                gv("newStock"), F(gv("hit"), 6), F(gv("hit"), 7), F(gv("hit"), 8), F(gv("hit"), 9),
            )),
            ALERT(T("Stock updated")),
            CALL("buildRestock", [], []),
        ),
    ))
    globals_ = [
        GLOBAL("shown", EMPTY()), GLOBAL("shownRaw", EMPTY()), GLOBAL("suggests", EMPTY()),
        GLOBAL("selectedRaw", T("")), GLOBAL("pickQty", N(0)),
        GLOBAL("maxSold", N(0)), GLOBAL("fastName", T("")),
        GLOBAL("reason", T("")), GLOBAL("newStock", N(0)),
    ]
    body = assemble(globals_, [build, details, mark], [
        EVENT("Form", "Screen_Restock", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(CALL("buildRestock", [], [])),
        )),
        EVENT("ListView", "lstItems", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstItems", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("shownRaw"), GETP("ListView", "lstItems", "SelectionIndex"))),
                sv("pickQty", ITEM(gv("suggests"), GETP("ListView", "lstItems", "SelectionIndex"))),
                LABEL("lblReason", JOIN([T("Selected: "), F(gv("selectedRaw"), 2)])),
            ),
        )),
        EVENT("Button", "btnDetails", "Click", CALL("viewDetails", [], [])),
        EVENT("Button", "btnMark", "Click", CALL("markRestocked", [], [])),
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
    ])
    write_bky("Screen_Restock", body)


def build_reports():
    uid = Uid()
    write_scm("Screen_Reports", "Reports", [
        header(uid, "Sales Reports", "Today, week, and month"),
        harr("RowPeriod", uid, [
            btn("btnToday", "Today", uid, width="30%"),
            btn("btnWeek", "Week", uid, SOFT, GREEN_DARK, width="30%"),
            btn("btnMonth", "Month", uid, width="30%"),
        ]),
        card("SumCard", uid, [
            pad(uid, 8),
            label("lblSales", "Total Sales: PHP 0", uid, True, 16),
            label("lblTxn", "Transactions: 0", uid),
            label("lblBest", "Best-Selling Products: —", uid),
            pad(uid, 8),
        ]),
        btn("btnTxn", "View Transactions", uid, SOFT, GREEN_DARK),
        listview("lstTxn", uid, 200),
        btn("btnReport", "Generate Report", uid),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid, [_share_with(uid)]),
    ])
    reset_ids()
    report = PROC("buildReport", ["startOff", "endOff"], chain(
        sv("reportStart", GP("startOff")),
        sv("reportEnd", GP("endOff")),
        sv("money", N(0)),
        sv("txn", N(0)),
        sv("hist", T("")),
        sv("shown", EMPTY()),
        FOREACH("saleRow", gv("sales"), IF(
            CALLR("inWindow", ["date", "startOff", "endOff"], [F(G("saleRow"), 2), GP("startOff"), GP("endOff")]),
            chain(
                sv("money", ADD(gv("money"), F(G("saleRow"), 5))),
                sv("txn", ADD(gv("txn"), N(1))),
                sv("hist", JOIN([
                    gv("hist"), F(G("saleRow"), 2), T(" "), F(G("saleRow"), 3),
                    T(" PHP "), F(G("saleRow"), 5), T("\n"),
                ])),
                ADDITEMS(gv("shown"), JOIN([
                    F(G("saleRow"), 2), T(" "), F(G("saleRow"), 3), T(" PHP "), F(G("saleRow"), 5),
                ])),
            ),
        )),
        sv("bestName", T("None")),
        sv("bestQty", N(0)),
        FOREACH("prod", gv("products"), chain(
            COUNT(F(G("prod"), 2), GP("startOff"), GP("endOff")),
            IF(MCMP("GT", gv("unitTally"), gv("bestQty")), chain(
                sv("bestQty", gv("unitTally")),
                sv("bestName", F(G("prod"), 2)),
            )),
        )),
        LABEL("lblSales", JOIN([T("Total Sales: PHP "), gv("money")])),
        LABEL("lblTxn", JOIN([T("Transactions: "), gv("txn")])),
        LABEL("lblBest", JOIN([T("Best-Selling Products: "), gv("bestName"), T(" ("), gv("bestQty"), T(" units)")])),
        IF(MCMP("LTE", LENGTH(gv("shown")), N(0)), chain(
            sv("shown", LIST([T("No transactions in this period.")])),
            sv("hist", T("No transactions in this period.")),
        )),
        SETP("ListView", "lstTxn", "Elements", gv("shown")),
        sv("reportText", JOIN([
            gv("storeName"), T("\n"), gv("periodName"), T("\n"),
            T("Total Sales: PHP "), gv("money"), T("\n"),
            T("Transactions: "), gv("txn"), T("\n"),
            T("Best-Selling Products: "), gv("bestName"), T(" ("), gv("bestQty"), T(" units)\n"),
            gv("hist"),
        ])),
    ))
    body = assemble(
        [
            GLOBAL("money", N(0)), GLOBAL("txn", N(0)), GLOBAL("hist", T("")),
            GLOBAL("shown", EMPTY()), GLOBAL("bestName", T("")), GLOBAL("bestQty", N(0)),
            GLOBAL("reportText", T("")), GLOBAL("reportStart", N(0)), GLOBAL("reportEnd", N(0)),
            GLOBAL("periodName", T("Today")),
        ],
        [report],
        [
            EVENT("Form", "Screen_Reports", "Initialize", chain(
                CALL("loadStore", [], []),
                signed(chain(
                    sv("periodName", T("Today")),
                    CALL("buildReport", ["startOff", "endOff"], [N(0), N(0)]),
                )),
            )),
            EVENT("Button", "btnToday", "Click", chain(
                sv("periodName", T("Today")),
                CALL("buildReport", ["startOff", "endOff"], [N(0), N(0)]),
            )),
            EVENT("Button", "btnWeek", "Click", chain(
                sv("periodName", T("Week")),
                CALL("buildReport", ["startOff", "endOff"], [N(-7), N(0)]),
            )),
            EVENT("Button", "btnMonth", "Click", chain(
                sv("periodName", T("Month")),
                CALL("buildReport", ["startOff", "endOff"], [N(-30), N(0)]),
            )),
            EVENT("Button", "btnTxn", "Click", CALL(
                "buildReport", ["startOff", "endOff"], [gv("reportStart"), gv("reportEnd")],
            )),
            EVENT("Button", "btnReport", "Click", IF(
                EMPTY_TEXT(gv("reportText")),
                ALERT(T("Choose Today, Week, or Month first")),
                METHOD("Sharing", "Sharing1", "ShareMessage", [gv("reportText")]),
            )),
            EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
        ],
    )
    write_bky("Screen_Reports", body)


def GP(name):
    from dsl import GP as _GP
    return _GP(name)


def build_chat():
    uid = Uid()
    write_scm("Screen_Chat", "AI Chatbot", [
        header(uid, "AI Chatbot", "Ask about stock, sales, expiry, and restocking"),
        label("lblArea", "AI CHAT AREA", uid, True, 11, MUTED),
        listview("lstChat", uid, 160),
        card("AnswerCard", uid, [
            pad(uid, 8),
            label("lblAnswer", "Tap a button, or type your own question.", uid, False, 15),
            pad(uid, 8),
        ]),
        textbox("txtQuestion", "Ask your question", uid),
        btn("btnSend", "Send", uid),
        harr("RowAsk1", uid, [
            btn("btnLow", "Low stock", uid, SOFT, GREEN_DARK, 13, "48%"),
            btn("btnSales", "Sales", uid, SOFT, GREEN_DARK, 13, "48%"),
        ]),
        harr("RowAsk2", uid, [
            btn("btnExpiry", "Expiry", uid, SOFT, GREEN_DARK, 13, "48%"),
            btn("btnBuy", "Restock", uid, SOFT, GREEN_DARK, 13, "48%"),
        ]),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid, [{
            "$Name": "Web1", "$Type": "Web", "$Version": "9",
            "Url": "https://api.openai.com/v1/chat/completions", "Uuid": uid(),
        }]),
    ])
    reset_ids()
    ask = PROC("askAI", [], IF(
        EMPTY_TEXT(TXT("txtQuestion")),
        ALERT(T("Type a question")),
        IF(EMPTY_TEXT(gv("openaiKey")),
           ALERT(T("The OpenAI key is missing")),
           chain(
               sv("context", JOIN([
                   T("Store "), gv("storeName"), T(". Today "), CALLR("todayIso", [], []),
                   T(". Near expiry days "), gv("nearDays"), T(". Products: "),
               ])),
               FOREACH("prod", gv("products"), sv("context", JOIN([
                   gv("context"), F(G("prod"), 2),
                   T(" category "), F(G("prod"), 3),
                   T(" price "), F(G("prod"), 4),
                   T(" stock "), F(G("prod"), 5),
                   T(" min "), F(G("prod"), 6),
                   T(" expiry "), F(G("prod"), 7),
                   T(" active "), F(G("prod"), 9),
                   T(" | "),
               ]))),
               sv("context", JOIN([gv("context"), T(" Sales: ")])),
               FOREACH("saleRow", gv("sales"), sv("context", JOIN([
                   gv("context"), F(G("saleRow"), 2), T(" total "), F(G("saleRow"), 5),
                   T(" "), F(G("saleRow"), 8), T(" | "),
               ]))),
               LABEL("lblAnswer", T("Asking StockSense...")),
               ADDITEMS(gv("chatLog"), JOIN([T("You: "), TXT("txtQuestion")])),
               SETP("ListView", "lstChat", "Elements", gv("chatLog")),
               SETP("Web", "Web1", "Url", T("https://api.openai.com/v1/chat/completions")),
               SETP("Web", "Web1", "RequestHeaders", LIST([
                   LIST([T("Authorization"), JOIN([T("Bearer "), gv("openaiKey")])]),
                   LIST([T("Content-Type"), T("application/json")]),
               ])),
               METHOD("Web", "Web1", "PostText", [JOIN([
                   T('{"model":"'), CALLR("esc", ["raw"], [gv("modelName")]),
                   T('","messages":[{"role":"system","content":"You are StockSense AI. Answer only using this store data. If you are unsure, say you do not know. '),
                   CALLR("esc", ["raw"], [gv("context")]),
                   T('"},{"role":"user","content":"'),
                   CALLR("esc", ["raw"], [TXT("txtQuestion")]),
                   T('"}]}'),
               ])]),
           )),
    ))
    show_answer = PROC("showAnswer", [], chain(
        ADDITEMS(gv("chatLog"), JOIN([T("StockSense: "), gv("content")])),
        SETP("ListView", "lstChat", "Elements", gv("chatLog")),
        LABEL("lblAnswer", gv("content")),
    ))
    got = EVENT("Web", "Web1", "GotText", IF(
        MCMP("EQ", G("responseCode"), N(200)),
        chain(
            sv("parsed", METHOD("Web", "Web1", "JsonTextDecodeWithDictionaries", [G("responseContent")])),
            sv("choices", LOOKUP(T("choices"), gv("parsed"), EMPTY())),
            IF(MCMP("GT", LENGTH(gv("choices")), N(0)),
               chain(
                   sv("msg", LOOKUP(T("message"), ITEM(gv("choices"), N(1)), T(""))),
                   sv("content", LOOKUP(T("content"), gv("msg"), T(""))),
                   IF(EMPTY_TEXT(gv("content")),
                      sv("content", G("responseContent"))),
                   CALL("showAnswer", [], []),
               ),
               chain(
                   sv("content", JOIN([T("No answer. "), G("responseContent")])),
                   CALL("showAnswer", [], []),
               )),
        ),
        chain(
            sv("content", JOIN([T("Error "), G("responseCode"), T(" "), G("responseContent")])),
            CALL("showAnswer", [], []),
        ),
    ))
    def preset(text):
        return chain(
            SETP("TextBox", "txtQuestion", "Text", T(text)),
            CALL("askAI", [], []),
        )
    globals_ = [
        GLOBAL("context", T("")), GLOBAL("chatLog", EMPTY()),
        GLOBAL("parsed", T("")), GLOBAL("choices", EMPTY()),
        GLOBAL("msg", T("")), GLOBAL("content", T("")),
    ]
    body = assemble(globals_, [ask, show_answer], [
        EVENT("Form", "Screen_Chat", "Initialize", chain(
            CALL("loadStore", [], []),
            signed(chain(
                sv("chatLog", LIST([T("Ask about stock, sales, expiry, or restocking.")])),
                SETP("ListView", "lstChat", "Elements", gv("chatLog")),
                LABEL("lblAnswer", T("Tap a button, or type your own question.")),
            )),
        )),
        EVENT("Button", "btnSend", "Click", CALL("askAI", [], [])),
        EVENT("Button", "btnLow", "Click", preset("What products are low in stock?")),
        EVENT("Button", "btnSales", "Click", preset("How many products were sold today, and what is my total sales today?")),
        EVENT("Button", "btnExpiry", "Click", preset("Which products are expiring soon or already expired?")),
        EVENT("Button", "btnBuy", "Click", preset("What should I buy today?")),
        got,
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Dashboard")),
    ])
    write_bky("Screen_Chat", body)


def build_ops():
    build_pos()
    build_receipt()
    build_inventory()
    build_add()
    build_expiry()
    build_restock()
    build_reports()
    build_chat()
