# -*- coding: utf-8 -*-
"""Login, create account, and dashboard."""

from dsl import (
    ADDITEMS, ALERT, AND, BOOL, CALL, CMP, EMPTY, EMPTY_TEXT, EVENT, FOREACH, GLOBAL, IF, ITEM,
    JOIN, LABEL, N, NOT, OPEN, OR, PROC, PTXT, SPLIT, T, TINY, TINY_STORE, TXT, chain, gv,
    reset_ids, sv,
)
from logic import any_empty, assemble, signed
from ui import *


def build_login():
    uid = Uid()
    write_scm("Screen1", "Login", [
        pad(uid, 28),
        {"$Name": "imgLogo", "$Type": "Image", "$Version": "8", "Height": "120", "Width": "120",
         "Picture": "stocksense_logo.png", "ScalePictureToFit": "True", "Uuid": uid()},
        label("lblBrand", "StockSense AI", uid, True, 32, GREEN, "1"),
        label("lblTag", "Inventory, POS, expiry, and restock help", uid, False, 14, MUTED, "1"),
        pad(uid, 16),
        card("Card", uid, [
            pad(uid, 16),
            label("lblUser", "USERNAME", uid, True, 11, MUTED),
            textbox("txtUsername", "Username", uid),
            pad(uid, 8),
            label("lblPass", "PASSWORD", uid, True, 11, MUTED),
            textbox("txtPassword", "Password", uid, password=True),
            pad(uid, 14),
            btn("btnLogin", "Login", uid),
            pad(uid, 8),
            btn("btnCreate", "Create Account", uid, SOFT, GREEN_DARK),
            pad(uid, 8),
            label("lblHint", "Demo: owner / owner123, cashier / cashier123, admin / admin123", uid, False, 12, MUTED, "1"),
            label("lblStatus", "Checking store...", uid, False, 12, MUTED, "1"),
            pad(uid, 12),
        ]),
        *gadgets(uid),
    ], icon="stocksense_icon.png")
    reset_ids()
    login = PROC("tryLogin", [], IF(
        OR(EMPTY_TEXT(TXT("txtUsername")), EMPTY_TEXT(PTXT("txtPassword"))),
        ALERT(T("Enter username and password")),
        chain(
            sv("matched", BOOL(False)),
            FOREACH("userRow", gv("users"), chain(
                sv("parts", SPLIT(G_ROW(), T("^"))),
                IF(AND(
                    CMP("EQUAL", ITEM(gv("parts"), N(1)), TXT("txtUsername")),
                    CMP("EQUAL", ITEM(gv("parts"), N(2)), PTXT("txtPassword")),
                ), chain(
                    sv("matched", BOOL(True)),
                    sv("sessionUser", ITEM(gv("parts"), N(1))),
                    sv("sessionRole", ITEM(gv("parts"), N(3))),
                    sv("sessionName", ITEM(gv("parts"), N(4))),
                )),
            )),
            IF(gv("matched"), chain(
                TINY_STORE("sessionUser", gv("sessionUser")),
                TINY_STORE("sessionRole", gv("sessionRole")),
                TINY_STORE("sessionName", gv("sessionName")),
                OPEN("Screen_Dashboard"),
            ), ALERT(T("Wrong username or password"))),
        ),
    ))
    body = assemble(
        [GLOBAL("matched", BOOL(False)), GLOBAL("parts", EMPTY()), GLOBAL("wasNew", BOOL(False))],
        [login],
        [
            EVENT("Form", "Screen1", "Initialize", chain(
                sv("wasNew", NOT(CONTAINS_SEEDED())),
                CALL("loadStore", [], []),
                IF(NOT(EMPTY_TEXT(gv("sessionUser"))), OPEN("Screen_Dashboard"), IF(
                    gv("wasNew"),
                    LABEL("lblStatus", T("Sample store ready. Sign in.")),
                    LABEL("lblStatus", T("Sign in.")),
                )),
            )),
            EVENT("Button", "btnLogin", "Click", CALL("tryLogin", [], [])),
            EVENT("Button", "btnCreate", "Click", OPEN("Screen_Register")),
        ],
    )
    write_bky("Screen1", body)


def G_ROW():
    from dsl import G
    return G("userRow")


def CONTAINS_SEEDED():
    from dsl import CONTAINS
    return CONTAINS(TINY("seeded", ""), T("yes"))


def build_register():
    uid = Uid()
    write_scm("Screen_Register", "Create Account", [
        header(uid, "Create Account", "Save a new store account"),
        label("lblStatus", "", uid, False, 12, MUTED, "1"),
        pad(uid, 8),
        label("lblUser", "USERNAME", uid, True, 11, MUTED),
        textbox("txtUsername", "Username", uid),
        pad(uid, 8),
        label("lblPass", "PASSWORD", uid, True, 11, MUTED),
        textbox("txtPassword", "Password", uid, password=True),
        pad(uid, 8),
        label("lblName", "DISPLAY NAME", uid, True, 11, MUTED),
        textbox("txtDisplay", "Display name", uid),
        pad(uid, 12),
        btn("btnSave", "Save Account", uid),
        btn("btnBack", "Back", uid, WHITE, MUTED),
        pad(uid, 12),
        *gadgets(uid),
    ])
    reset_ids()
    create = PROC("createAccount", [], IF(
        OR(any_empty(["txtUsername", "txtDisplay"]), EMPTY_TEXT(PTXT("txtPassword"))),
        ALERT(T("Enter username, password, and display name")),
        chain(
            sv("cleanUser", REPLACE_HAT(TXT("txtUsername"))),
            sv("cleanName", REPLACE_HAT(TXT("txtDisplay"))),
            sv("cleanPass", REPLACE_HAT(PTXT("txtPassword"))),
            sv("taken", BOOL(False)),
            FOREACH("userRow", gv("users"), chain(
                sv("parts", SPLIT(G_ROW(), T("^"))),
                IF(CMP("EQUAL", ITEM(gv("parts"), N(1)), gv("cleanUser")), sv("taken", BOOL(True))),
            )),
            IF(gv("taken"), ALERT(T("That username is already used")), chain(
                ADDITEMS(gv("users"), JOIN([
                    gv("cleanUser"), T("^"), gv("cleanPass"), T("^"), T("owner"), T("^"), gv("cleanName"),
                ])),
                CALL("saveUsers", [], []),
                ALERT(T("Account saved. Sign in.")),
                OPEN("Screen1"),
            )),
        ),
    ))
    body = assemble(
        [
            GLOBAL("taken", BOOL(False)), GLOBAL("parts", EMPTY()),
            GLOBAL("cleanUser", T("")), GLOBAL("cleanPass", T("")), GLOBAL("cleanName", T("")),
        ],
        [create],
        [
            EVENT("Form", "Screen_Register", "Initialize", chain(
                CALL("loadStore", [], []),
                LABEL("lblStatus", T("Create an account for this phone.")),
            )),
            EVENT("Button", "btnSave", "Click", CALL("createAccount", [], [])),
            EVENT("Button", "btnBack", "Click", OPEN("Screen1")),
        ],
    )
    write_bky("Screen_Register", body)


def REPLACE_HAT(value):
    from dsl import REPLACE
    return REPLACE(value, T("^"), T(" "))


def build_dashboard():
    uid = Uid()
    stats = card("Stats", uid, [
        pad(uid, 8),
        label("lblSales", "Today's Sales: PHP 0", uid, True, 18),
        label("lblProducts", "Products: 0", uid, True, 16),
        label("lblLow", "Low Stock: 0", uid),
        label("lblSoon", "Expiring Soon: 0", uid),
        pad(uid, 8),
    ])
    write_scm("Screen_Dashboard", "Dashboard", [
        pad(uid, 12),
        {"$Name": "imgLogo", "$Type": "Image", "$Version": "8", "Height": "72", "Width": "72",
         "Picture": "stocksense_logo.png", "ScalePictureToFit": "True", "Uuid": uid()},
        label("lblBrand", "StockSense AI", uid, True, 28, GREEN, "1"),
        label("lblWelcome", "Welcome", uid, True, 18, TEXT, "1"),
        pad(uid, 8),
        stats,
        pad(uid, 8),
        btn("btnPos", "POS", uid),
        btn("btnInventory", "Inventory", uid, SOFT, GREEN_DARK),
        btn("btnExpiry", "Expiry", uid),
        btn("btnChat", "AI Chatbot", uid, SOFT, GREEN_DARK),
        btn("btnRestock", "Restocking", uid),
        btn("btnReports", "Reports", uid, SOFT, GREEN_DARK),
        btn("btnLogout", "Logout", uid, WARN, WHITE),
        pad(uid, 16),
        *gadgets(uid),
    ])
    reset_ids()
    from dsl import FOREACH as FE
    from logic import F
    from dsl import G, MCMP, ADD
    stats_body = chain(
        sv("money", N(0)),
        sv("txn", N(0)),
        sv("prodCount", N(0)),
        sv("lowCount", N(0)),
        sv("soonCount", N(0)),
        sv("expCount", N(0)),
        FE("saleRow", gv("sales"), IF(
            CALLR_WIN(),
            chain(
                sv("money", ADD(gv("money"), F(G("saleRow"), 5))),
                sv("txn", ADD(gv("txn"), N(1))),
            ),
        )),
        FE("prod", gv("products"), IF(
            CMP("EQUAL", F(G("prod"), 9), T("1")),
            chain(
                sv("prodCount", ADD(gv("prodCount"), N(1))),
                IF(CALLR_EXP(), sv("expCount", ADD(gv("expCount"), N(1)))),
                IF(CALLR_SOON(), sv("soonCount", ADD(gv("soonCount"), N(1)))),
                IF(AND(
                    NOT(CALLR_EXP()),
                    MCMP("LTE", F(G("prod"), 5), F(G("prod"), 6)),
                ), sv("lowCount", ADD(gv("lowCount"), N(1)))),
            ),
        )),
        LABEL("lblWelcome", JOIN([T("Welcome, "), gv("sessionName")])),
        LABEL("lblSales", JOIN([T("Today's Sales: PHP "), gv("money")])),
        LABEL("lblProducts", JOIN([T("Products: "), gv("prodCount")])),
        LABEL("lblLow", JOIN([T("Low Stock: "), gv("lowCount")])),
        LABEL("lblSoon", JOIN([T("Expiring Soon: "), gv("soonCount")])),
        IF(OR(
            MCMP("GT", gv("expCount"), N(0)),
            OR(MCMP("GT", gv("lowCount"), N(0)), MCMP("GT", gv("soonCount"), N(0))),
        ), ALERT(JOIN([
            T("Alerts: "), gv("lowCount"), T(" low stock, "), gv("soonCount"),
            T(" expiring soon, "), gv("expCount"), T(" expired"),
        ]))),
    )
    show = PROC("showDash", [], stats_body)
    body = assemble(
        [
            GLOBAL("money", N(0)), GLOBAL("txn", N(0)), GLOBAL("prodCount", N(0)),
            GLOBAL("lowCount", N(0)), GLOBAL("soonCount", N(0)), GLOBAL("expCount", N(0)),
        ],
        [show],
        [
            EVENT("Form", "Screen_Dashboard", "Initialize", chain(
                CALL("loadStore", [], []),
                signed(CALL("showDash", [], [])),
            )),
            EVENT("Button", "btnPos", "Click", OPEN("Screen_POS")),
            EVENT("Button", "btnInventory", "Click", OPEN("Screen_Inventory")),
            EVENT("Button", "btnExpiry", "Click", OPEN("Screen_Expiry")),
            EVENT("Button", "btnChat", "Click", OPEN("Screen_Chat")),
            EVENT("Button", "btnRestock", "Click", OPEN("Screen_Restock")),
            EVENT("Button", "btnReports", "Click", OPEN("Screen_Reports")),
            EVENT("Button", "btnLogout", "Click", chain(
                TINY_STORE("sessionUser", T("")),
                TINY_STORE("sessionRole", T("")),
                TINY_STORE("sessionName", T("")),
                sv("sessionUser", T("")),
                OPEN("Screen1"),
            )),
        ],
    )
    write_bky("Screen_Dashboard", body)


def CALLR_WIN():
    from dsl import CALLR, G, N
    from logic import F
    return CALLR("inWindow", ["date", "startOff", "endOff"], [F(G("saleRow"), 2), N(0), N(0)])


def CALLR_EXP():
    from dsl import CALLR, G
    from logic import F
    return CALLR("isExpired", ["expiry"], [F(G("prod"), 7)])


def CALLR_SOON():
    from dsl import CALLR, G
    from logic import F
    return CALLR("isSoon", ["expiry"], [F(G("prod"), 7)])


def build_all():
    build_login()
    build_register()
    build_dashboard()
