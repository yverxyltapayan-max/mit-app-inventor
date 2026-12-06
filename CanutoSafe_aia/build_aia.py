# -*- coding: utf-8 -*-
"""Build CanutoSafe.aia: register, seeded admin, SOS text, admin dashboard."""

import importlib.util
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "appinventor" / "ai_canutosafe" / "CanutoSafe"
ASSETS = ROOT / "assets"
YAP = ROOT / "youngandroidproject"
OUT_AIA = ROOT.parent / "CanutoSafe.aia"

DSL_PATH = ROOT.parent / "StockSense_aia" / "dsl.py"
_spec = importlib.util.spec_from_file_location("canuto_dsl", DSL_PATH)
dsl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dsl)

T = dsl.T
N = dsl.N
BOOL = dsl.BOOL
G = dsl.G
gv = dsl.gv
sv = dsl.sv
chain = dsl.chain
IF = dsl.IF
FOREACH = dsl.FOREACH
PROC = dsl.PROC
CALL = dsl.CALL
JOIN = dsl.JOIN
LIST = dsl.LIST
EMPTY = dsl.EMPTY
METHOD = dsl.METHOD
GETP = dsl.GETP
SETP = dsl.SETP
EVENT = dsl.EVENT
GLOBAL = dsl.GLOBAL
OPEN = dsl.OPEN
AND = dsl.AND
OR = dsl.OR
NOT = dsl.NOT
EMPTY_TEXT = dsl.EMPTY_TEXT
CMP = dsl.CMP
MCMP = dsl.MCMP
ITEM = dsl.ITEM
LENGTH = dsl.LENGTH
CONTAINS = dsl.CONTAINS
ADDITEMS = dsl.ADDITEMS
REPLACEITEM = dsl.REPLACEITEM
FORMAT_DATE = dsl.FORMAT_DATE
FORMAT_TIME = dsl.FORMAT_TIME
NOW = dsl.NOW
FB_GET = dsl.FB_GET
FB_STORE = dsl.FB_STORE
TINY = dsl.TINY
TINY_STORE = dsl.TINY_STORE
ALERT = dsl.ALERT
LABEL = dsl.LABEL
TXT = dsl.TXT
PTXT = dsl.PTXT
reset_ids = dsl.reset_ids

FB = "https://aichatbot-aba0d-default-rtdb.firebaseio.com/"
BUCKET = "CanutoSafe"
AUTH = (
    "// This source code form is made available by MIT, under the Creative Commons "
    "Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 "
    "license can be found here: https://creativecommons.org/licenses/by-sa/3.0/"
)

NAVY = "&HFF0E2A47"
NAVY_DARK = "&HFF081828"
RED = "&HFFE11D48"
BG = "&HFFF4F7FB"
WHITE = "&HFFFFFFFF"
MUTED = "&HFF64748B"
TEXT = "&HFF0F172A"
SOFT = "&HFFE2E8F0"
GREEN = "&HFF15803D"
AMBER = "&HFFB45309"


class Uid:
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n -= 1
        return str(self.n)


def IS_LIST(v):
    return '<block type="lists_is_list" id="%s"><value name="ITEM">%s</value></block>' % (dsl.xid(), v)


def DOWNCASE(v):
    return (
        '<block type="text_changeCase" id="%s"><field name="OP">DOWNCASE</field>'
        '<value name="TEXT">%s</value></block>' % (dsl.xid(), v)
    )


def user_tag(prefix):
    return JOIN([T(prefix), gv("pendingUser")])


def when_stamp():
    return JOIN([FORMAT_DATE(NOW(), "MMM d, yyyy"), T(" "), FORMAT_TIME(NOW())])


def maps_link(lat_xml, lng_xml):
    return JOIN([T("https://maps.google.com/?q="), lat_xml, T(","), lng_xml])


def help_message():
    return JOIN([T("Need help. This is my location: "), maps_link(gv("lat"), gv("lng"))])


def contacts_line():
    return JOIN([
        TINY("emergency1", ""),
        T(", "),
        TINY("emergency2", ""),
        T(", "),
        TINY("emergency3", ""),
    ])


def contacts_label():
    return JOIN([
        T("Emergency contacts:\n1. "),
        TINY("emergency1", ""),
        T("\n2. "),
        TINY("emergency2", ""),
        T("\n3. "),
        TINY("emergency3", ""),
    ])


def any_empty(checks):
    acc = checks[-1]
    for check in reversed(checks[:-1]):
        acc = OR(check, acc)
    return acc


def all_empty(checks):
    acc = checks[-1]
    for check in reversed(checks[:-1]):
        acc = AND(check, acc)
    return acc


def scm(name, title, components):
    props = {
        "$Name": name,
        "$Type": "Form",
        "$Version": "32",
        "AppName": "CanutoSafe",
        "Title": title,
        "AlignHorizontal": "3",
        "BackgroundColor": BG,
        "Scrollable": "True",
        "Uuid": "0",
        "$Components": components,
    }
    doc = {"authStatement": AUTH, "YaVersion": "237", "Source": "Form", "Properties": props}
    (SRC / ("%s.scm" % name)).write_text(
        "#|\n$JSON\n" + json.dumps(doc, separators=(",", ":")) + "\n|#",
        encoding="utf-8",
    )


def write_bky(name, blocks):
    (SRC / ("%s.bky" % name)).write_text(
        '<xml xmlns="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(blocks)
        + '\n<yacodeblocks xmlns="https://appinventor.mit.edu/ns/project/" ya-version="237" language-version="39"></yacodeblocks>\n</xml>\n',
        encoding="utf-8",
    )


def pad(uid, h=12):
    return {"$Name": "pad%s" % uid(), "$Type": "Label", "$Version": "6", "Height": str(h), "Text": "", "Uuid": uid()}


def label(name, text, uid, bold=False, size=14, color=TEXT, align="0", width="-2"):
    d = {
        "$Name": name, "$Type": "Label", "$Version": "6", "FontSize": str(size),
        "Text": text, "TextColor": color, "Width": width, "Uuid": uid(),
    }
    if bold:
        d["FontBold"] = "True"
    if align != "0":
        d["TextAlignment"] = align
    return d


def btn(name, text, uid, bg=NAVY, fg=WHITE, size=16, height=None, width="-2"):
    d = {
        "$Name": name, "$Type": "Button", "$Version": "8", "BackgroundColor": bg,
        "FontBold": "True", "FontSize": str(size), "Shape": "1", "Text": text,
        "TextColor": fg, "Width": width, "Uuid": uid(),
    }
    if height:
        d["Height"] = str(height)
    return d


def textbox(name, hint, uid, password=False, numbers_only=False):
    d = {
        "$Name": name,
        "$Type": "PasswordTextBox" if password else "TextBox",
        "$Version": "8" if password else "15",
        "BackgroundColor": WHITE, "Hint": hint, "TextColor": TEXT, "Width": "-2", "Uuid": uid(),
    }
    if numbers_only:
        d["NumbersOnly"] = "True"
    return d


def card(name, uid, kids, bg=WHITE):
    return {
        "$Name": name, "$Type": "VerticalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "BackgroundColor": bg, "Width": "-2",
        "Uuid": uid(), "$Components": kids,
    }


def row(name, uid, kids):
    return {
        "$Name": name, "$Type": "HorizontalArrangement", "$Version": "4",
        "AlignVertical": "2", "Width": "-2", "Uuid": uid(), "$Components": kids,
    }


def gadgets(uid):
    return [
        {"$Name": "FirebaseDB1", "$Type": "FirebaseDB", "$Version": "3", "FirebaseURL": FB, "ProjectBucket": BUCKET, "Uuid": uid()},
        {"$Name": "TinyDB1", "$Type": "TinyDB", "$Version": "3", "Namespace": "CanutoSafe", "Uuid": uid()},
        {"$Name": "Notifier1", "$Type": "Notifier", "$Version": "7", "Uuid": uid()},
    ]


def build_screens():
    u = Uid()
    scm("Screen1", "CanutoSafe", [
        pad(u, 28),
        label("lblBrand", "CanutoSafe", u, True, 32, NAVY, "1"),
        label("lblTag", "Emergency button", u, False, 14, MUTED, "1"),
        pad(u, 16),
        card("Card", u, [
            pad(u, 16),
            label("lblWelcome", "Sign in", u, True, 22, TEXT, "1"),
            label("lblHint", "Register first. Admin is seeded: admin / admin123", u, False, 12, MUTED, "1"),
            pad(u, 12),
            label("lblUser", "USERNAME", u, True, 11, MUTED),
            textbox("txtUsername", "your username", u),
            pad(u, 8),
            label("lblPass", "PASSWORD", u, True, 11, MUTED),
            textbox("txtPassword", "your password", u, True),
            pad(u, 14),
            btn("btnLogin", "Login", u),
            pad(u, 8),
            btn("btnGoRegister", "Create account", u, SOFT, NAVY_DARK, 14),
            pad(u, 8),
            label("lblStatus", "", u, False, 12, RED, "1"),
            pad(u, 12),
        ]),
        *gadgets(u),
    ])

    u = Uid()
    scm("Screen_Register", "Register", [
        pad(u, 20),
        label("lblBrand", "Create account", u, True, 28, NAVY, "1"),
        label("lblSub", "Enter 3 emergency numbers. SOS texts all of them.", u, False, 13, MUTED, "1"),
        pad(u, 12),
        card("Card", u, [
            pad(u, 14),
            label("lblUser", "USERNAME", u, True, 11, MUTED),
            textbox("txtUsername", "simple username", u),
            pad(u, 8),
            label("lblName", "FULL NAME", u, True, 11, MUTED),
            textbox("txtFullName", "name shown to admin", u),
            pad(u, 8),
            label("lblPhone1", "EMERGENCY NUMBER 1", u, True, 11, MUTED),
            textbox("txtPhone1", "09xxxxxxxxx", u, numbers_only=True),
            pad(u, 8),
            label("lblPhone2", "EMERGENCY NUMBER 2", u, True, 11, MUTED),
            textbox("txtPhone2", "09xxxxxxxxx", u, numbers_only=True),
            pad(u, 8),
            label("lblPhone3", "EMERGENCY NUMBER 3", u, True, 11, MUTED),
            textbox("txtPhone3", "09xxxxxxxxx", u, numbers_only=True),
            pad(u, 8),
            label("lblPass", "PASSWORD", u, True, 11, MUTED),
            textbox("txtPassword", "choose a password", u, True),
            pad(u, 8),
            label("lblPass2", "CONFIRM PASSWORD", u, True, 11, MUTED),
            textbox("txtPassword2", "repeat password", u, True),
            pad(u, 14),
            btn("btnRegister", "Register", u),
            pad(u, 8),
            btn("btnBack", "Back to login", u, WHITE, NAVY, 14),
            pad(u, 8),
            label("lblStatus", "", u, False, 12, RED, "1"),
            pad(u, 12),
        ]),
        *gadgets(u),
    ])

    u = Uid()
    scm("Screen_SOS", "SOS", [
        card("Header", u, [
            pad(u, 14),
            label("lblBrand", "CanutoSafe", u, True, 22, WHITE, "1"),
            label("lblHello", "Hello", u, False, 14, SOFT, "1"),
            pad(u, 10),
        ], NAVY),
        pad(u, 16),
        label("lblPhone", "Emergency contact", u, False, 14, TEXT, "1"),
        label("lblLocation", "Last location: waiting for GPS", u, False, 13, MUTED, "1"),
        pad(u, 18),
        btn("btnAllow", "Allow location and SMS", u, NAVY, WHITE, 15),
        pad(u, 8),
        btn("btnSOS", "SOS", u, RED, WHITE, 32, 150),
        pad(u, 8),
        label("lblHint", "SOS sends your location to all 3 emergency numbers.", u, False, 12, MUTED, "1"),
        pad(u, 8),
        label("lblStatus", "", u, False, 13, NAVY, "1"),
        pad(u, 16),
        btn("btnLogout", "Logout", u, WHITE, NAVY, 14),
        {"$Name": "LocationSensor1", "$Type": "LocationSensor", "$Version": "3", "TimeInterval": "1000", "Uuid": u()},
        {"$Name": "Texting1", "$Type": "Texting", "$Version": "5", "GoogleVoiceEnabled": "False", "ReceivingEnabled": "1", "Uuid": u()},
        {"$Name": "Clock1", "$Type": "Clock", "$Version": "4", "TimerEnabled": "False", "TimerInterval": "12000", "Uuid": u()},
        *gadgets(u),
    ])

    u = Uid()
    scm("Screen_Admin", "Admin", [
        card("Header", u, [
            pad(u, 14),
            label("lblBrand", "Admin dashboard", u, True, 22, WHITE, "1"),
            label("lblLive", "New SOS alerts show up here", u, False, 13, SOFT, "1"),
            pad(u, 10),
        ], NAVY_DARK),
        pad(u, 10),
        label("lblEmpty", "No SOS alerts yet.", u, False, 13, MUTED, "1"),
        {
            "$Name": "lstAlerts", "$Type": "ListView", "$Version": "11",
            "BackgroundColor": WHITE, "Height": "280", "TextColor": TEXT, "TextSize": "14",
            "Width": "-2", "Uuid": u(),
        },
        pad(u, 8),
        label("lblDetail", "Select an alert", u, False, 14, TEXT, "1"),
        pad(u, 8),
        btn("btnMap", "Open map", u, NAVY, WHITE, 14),
        pad(u, 6),
        btn("btnResponding", "Mark responding", u, AMBER, WHITE, 14),
        pad(u, 6),
        btn("btnResolved", "Mark resolved", u, GREEN, WHITE, 14),
        pad(u, 6),
        btn("btnRefresh", "Refresh", u, SOFT, NAVY_DARK, 14),
        pad(u, 6),
        btn("btnLogout", "Logout", u, WHITE, NAVY, 14),
        {"$Name": "ActivityStarter1", "$Type": "ActivityStarter", "$Version": "6", "Action": "android.intent.action.VIEW", "Uuid": u()},
        *gadgets(u),
    ])


def refresh_body():
    return chain(
        sv("lines", EMPTY()),
        FOREACH(
            "alertRow",
            gv("alerts"),
            ADDITEMS(
                gv("lines"),
                JOIN([
                    ITEM(G("alertRow"), N(1)),
                    T(" | "),
                    ITEM(G("alertRow"), N(2)),
                    T(" | "),
                    ITEM(G("alertRow"), N(5)),
                ]),
            ),
        ),
        SETP("ListView", "lstAlerts", "Elements", gv("lines")),
        IF(
            MCMP("EQ", LENGTH(gv("alerts")), N(0)),
            LABEL("lblEmpty", T("No SOS alerts yet.")),
            els=LABEL("lblEmpty", T("")),
        ),
    )


def mark_status(status):
    index = GETP("ListView", "lstAlerts", "SelectionIndex")
    return IF(
        MCMP("LT", index, N(1)),
        ALERT(T("Select an alert first")),
        els=chain(
            sv("one", ITEM(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex"))),
            REPLACEITEM(gv("one"), N(5), T(status)),
            REPLACEITEM(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex"), gv("one")),
            FB_STORE(T("alerts"), gv("alerts")),
            CALL("refreshList", [], []),
        ),
    )


def selected_alert():
    return ITEM(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex"))


def bky_screen1():
    reset_ids()
    login_got = IF(
        AND(CMP("EQUAL", gv("phase"), T("pass")), CMP("EQUAL", G("tag"), user_tag("pass_"))),
        IF(
            EMPTY_TEXT(G("value")),
            ALERT(T("Register first. That account does not exist.")),
            els=IF(
                NOT(CMP("EQUAL", G("value"), PTXT("txtPassword"))),
                ALERT(T("Wrong password")),
                els=chain(
                    sv("phase", T("role")),
                    FB_GET(user_tag("role_"), T("user")),
                ),
            ),
        ),
        elseifs=[
            (
                AND(CMP("EQUAL", gv("phase"), T("role")), CMP("EQUAL", G("tag"), user_tag("role_"))),
                chain(
                    sv("savedRole", G("value")),
                    IF(
                        CMP("EQUAL", gv("savedRole"), T("admin")),
                        chain(
                            TINY_STORE("username", gv("pendingUser")),
                            TINY_STORE("role", T("admin")),
                            OPEN("Screen_Admin"),
                        ),
                        els=chain(
                            sv("phase", T("phone")),
                            FB_GET(user_tag("phone_"), T("")),
                        ),
                    ),
                ),
            ),
            (
                AND(CMP("EQUAL", gv("phase"), T("phone")), CMP("EQUAL", G("tag"), user_tag("phone_"))),
                chain(
                    IF(
                        AND(IS_LIST(G("value")), MCMP("GTE", LENGTH(G("value")), N(3))),
                        chain(
                            TINY_STORE("emergency1", ITEM(G("value"), N(1))),
                            TINY_STORE("emergency2", ITEM(G("value"), N(2))),
                            TINY_STORE("emergency3", ITEM(G("value"), N(3))),
                        ),
                        els=chain(
                            TINY_STORE("emergency1", G("value")),
                            TINY_STORE("emergency2", T("")),
                            TINY_STORE("emergency3", T("")),
                        ),
                    ),
                    TINY_STORE("emergencyNumber", contacts_line()),
                    sv("phase", T("name")),
                    FB_GET(user_tag("name_"), T("")),
                ),
            ),
            (
                AND(CMP("EQUAL", gv("phase"), T("name")), CMP("EQUAL", G("tag"), user_tag("name_"))),
                chain(
                    TINY_STORE("fullName", G("value")),
                    TINY_STORE("username", gv("pendingUser")),
                    TINY_STORE("role", T("user")),
                    OPEN("Screen_SOS"),
                ),
            ),
        ],
    )
    write_bky("Screen1", [
        GLOBAL("pendingUser", T("")),
        GLOBAL("phase", T("")),
        GLOBAL("savedRole", T("user")),
        EVENT(
            "Form", "Screen1", "Initialize",
            chain(
                sv("phase", T("")),
                FB_STORE(T("pass_admin"), T("admin123")),
                FB_STORE(T("role_admin"), T("admin")),
                LABEL("lblStatus", T("Admin is seeded. Users must register first.")),
            ),
        ),
        EVENT("Button", "btnGoRegister", "Click", OPEN("Screen_Register")),
        EVENT(
            "Button", "btnLogin", "Click",
            IF(
                OR(EMPTY_TEXT(TXT("txtUsername")), EMPTY_TEXT(PTXT("txtPassword"))),
                ALERT(T("Enter username and password")),
                els=chain(
                    sv("pendingUser", TXT("txtUsername")),
                    sv("phase", T("pass")),
                    LABEL("lblStatus", T("Checking...")),
                    FB_GET(user_tag("pass_"), T("")),
                ),
            ),
        ),
        EVENT("FirebaseDB", "FirebaseDB1", "GotValue", login_got),
    ])


def bky_register():
    reset_ids()
    filled = any_empty([
        EMPTY_TEXT(TXT("txtUsername")),
        EMPTY_TEXT(TXT("txtFullName")),
        EMPTY_TEXT(TXT("txtPhone1")),
        EMPTY_TEXT(TXT("txtPhone2")),
        EMPTY_TEXT(TXT("txtPhone3")),
        EMPTY_TEXT(PTXT("txtPassword")),
        EMPTY_TEXT(PTXT("txtPassword2")),
    ])
    write_bky("Screen_Register", [
        GLOBAL("pendingUser", T("")),
        EVENT("Button", "btnBack", "Click", OPEN("Screen1")),
        EVENT(
            "Button", "btnRegister", "Click",
            IF(
                filled,
                ALERT(T("Fill all fields")),
                elseifs=[
                    (
                        CMP("EQUAL", DOWNCASE(TXT("txtUsername")), T("admin")),
                        ALERT(T("Username admin is reserved. The admin account is already seeded.")),
                    ),
                    (
                        NOT(CMP("EQUAL", PTXT("txtPassword"), PTXT("txtPassword2"))),
                        ALERT(T("Passwords do not match")),
                    ),
                    (
                        CONTAINS(TXT("txtUsername"), T(" ")),
                        ALERT(T("Username cannot contain spaces")),
                    ),
                ],
                els=chain(
                    sv("pendingUser", TXT("txtUsername")),
                    LABEL("lblStatus", T("Checking username...")),
                    FB_GET(user_tag("pass_"), T("")),
                ),
            ),
        ),
        EVENT(
            "FirebaseDB", "FirebaseDB1", "GotValue",
            IF(
                CMP("EQUAL", G("tag"), user_tag("pass_")),
                IF(
                    NOT(EMPTY_TEXT(G("value"))),
                    ALERT(T("That username is already registered. Please login.")),
                    els=chain(
                        FB_STORE(user_tag("pass_"), PTXT("txtPassword")),
                        FB_STORE(user_tag("role_"), T("user")),
                        FB_STORE(user_tag("name_"), TXT("txtFullName")),
                        FB_STORE(user_tag("phone_"), LIST([
                            TXT("txtPhone1"),
                            TXT("txtPhone2"),
                            TXT("txtPhone3"),
                        ])),
                        ALERT(T("Registered. Please login.")),
                        OPEN("Screen1"),
                    ),
                ),
            ),
        ),
    ])


def bky_sos():
    reset_ids()
    show_fix = chain(
        sv("lat", GETP("LocationSensor", "LocationSensor1", "Latitude")),
        sv("lng", GETP("LocationSensor", "LocationSensor1", "Longitude")),
        sv("haveFix", BOOL(True)),
        LABEL("lblLocation", JOIN([T("Last location: "), gv("lat"), T(", "), gv("lng")])),
    )
    def send_to(key):
        return IF(
            NOT(EMPTY_TEXT(TINY(key, ""))),
            chain(
                SETP("Texting", "Texting1", "PhoneNumber", TINY(key, "")),
                SETP("Texting", "Texting1", "Message", help_message()),
                METHOD("Texting", "Texting1", "SendMessageDirect", []),
            ),
        )

    def copy_legacy():
        return IF(
            AND(EMPTY_TEXT(TINY("emergency1", "")), NOT(EMPTY_TEXT(TINY("emergencyNumber", "")))),
            TINY_STORE("emergency1", TINY("emergencyNumber", "")),
        )

    send_help = chain(
        sv("sending", BOOL(True)),
        sv("waitingSend", BOOL(False)),
        copy_legacy(),
        send_to("emergency1"),
        send_to("emergency2"),
        send_to("emergency3"),
        sv("newAlert", LIST([
            TINY("fullName", "User"),
            when_stamp(),
            gv("lat"),
            gv("lng"),
            T("New"),
            contacts_line(),
        ])),
        sv("phase", T("append")),
        SETP("Clock", "Clock1", "TimerEnabled", BOOL(True)),
        FB_GET(T("alerts"), EMPTY()),
        LABEL("lblStatus", T("Sending help text to your 3 numbers...")),
    )
    write_bky("Screen_SOS", [
        GLOBAL("lat", N(0)),
        GLOBAL("lng", N(0)),
        GLOBAL("haveFix", BOOL(False)),
        GLOBAL("waitingSend", BOOL(False)),
        GLOBAL("sending", BOOL(False)),
        GLOBAL("phase", T("")),
        GLOBAL("newAlert", EMPTY()),
        GLOBAL("alerts", EMPTY()),
        GLOBAL("smsReady", BOOL(False)),
        GLOBAL("pendingSend", BOOL(False)),
        GLOBAL("retriedLocation", BOOL(False)),
        GLOBAL("retriedSms", BOOL(False)),
        PROC("sendHelp", [], send_help),
        EVENT(
            "Form", "Screen_SOS", "Initialize",
            chain(
                sv("sending", BOOL(False)),
                sv("waitingSend", BOOL(False)),
                sv("haveFix", BOOL(False)),
                sv("phase", T("")),
                sv("smsReady", BOOL(False)),
                sv("pendingSend", BOOL(False)),
                SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
                IF(
                    EMPTY_TEXT(TINY("username", "")),
                    OPEN("Screen1"),
                    els=chain(
                        copy_legacy(),
                        LABEL("lblHello", JOIN([T("Hello, "), TINY("fullName", "User")])),
                        LABEL("lblPhone", contacts_label()),
                        LABEL("lblStatus", T("Tap Allow location and SMS.")),
                    ),
                ),
            ),
        ),
        EVENT(
            "Button", "btnAllow", "Click",
            METHOD("Notifier", "Notifier1", "ShowChooseDialog", [
                T("Allow location and SMS so this app can send your location in a help text?"),
                T("Enable permissions"),
                T("Allow"),
                T("Not now"),
                BOOL(False),
            ]),
        ),
        EVENT(
            "Notifier", "Notifier1", "AfterChoosing",
            IF(
                CMP("EQUAL", G("choice"), T("Allow")),
                chain(
                    sv("retriedLocation", BOOL(False)),
                    sv("retriedSms", BOOL(False)),
                    LABEL("lblStatus", T("Please tap Allow for location.")),
                    METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")]),
                ),
                els=LABEL("lblStatus", T("Permissions were not enabled.")),
            ),
        ),
        EVENT(
            "Form", "Screen_SOS", "PermissionGranted",
            IF(
                CONTAINS(G("permissionName"), T("LOCATION")),
                chain(
                    SETP("LocationSensor", "LocationSensor1", "Enabled", BOOL(True)),
                    IF(GETP("LocationSensor", "LocationSensor1", "HasLongitude"), show_fix),
                    LABEL("lblStatus", T("Please tap Allow for SMS.")),
                    METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")]),
                ),
                els=IF(
                    CONTAINS(G("permissionName"), T("SMS")),
                    chain(
                        sv("smsReady", BOOL(True)),
                        LABEL("lblStatus", T("Location and SMS are allowed.")),
                        IF(
                            gv("pendingSend"),
                            chain(
                                sv("pendingSend", BOOL(False)),
                                IF(
                                    gv("haveFix"),
                                    CALL("sendHelp", [], []),
                                    els=chain(
                                        sv("waitingSend", BOOL(True)),
                                        LABEL("lblStatus", T("Getting your last location...")),
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
        EVENT(
            "Form", "Screen_SOS", "PermissionDenied",
            IF(
                CONTAINS(G("permissionName"), T("LOCATION")),
                IF(
                    gv("retriedLocation"),
                    ALERT(T("Location is needed for SOS. Open the app again and tap Allow.")),
                    els=chain(
                        sv("retriedLocation", BOOL(True)),
                        ALERT(T("Please tap Allow so the help text can include your location.")),
                        METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")]),
                    ),
                ),
                els=IF(
                    CONTAINS(G("permissionName"), T("SMS")),
                    IF(
                        gv("retriedSms"),
                        ALERT(T("SMS is needed to text your emergency contact. Open the app again and tap Allow.")),
                        els=chain(
                            sv("retriedSms", BOOL(True)),
                            ALERT(T("Please tap Allow so the app can send the help text.")),
                            METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")]),
                        ),
                    ),
                ),
            ),
        ),
        EVENT(
            "LocationSensor", "LocationSensor1", "LocationChanged",
            chain(
                sv("lat", G("latitude")),
                sv("lng", G("longitude")),
                sv("haveFix", BOOL(True)),
                LABEL("lblLocation", JOIN([T("Last location: "), gv("lat"), T(", "), gv("lng")])),
                IF(
                    gv("waitingSend"),
                    chain(
                        sv("waitingSend", BOOL(False)),
                        IF(
                            gv("smsReady"),
                            CALL("sendHelp", [], []),
                            els=chain(
                                sv("pendingSend", BOOL(True)),
                                LABEL("lblStatus", T("Please tap Allow for SMS.")),
                                METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")]),
                            ),
                        ),
                    ),
                ),
            ),
        ),
        EVENT(
            "Button", "btnSOS", "Click",
            IF(
                all_empty([
                    EMPTY_TEXT(TINY("emergency1", "")),
                    EMPTY_TEXT(TINY("emergency2", "")),
                    EMPTY_TEXT(TINY("emergency3", "")),
                    EMPTY_TEXT(TINY("emergencyNumber", "")),
                ]),
                ALERT(T("No emergency numbers. Register with 3 numbers first.")),
                elseifs=[
                    (gv("sending"), ALERT(T("Please wait. The help text is still sending."))),
                    (
                        NOT(gv("haveFix")),
                        chain(
                            sv("waitingSend", BOOL(True)),
                            LABEL("lblStatus", T("Getting your last location...")),
                            METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")]),
                        ),
                    ),
                    (
                        NOT(gv("smsReady")),
                        chain(
                            sv("pendingSend", BOOL(True)),
                            LABEL("lblStatus", T("Please tap Allow for SMS.")),
                            METHOD("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")]),
                        ),
                    ),
                ],
                els=CALL("sendHelp", [], []),
            ),
        ),
        EVENT(
            "FirebaseDB", "FirebaseDB1", "GotValue",
            IF(
                AND(CMP("EQUAL", gv("phase"), T("append")), CMP("EQUAL", G("tag"), T("alerts"))),
                chain(
                    sv("phase", T("")),
                    SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
                    IF(IS_LIST(G("value")), sv("alerts", G("value")), els=sv("alerts", EMPTY())),
                    ADDITEMS(gv("alerts"), gv("newAlert")),
                    FB_STORE(T("alerts"), gv("alerts")),
                    sv("sending", BOOL(False)),
                    LABEL("lblStatus", T("Help text sent to your 3 numbers. Admin was notified.")),
                    ALERT(T("Help text sent to your 3 numbers. Admin was notified.")),
                ),
            ),
        ),
        EVENT(
            "Clock", "Clock1", "Timer",
            chain(
                SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
                sv("sending", BOOL(False)),
                LABEL("lblStatus", T("Texts sent from this phone. Admin list updates when internet is on.")),
            ),
        ),
        EVENT(
            "Button", "btnLogout", "Click",
            chain(METHOD("TinyDB", "TinyDB1", "ClearAll", []), OPEN("Screen1")),
        ),
    ])


def load_alerts():
    return chain(
        IF(IS_LIST(G("value")), sv("alerts", G("value")), els=sv("alerts", EMPTY())),
        CALL("refreshList", [], []),
    )


def bky_admin():
    reset_ids()
    need_pick = MCMP("LT", GETP("ListView", "lstAlerts", "SelectionIndex"), N(1))
    write_bky("Screen_Admin", [
        GLOBAL("alerts", EMPTY()),
        GLOBAL("lines", EMPTY()),
        GLOBAL("one", EMPTY()),
        PROC("refreshList", [], refresh_body()),
        EVENT(
            "Form", "Screen_Admin", "Initialize",
            IF(
                NOT(CMP("EQUAL", TINY("role", ""), T("admin"))),
                OPEN("Screen1"),
                els=FB_GET(T("alerts"), EMPTY()),
            ),
        ),
        EVENT(
            "FirebaseDB", "FirebaseDB1", "GotValue",
            IF(CMP("EQUAL", G("tag"), T("alerts")), load_alerts()),
        ),
        EVENT(
            "FirebaseDB", "FirebaseDB1", "DataChanged",
            IF(CMP("EQUAL", G("tag"), T("alerts")), load_alerts()),
        ),
        EVENT("Button", "btnRefresh", "Click", FB_GET(T("alerts"), EMPTY())),
        EVENT(
            "ListView", "lstAlerts", "AfterPicking",
            chain(
                sv("one", selected_alert()),
                LABEL(
                    "lblDetail",
                    JOIN([
                        T("Name: "), ITEM(gv("one"), N(1)),
                        T("\nTime: "), ITEM(gv("one"), N(2)),
                        T("\nLocation: "), maps_link(ITEM(gv("one"), N(3)), ITEM(gv("one"), N(4))),
                        T("\nTexted: "), ITEM(gv("one"), N(6)),
                        T("\nStatus: "), ITEM(gv("one"), N(5)),
                    ]),
                ),
            ),
        ),
        EVENT(
            "Button", "btnMap", "Click",
            IF(
                need_pick,
                ALERT(T("Select an alert first")),
                els=chain(
                    sv("one", selected_alert()),
                    SETP(
                        "ActivityStarter", "ActivityStarter1", "DataUri",
                        maps_link(ITEM(gv("one"), N(3)), ITEM(gv("one"), N(4))),
                    ),
                    METHOD("ActivityStarter", "ActivityStarter1", "StartActivity", []),
                ),
            ),
        ),
        EVENT("Button", "btnResponding", "Click", mark_status("Responding")),
        EVENT("Button", "btnResolved", "Click", mark_status("Resolved")),
        EVENT(
            "Button", "btnLogout", "Click",
            chain(METHOD("TinyDB", "TinyDB1", "ClearAll", []), OPEN("Screen1")),
        ),
    ])


def write_properties():
    YAP.mkdir(parents=True, exist_ok=True)
    (YAP / "project.properties").write_text(
        "\n".join([
            "main=appinventor.ai_canutosafe.CanutoSafe.Screen1",
            "name=CanutoSafe",
            "assets=../assets",
            "source=../src",
            "build=../build",
            "versioncode=1",
            "versionname=1.0",
            "useslocation=True",
            "aname=CanutoSafe",
            "sizing=Responsive",
            "showlistsasjson=True",
            "actionbar=True",
            "theme=AppTheme.Light.DarkActionBar",
            "color.primary=#0E2A47",
            "color.primary.dark=#081828",
            "color.accent=#E11D48",
            "",
        ]),
        encoding="utf-8",
    )


def component_names(scm_text):
    raw = scm_text.split("$JSON", 1)[1].rsplit("|#", 1)[0].strip()
    doc = json.loads(raw)
    found = {doc["Properties"]["$Name"]}

    def walk(items):
        for comp in items:
            found.add(comp["$Name"])
            walk(comp.get("$Components", []))

    walk(doc["Properties"]["$Components"])
    return found


def validate():
    expected = {"Screen1", "Screen_Register", "Screen_SOS", "Screen_Admin"}
    screens = {p.stem for p in SRC.glob("*.scm")}
    missing = expected - screens
    if missing:
        raise SystemExit("Missing screens: %s" % ", ".join(sorted(missing)))
    for stem in sorted(expected):
        scm_text = (SRC / ("%s.scm" % stem)).read_text(encoding="utf-8")
        names = component_names(scm_text)
        bky = (SRC / ("%s.bky" % stem)).read_text(encoding="utf-8")
        ET.fromstring(bky)
        for inst in re.findall(r'instance_name="([^"]+)"', bky):
            if inst not in names:
                raise SystemExit("%s uses missing component %s" % (stem, inst))
        defs = set(re.findall(r'<field name="NAME">([^<]+)</field>', bky))
        calls = set(re.findall(r'<mutation name="([^"]+)"', bky))
        undefined = sorted(calls - defs)
        if undefined:
            raise SystemExit("%s calls missing procedures: %s" % (stem, ", ".join(undefined)))
        for screen in re.findall(r'controls_openAnotherScreen[\s\S]*?<field name="TEXT">([^<]+)</field>', bky):
            if screen not in expected:
                raise SystemExit("%s opens unknown screen %s" % (stem, screen))


def package_aia():
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / ".gitkeep").write_text("", encoding="utf-8")
    if OUT_AIA.exists():
        OUT_AIA.unlink()
    zip_path = OUT_AIA.with_suffix(".zip")
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder in ("youngandroidproject", "src", "assets"):
            base = ROOT / folder
            for path in base.rglob("*"):
                if path.is_file():
                    arc = "%s/%s" % (folder, path.relative_to(base).as_posix())
                    zf.write(path, arcname=arc)
    zip_path.replace(OUT_AIA)
    return OUT_AIA.stat().st_size


def main():
    SRC.mkdir(parents=True, exist_ok=True)
    build_screens()
    bky_screen1()
    bky_register()
    bky_sos()
    bky_admin()
    write_properties()
    validate()
    size = package_aia()
    print("Created %s (%s bytes)" % (OUT_AIA, size))


if __name__ == "__main__":
    main()
