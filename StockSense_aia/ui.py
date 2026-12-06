# -*- coding: utf-8 -*-
"""Screen JSON helpers and .scm / .bky writers."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "appinventor" / "ai_stocksense" / "StockSenseAI"
ASSETS = ROOT / "assets"
YAP = ROOT / "youngandroidproject"
OUT_AIA = ROOT.parent / "StockSense.aia"

AUTH = (
    "// This source code form is made available by MIT, under the Creative Commons "
    "Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 "
    "license can be found here: https://creativecommons.org/licenses/by-sa/3.0/"
)

GREEN = "&HFF0B6E4F"
GREEN_DARK = "&HFF084C38"
BG = "&HFFF4F7F5"
WHITE = "&HFFFFFFFF"
MUTED = "&HFF5C6F66"
TEXT = "&HFF1A2E24"
SOFT = "&HFFD7EDE4"
WARN = "&HFFC2410C"
AMBER = "&HFFFFF4E5"


class Uid:
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n -= 1
        return str(self.n)


def write_scm(name, title, components, icon=None):
    props = {
        "$Name": name,
        "$Type": "Form",
        "$Version": "32",
        "AppName": "StockSense AI",
        "Title": title,
        "AlignHorizontal": "3",
        "BackgroundColor": BG,
        "Scrollable": "True",
        "Uuid": "0",
        "$Components": components,
    }
    if icon:
        props["Icon"] = icon
        props["AboutScreen"] = "StockSense AI tracks inventory, sales, expiry, and restocking."
    doc = {"authStatement": AUTH, "YaVersion": "237", "Source": "Form", "Properties": props}
    (SRC / ("%s.scm" % name)).write_text(
        "#|\n$JSON\n" + json.dumps(doc, separators=(",", ":")) + "\n|#",
        encoding="utf-8",
    )


def write_bky(name, body):
    # yacodeblocks tells current App Inventor this file is already up to date.
    # Without it, the blocks editor runs a legacy upgrade and then reports that the blocks did not load.
    (SRC / ("%s.bky" % name)).write_text(
        '<xml xmlns="http://www.w3.org/1999/xhtml">\n' + body +
        '\n<yacodeblocks xmlns="https://appinventor.mit.edu/ns/project/" ya-version="237" language-version="39"></yacodeblocks>\n</xml>\n',
        encoding="utf-8",
    )


def pad(uid, h=10):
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


def length(value):
    # App Inventor stores 48% as -1048. The text "48%" is not a number, so the screen refuses to open.
    text = str(value).strip()
    if text.endswith("%"):
        percent = int(text[:-1])
        return str(-1000 - percent)
    return text


def btn(name, text, uid, bg=GREEN, fg=WHITE, size=15, width="-2"):
    return {
        "$Name": name, "$Type": "Button", "$Version": "8", "BackgroundColor": bg,
        "FontBold": "True", "FontSize": str(size), "Shape": "1", "Text": text,
        "TextColor": fg, "Width": length(width), "Uuid": uid(),
    }


def textbox(name, hint, uid, password=False, numbers=False, text=""):
    d = {
        "$Name": name,
        "$Type": "PasswordTextBox" if password else "TextBox",
        "$Version": "8" if password else "15",
        "BackgroundColor": WHITE, "Hint": hint, "TextColor": TEXT, "Width": "-2", "Uuid": uid(),
    }
    if numbers:
        d["NumbersOnly"] = "True"
    if text:
        d["Text"] = text
    return d


def spinner(name, elements, uid):
    return {
        "$Name": name, "$Type": "Spinner", "$Version": "2",
        "ElementsFromString": elements, "Width": "-2", "Uuid": uid(),
    }


def listview(name, uid, height="200"):
    return {
        "$Name": name, "$Type": "ListView", "$Version": "11",
        "Height": str(height), "Width": "-2", "TextSize": "14",
        "BackgroundColor": WHITE, "TextColor": TEXT, "Uuid": uid(),
    }


def harr(name, uid, kids):
    return {
        "$Name": name, "$Type": "HorizontalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "Width": "-2", "Uuid": uid(), "$Components": kids,
    }


def datepicker(name, text, uid):
    return {
        "$Name": name, "$Type": "DatePicker", "$Version": "4",
        "BackgroundColor": GREEN, "FontBold": "True", "FontSize": "15", "Shape": "1",
        "Text": text, "TextColor": WHITE, "Width": "-2", "Uuid": uid(),
    }


def card(name, uid, kids, bg=WHITE):
    return {
        "$Name": name, "$Type": "VerticalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "BackgroundColor": bg, "Width": "-2",
        "Uuid": uid(), "$Components": kids,
    }


def header(uid, title, sub):
    return card("Header", uid, [
        pad(uid, 16),
        label("lblTitle", title, uid, True, 22, WHITE, "1"),
        label("lblWelcome", sub, uid, False, 13, SOFT, "1"),
        pad(uid, 12),
    ], GREEN)


def gadgets(uid, extras=None):
    items = [
        {"$Name": "TinyDB1", "$Type": "TinyDB", "$Version": "3", "Namespace": "StockSense", "Uuid": uid()},
        {"$Name": "Notifier1", "$Type": "Notifier", "$Version": "7", "Uuid": uid()},
        {"$Name": "Clock1", "$Type": "Clock", "$Version": "4", "TimerEnabled": "False", "TimerInterval": "4000", "Uuid": uid()},
    ]
    if extras:
        items.extend(extras)
    return items
