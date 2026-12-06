# -*- coding: utf-8 -*-
"""Build Quiz Bee, the Liceria Tech quiz app, and package QuizBee.aia.

The OpenAI key is read from secrets.local.json beside this folder. It is not stored in git.
"""

import json
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "appinventor" / "ai_liceria" / "QuizBee"
ASSETS = ROOT / "assets"
DESIGNS = ROOT / "designs"
YAP = ROOT / "youngandroidproject"
OUT_AIA = ROOT.parent / "QuizBee.aia"
MEDIA = Path(r"C:\Users\JY-PC\.cursor\projects\c-Users-JY-PC-Desktop-MIT\assets")

AUTH = (
    "// This source code form is made available by MIT, under the Creative Commons "
    "Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 "
    "license can be found here: https://creativecommons.org/licenses/by-sa/3.0/"
)

PRIMARY = "&HFF3428BA"
VIOLET = "&HFF795AC6"
DARK = "&HFF240960"
BG = "&HFFFFF6E1"
WHITE = "&HFFFFFFFF"
TEXT = "&HFF1A1433"
MUTED = "&HFF5C5680"
SOFT = "&HFFE7E0FF"
PALE = "&HFFF3EEFF"

USERS = [
    ("admin", "admin123", "teacher", "Teacher"),
    ("student", "student123", "student", "Maria"),
]

# These were shipped as sample questions. They are removed once and are not added again.
SAMPLE_QUESTIONS = [
    "What gas do plants take in during photosynthesis?",
    "What is the boiling point of water at sea level?",
    "Which planet is known as the Red Planet?",
    "What force pulls objects toward Earth?",
    "What is 7 times 8?",
    "What is the square root of 81?",
    "How many degrees are in a right angle?",
    "What is 15 percent of 200?",
    "Which word is a noun?",
    "What is the plural of child?",
    "Which sentence is correct?",
    "A person who writes books is called what?",
    "Who was the first President of the Philippines?",
    "In what year did the Philippines gain independence from Spain?",
    "Jose Rizal was born in which town?",
    "Who is honored on Rizal Day?",
]

def _load_openai_key():
    path = ROOT.parent / "secrets.local.json"
    if not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    return data.get("quizbee", "") or ""


OPENAI_KEY = _load_openai_key()

SUBJECTS = ["Science", "Mathematics", "English", "History"]

SYSTEM_PROMPT = (
    "You create quiz questions for students. "
    "Always answer with multiple-choice questions, even if the teacher asks in another way. "
    "Every question has exactly 4 choices and exactly one correct answer. "
    "Reply with JSON only. No markdown. No extra words. "
    "Use this shape: {\"questions\":[{\"q\":\"question text\",\"a\":\"choice A\",\"b\":\"choice B\",\"c\":\"choice C\",\"d\":\"choice D\",\"answer\":\"B\"}]} "
    "The answer field must be only the letter A, B, C, or D. "
    "Do not use the ^ character. Keep every choice short."
)


class Ids:
    def __init__(self):
        self.n = 0

    def reset(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return "b%d" % self.n


ID = Ids()


def xid():
    return ID()


def reset_ids():
    ID.reset()


def T(s):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return '<block type="text" id="%s"><field name="TEXT">%s</field></block>' % (xid(), s)


def N(n):
    return '<block type="math_number" id="%s"><field name="NUM">%s</field></block>' % (xid(), n)


def BOOL(v):
    return '<block type="logic_boolean" id="%s"><field name="BOOL">%s</field></block>' % (
        xid(), "TRUE" if v else "FALSE"
    )


def G(name):
    return (
        '<block type="lexical_variable_get" id="%s"><mutation></mutation>'
        '<field name="VAR">%s</field></block>' % (xid(), name)
    )


def GP(name):
    return (
        '<block type="lexical_variable_get" id="%s"><mutation><eventparam name="%s"></eventparam></mutation>'
        '<field name="VAR">%s</field></block>' % (xid(), name, name)
    )


def gv(name):
    return G("global " + name)


def sv(name, value):
    return (
        '<block type="lexical_variable_set" id="%s"><mutation></mutation>'
        '<field name="VAR">global %s</field><value name="VALUE">%s</value></block>'
        % (xid(), name, value)
    )


def _attach_next(block_xml, next_xml):
    # A chain ends with the first block's close tag. Attach to the tail block,
    # otherwise the head gets two next sockets and the screen blocks do not run.
    suffix = ""
    rest = block_xml
    tail = "</next></block>"
    while rest.endswith(tail):
        suffix = tail + suffix
        rest = rest[:-len(tail)]
    idx = rest.rfind("</block>")
    if idx < 0 or rest[idx:] != "</block>":
        raise ValueError("chain item is not a block")
    return rest[:idx] + "<next>" + next_xml + "</next></block>" + suffix


def chain(*stmts):
    stmts = [s for s in stmts if s]
    if not stmts:
        raise ValueError("empty chain")
    acc = stmts[-1]
    for stmt in reversed(stmts[:-1]):
        acc = _attach_next(stmt, acc)
    return acc


def IF(cond, do, els=None, elseifs=None):
    elseifs = elseifs or []
    bits = []
    if elseifs or els:
        attrs = []
        if elseifs:
            attrs.append('elseif="%d"' % len(elseifs))
        if els:
            attrs.append('else="1"')
        bits.append("<mutation %s></mutation>" % " ".join(attrs))
    bits.append('<value name="IF0">%s</value><statement name="DO0">%s</statement>' % (cond, do))
    for i, (c, d) in enumerate(elseifs, 1):
        bits.append('<value name="IF%d">%s</value><statement name="DO%d">%s</statement>' % (i, c, i, d))
    if els:
        bits.append('<statement name="ELSE">%s</statement>' % els)
    return '<block type="controls_if" id="%s">%s</block>' % (xid(), "".join(bits))


def FOREACH(var, list_xml, do):
    return (
        '<block type="controls_forEach" id="%s"><field name="VAR">%s</field>'
        '<value name="LIST">%s</value><statement name="DO">%s</statement></block>'
        % (xid(), var, list_xml, do)
    )


def FORRANGE(var, start, end, step, do):
    return (
        '<block type="controls_forRange" id="%s"><field name="VAR">%s</field>'
        '<value name="START">%s</value><value name="END">%s</value><value name="STEP">%s</value>'
        '<statement name="DO">%s</statement></block>'
        % (xid(), var, start, end, step, do)
    )


def PROC(name, args, body):
    argmut = "".join('<arg name="%s"></arg>' % a for a in args)
    return (
        '<block type="procedures_defnoreturn" id="%s"><mutation>%s</mutation>'
        '<field name="NAME">%s</field><statement name="STACK">%s</statement></block>'
        % (xid(), argmut, name, body)
    )


def FUN(name, args, ret):
    argmut = "".join('<arg name="%s"></arg>' % a for a in args)
    return (
        '<block type="procedures_defreturn" id="%s"><mutation>%s</mutation>'
        '<field name="NAME">%s</field><value name="RETURN">%s</value></block>'
        % (xid(), argmut, name, ret)
    )


def CALL(name, argnames, values):
    argmut = "".join('<arg name="%s"></arg>' % a for a in argnames)
    vals = "".join('<value name="ARG%d">%s</value>' % (i, v) for i, v in enumerate(values))
    return (
        '<block type="procedures_callnoreturn" id="%s"><mutation name="%s">%s</mutation>%s</block>'
        % (xid(), name, argmut, vals)
    )


def CALLR(name, argnames, values):
    argmut = "".join('<arg name="%s"></arg>' % a for a in argnames)
    vals = "".join('<value name="ARG%d">%s</value>' % (i, v) for i, v in enumerate(values))
    return (
        '<block type="procedures_callreturn" id="%s"><mutation name="%s">%s</mutation>%s</block>'
        % (xid(), name, argmut, vals)
    )


def JOIN(parts):
    if len(parts) < 2:
        raise ValueError("join needs at least 2 parts")
    vals = "".join('<value name="ADD%d">%s</value>' % (i, p) for i, p in enumerate(parts))
    return '<block type="text_join" id="%s"><mutation items="%d"></mutation>%s</block>' % (
        xid(), len(parts), vals
    )


def LIST(items):
    vals = "".join('<value name="ADD%d">%s</value>' % (i, p) for i, p in enumerate(items))
    return '<block type="lists_create_with" id="%s"><mutation items="%d"></mutation>%s</block>' % (
        xid(), len(items), vals
    )


def EMPTY():
    return '<block type="lists_create_with" id="%s"><mutation items="0"></mutation></block>' % xid()


def METHOD(ctype, inst, method, args):
    vals = "".join('<value name="ARG%d">%s</value>' % (i, a) for i, a in enumerate(args))
    return (
        '<block type="component_method" id="%s"><mutation component_type="%s" method_name="%s" '
        'is_generic="false" instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR" id="%s" decomposable="false">%s</field>%s</block>'
        % (xid(), ctype, method, inst, xid(), inst, vals)
    )


def GETP(ctype, inst, prop):
    return (
        '<block type="component_set_get" id="%s"><mutation component_type="%s" set_or_get="get" '
        'property_name="%s" is_generic="false" instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR" id="%s" decomposable="false">%s</field>'
        '<field name="PROP" id="%s" decomposable="false">%s</field></block>'
        % (xid(), ctype, prop, inst, xid(), inst, xid(), prop)
    )


def SETP(ctype, inst, prop, value):
    return (
        '<block type="component_set_get" id="%s"><mutation component_type="%s" set_or_get="set" '
        'property_name="%s" is_generic="false" instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR" id="%s" decomposable="false">%s</field>'
        '<field name="PROP" id="%s" decomposable="false">%s</field>'
        '<value name="VALUE">%s</value></block>'
        % (xid(), ctype, prop, inst, xid(), inst, xid(), prop, value)
    )


def EVENT(ctype, inst, ev, body):
    return (
        '<block type="component_event" id="%s" inline="false"><mutation component_type="%s" '
        'is_generic="false" instance_name="%s" event_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR" id="%s" decomposable="false">%s</field>'
        '<statement name="DO">%s</statement></block>'
        % (xid(), ctype, inst, ev, xid(), inst, body)
    )


def GLOBAL(name, value):
    return (
        '<block type="global_declaration" id="%s"><field name="NAME">%s</field>'
        '<value name="VALUE">%s</value></block>' % (xid(), name, value)
    )


def OPEN(screen):
    return '<block type="controls_openAnotherScreen" id="%s"><value name="SCREEN">%s</value></block>' % (
        xid(), T(screen)
    )


def CLOSE():
    return '<block type="controls_closeScreen" id="%s"></block>' % xid()


def AND(a, b):
    return '<block type="logic_operation" id="%s"><field name="OP">AND</field><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), a, b
    )


def OR(a, b):
    return '<block type="logic_operation" id="%s"><field name="OP">OR</field><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), a, b
    )


def NOT(a):
    return '<block type="logic_negate" id="%s"><value name="BOOL">%s</value></block>' % (xid(), a)


def EMPTY_TEXT(v):
    return '<block type="text_isEmpty" id="%s"><value name="VALUE">%s</value></block>' % (xid(), v)


def CMP(op, a, b):
    return '<block type="text_compare" id="%s"><field name="OP">%s</field><value name="TEXT1">%s</value><value name="TEXT2">%s</value></block>' % (
        xid(), op, a, b
    )


def MCMP(op, a, b):
    return '<block type="math_compare" id="%s"><field name="OP">%s</field><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), op, a, b
    )


def ADD(a, b):
    return '<block type="math_add" id="%s"><mutation items="2"></mutation><value name="NUM0">%s</value><value name="NUM1">%s</value></block>' % (
        xid(), a, b
    )


def SUB(a, b):
    return '<block type="math_subtract" id="%s"><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), a, b
    )


def MUL(a, b):
    return '<block type="math_multiply" id="%s"><mutation items="2"></mutation><value name="NUM0">%s</value><value name="NUM1">%s</value></block>' % (
        xid(), a, b
    )


def DIV(a, b):
    return '<block type="math_divide" id="%s"><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), a, b
    )


def ROUND(a):
    return '<block type="math_round" id="%s"><field name="OP">ROUND</field><value name="NUM">%s</value></block>' % (
        xid(), a
    )


def RAND(a, b):
    return '<block type="math_random_int" id="%s"><value name="FROM">%s</value><value name="TO">%s</value></block>' % (
        xid(), a, b
    )


def SPLIT(text, at):
    return (
        '<block type="text_split" id="%s"><mutation mode="SPLIT"></mutation><field name="OP">SPLIT</field>'
        '<value name="TEXT">%s</value><value name="AT">%s</value></block>' % (xid(), text, at)
    )


def ISLIST(value):
    return '<block type="lists_is_list" id="%s"><value name="ITEM">%s</value></block>' % (xid(), value)


def CONTAINS(text, piece):
    return (
        '<block type="text_contains" id="%s"><mutation mode="CONTAINS"></mutation><field name="OP">CONTAINS</field>'
        '<value name="TEXT">%s</value><value name="PIECE">%s</value></block>' % (xid(), text, piece)
    )


def STARTS(text, piece):
    return (
        '<block type="text_starts_at" id="%s"><value name="TEXT">%s</value><value name="PIECE">%s</value></block>'
        % (xid(), text, piece)
    )


def REPLACE(text, seg, rep):
    return (
        '<block type="text_replace_all" id="%s"><value name="TEXT">%s</value>'
        '<value name="SEGMENT">%s</value><value name="REPLACEMENT">%s</value></block>'
        % (xid(), text, seg, rep)
    )


def ITEM(list_xml, num):
    return '<block type="lists_select_item" id="%s"><value name="LIST">%s</value><value name="NUM">%s</value></block>' % (
        xid(), list_xml, num
    )


def LENGTH(list_xml):
    return '<block type="lists_length" id="%s"><value name="LIST">%s</value></block>' % (xid(), list_xml)


def ADDITEMS(list_xml, item):
    return (
        '<block type="lists_add_items" id="%s"><mutation items="1"></mutation>'
        '<value name="LIST">%s</value><value name="ITEM0">%s</value></block>' % (xid(), list_xml, item)
    )


def REPLACEITEM(list_xml, num, item):
    return (
        '<block type="lists_replace_item" id="%s"><value name="LIST">%s</value>'
        '<value name="NUM">%s</value><value name="ITEM">%s</value></block>' % (xid(), list_xml, num, item)
    )


def REMOVEITEM(list_xml, index):
    return (
        '<block type="lists_remove_item" id="%s"><value name="LIST">%s</value><value name="INDEX">%s</value></block>'
        % (xid(), list_xml, index)
    )


def LOOKUP(key, dict_xml, notfound):
    return (
        '<block type="dictionaries_lookup" id="%s"><value name="KEY">%s</value>'
        '<value name="DICT">%s</value><value name="NOTFOUND">%s</value></block>'
        % (xid(), key, dict_xml, notfound)
    )


def UP(v):
    return '<block type="text_changeCase" id="%s"><field name="OP">UPCASE</field><value name="TEXT">%s</value></block>' % (
        xid(), v
    )


def TRIM(v):
    return '<block type="text_trim" id="%s"><field name="OP">BOTH</field><value name="TEXT">%s</value></block>' % (
        xid(), v
    )


def NEWLINE():
    return '<block type="text" id="%s"><field name="TEXT">&#10;</field></block>' % xid()


def CR():
    return '<block type="text" id="%s"><field name="TEXT">&#13;</field></block>' % xid()


def TEXTLEN(v):
    return '<block type="text_length" id="%s"><value name="VALUE">%s</value></block>' % (xid(), v)


def SEG(text, start, length):
    return (
        '<block type="text_segment" id="%s"><value name="TEXT">%s</value>'
        '<value name="START">%s</value><value name="LENGTH">%s</value></block>'
        % (xid(), text, start, length)
    )


def NOW():
    return METHOD("Clock", "Clock1", "Now", [])


def FORMAT_DATE(instant, pattern):
    return METHOD("Clock", "Clock1", "FormatDate", [instant, T(pattern)])


def TINY(key, default=""):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), T(default)])


def TINY_LIST(key):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), EMPTY()])


def TINY_NUM(key, default):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), N(default)])


def TINY_STORE(key, value):
    return METHOD("TinyDB", "TinyDB1", "StoreValue", [T(key), value])


def ALERT(msg):
    return METHOD("Notifier", "Notifier1", "ShowAlert", [msg])


def LABEL(inst, value):
    return SETP("Label", inst, "Text", value)


def TXT(inst):
    return GETP("TextBox", inst, "Text")


def SPIN():
    return GETP("Spinner", "spnSubject", "Selection")


def PTXT(inst):
    return GETP("PasswordTextBox", inst, "Text")


def F(row, index):
    idx = N(index) if isinstance(index, int) else index
    return CALLR("field", ["rec", "index"], [row, idx])


def field_proc():
    return FUN("field", ["rec", "index"], ITEM(SPLIT(GP("rec"), T("^")), GP("index")))


def pct_proc():
    return FUN(
        "pct",
        ["rec"],
        ROUND(DIV(MUL(ADD(F(GP("rec"), 4), N(0)), N(100)), ADD(F(GP("rec"), 5), N(0)))),
    )


def CLEAN(v):
    return TRIM(REPLACE(REPLACE(REPLACE(v, T("^"), T(" ")), NEWLINE(), T(" ")), CR(), T(" ")))


def IS_ABCD():
    # Each comparison needs its own letter block. Reusing one block duplicates ids.
    return OR(
        OR(CMP("EQUAL", gv("letter"), T("A")), CMP("EQUAL", gv("letter"), T("B"))),
        OR(CMP("EQUAL", gv("letter"), T("C")), CMP("EQUAL", gv("letter"), T("D"))),
    )


def ANY_EMPTY(values):
    expr = EMPTY_TEXT(values[0])
    for value in values[1:]:
        expr = OR(expr, EMPTY_TEXT(value))
    return expr


def NUMTXT(v):
    return ADD(v, N(0))


def row_join(parts):
    bits = []
    for i, part in enumerate(parts):
        if i:
            bits.append(T("^"))
        bits.append(T(part))
    return JOIN(bits)


def logout():
    return chain(
        TINY_STORE("sessionUser", T("")),
        TINY_STORE("sessionName", T("")),
        TINY_STORE("sessionRole", T("")),
        OPEN("Screen1"),
    )


def need_login(body):
    return IF(EMPTY_TEXT(gv("sessionUser")), OPEN("Screen1"), body)


class Uid:
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n -= 1
        return str(self.n)


def length(value):
    text = str(value).strip()
    if text.endswith("%"):
        return str(-1000 - int(text[:-1]))
    return text


def write_scm(name, title, components):
    found = set()

    def walk(items):
        for comp in items:
            if comp["$Name"] in found:
                raise SystemExit("duplicate component %s on %s" % (comp["$Name"], name))
            found.add(comp["$Name"])
            walk(comp.get("$Components", []))

    walk(components)
    props = {
        "$Name": name,
        "$Type": "Form",
        "$Version": "32",
        "AppName": "Quiz Bee",
        "Title": title,
        "AlignHorizontal": "3",
        "BackgroundColor": BG,
        "Scrollable": "True",
        "Icon": "quizbee_icon.jpg",
        "Uuid": "0",
        "$Components": components,
    }
    if name == "Screen1":
        props["AboutScreen"] = (
            "Quiz Bee by Liceria Tech. Teachers generate questions with AI. "
            "Students answer and get a score."
        )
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


def pad(uid, h=10):
    return {"$Name": "pad%s" % uid(), "$Type": "Label", "$Version": "6", "Height": str(h), "Text": "", "Uuid": uid()}


def label(name, text, uid, bold=False, size=14, color=TEXT, align="0", width="-2"):
    d = {
        "$Name": name, "$Type": "Label", "$Version": "6", "FontSize": str(size),
        "Text": text, "TextColor": color, "Width": length(width), "Uuid": uid(),
    }
    if bold:
        d["FontBold"] = "True"
    if align != "0":
        d["TextAlignment"] = align
    return d


def btn(name, text, uid, bg=PRIMARY, fg=WHITE, size=15, width="-2"):
    return {
        "$Name": name, "$Type": "Button", "$Version": "8", "BackgroundColor": bg,
        "FontBold": "True", "FontSize": str(size), "Shape": "1", "Text": text,
        "TextColor": fg, "Width": length(width), "Uuid": uid(),
    }


def spinner(name, elements, uid):
    return {
        "$Name": name, "$Type": "Spinner", "$Version": "2",
        "ElementsFromString": elements, "Width": "-2", "Uuid": uid(),
    }


def textbox(name, hint, uid, password=False, numbers=False, text="", multi=False, height=""):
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
    if multi:
        d["MultiLine"] = "True"
    if height:
        d["Height"] = str(height)
    return d


def listview(name, uid, height="220"):
    return {
        "$Name": name, "$Type": "ListView", "$Version": "11",
        "Height": str(height), "Width": "-2", "TextSize": "15",
        "BackgroundColor": WHITE, "TextColor": TEXT, "Uuid": uid(),
    }


def harr(name, uid, kids):
    return {
        "$Name": name, "$Type": "HorizontalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "Width": "-2", "Uuid": uid(), "$Components": kids,
    }


def answer_btn(name, letter, uid):
    row = btn(name, letter, uid, PRIMARY, WHITE, 16)
    row["TextAlignment"] = "0"
    return row


def card(name, uid, kids, bg=WHITE):
    return {
        "$Name": name, "$Type": "VerticalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "BackgroundColor": bg, "Width": "-2",
        "Uuid": uid(), "$Components": kids,
    }


def header(uid, title, sub):
    return card("Header", uid, [
        pad(uid, 18),
        label("lblTitle", title, uid, True, 26, WHITE, "1"),
        label("lblWelcome", sub, uid, False, 14, SOFT, "1"),
        pad(uid, 14),
    ], PRIMARY)


def image(name, picture, uid, height):
    return {
        "$Name": name, "$Type": "Image", "$Version": "8", "Height": str(height),
        "Picture": picture, "ScalePictureToFit": "True", "Width": "-2", "Uuid": uid(),
    }


def tiny(uid):
    return {"$Name": "TinyDB1", "$Type": "TinyDB", "$Version": "3", "Namespace": "QuizBee", "Uuid": uid()}


def clouddb(uid):
    # Token is left unset. App Inventor fills it for the DEFAULT server when the project opens.
    return {
        "$Name": "CloudDB1", "$Type": "CloudDB", "$Version": "2",
        "ProjectID": "QuizBee", "RedisPort": "6381", "RedisServer": "DEFAULT",
        "UseSSL": "True", "Uuid": uid(),
    }


def CLOUD_GET(tag, default):
    return METHOD("CloudDB", "CloudDB1", "GetValue", [tag, default])


def CLOUD_PUT(tag, value):
    return METHOD("CloudDB", "CloudDB1", "StoreValue", [tag, value])


def CLOUD_ADD(tag, item):
    return METHOD("CloudDB", "CloudDB1", "AppendValueToList", [tag, item])


def SUBTAG(code):
    return JOIN([T("sub-"), code])


def BOARDTAG(code):
    return JOIN([T("board-"), code])


def WHOTAG(code):
    return JOIN([T("who-"), code])


def QSTAG(code):
    return JOIN([T("qs-"), code])


def SCORETAG(code, player):
    return JOIN([T("sc-"), code, T("-"), player])


def player_key():
    return JOIN([gv("sessionUser"), T("~"), gv("deviceTag")])


def player_name():
    return JOIN([gv("sessionName"), T(" · "), gv("deviceTag")])


def ensure_device():
    return IF(
        EMPTY_TEXT(TINY("deviceTag", "")),
        chain(
            sv("deviceTag", JOIN([one_letter(), one_letter(), one_letter(), one_letter()])),
            TINY_STORE("deviceTag", gv("deviceTag")),
        ),
        sv("deviceTag", TINY("deviceTag", "")),
    )


def one_letter():
    return SEG(T("ABCDEFGHJKLMNPQRSTUVWXYZ"), RAND(N(1), N(24)), N(1))


def notifier(uid):
    return {"$Name": "Notifier1", "$Type": "Notifier", "$Version": "7", "Uuid": uid()}


def clock(uid, interval="1000"):
    return {
        "$Name": "Clock1", "$Type": "Clock", "$Version": "4",
        "TimerEnabled": "False", "TimerInterval": str(interval), "Uuid": uid(),
    }


def web(uid):
    return {
        "$Name": "Web1", "$Type": "Web", "$Version": "9",
        "Url": "https://api.openai.com/v1/chat/completions",
        "Timeout": "60000", "Uuid": uid(),
    }


def globals_of(pairs):
    return [GLOBAL(name, value) for name, value in pairs]


def enable_answers(on):
    flag = BOOL(on)
    return chain(
        SETP("Button", "btnA", "Enabled", flag),
        SETP("Button", "btnB", "Enabled", BOOL(on)),
        SETP("Button", "btnC", "Enabled", BOOL(on)),
        SETP("Button", "btnD", "Enabled", BOOL(on)),
    )


def build_login():
    uid = Uid()
    write_scm("Screen1", "Quiz Bee", [
        pad(uid, 12),
        image("imgLogo", "quizbee_logo.jpg", uid, 150),
        label("lblBrand", "QUIZ BEE", uid, True, 28, DARK, "1"),
        label("lblSub", "Liceria Tech", uid, False, 14, MUTED, "1"),
        pad(uid, 8),
        card("LoginCard", uid, [
            pad(uid, 8),
            label("lblUser", "Username", uid, True, 13, DARK),
            textbox("txtUser", "Enter your username", uid),
            label("lblPass", "Password", uid, True, 13, DARK),
            textbox("txtPass", "Enter your password", uid, password=True),
            pad(uid, 6),
            btn("btnLogin", "LOGIN", uid),
            btn("btnSign", "CREATE ACCOUNT", uid, VIOLET),
            label("lblHint", "Teacher: admin    Student: student", uid, False, 12, MUTED, "1"),
            pad(uid, 8),
        ]),
        pad(uid, 16),
        tiny(uid),
        notifier(uid),
    ])
    reset_ids()
    def account_list():
        return LIST([row_join(user) for user in USERS])

    blocks = globals_of([
        ("users", EMPTY()), ("questions", EMPTY()), ("seedFlag", T("")),
        ("found", BOOL(False)), ("known", BOOL(False)),
        ("sessionUser", T("")), ("sessionName", T("")), ("sessionRole", T("")),
        ("apiKey", T("")), ("samples", EMPTY()), ("kept", EMPTY()), ("hit", BOOL(False)),
    ])
    blocks.append(field_proc())
    blocks.append(PROC("dropSamples", [], chain(
        sv("questions", TINY_LIST("questions")),
        sv("samples", LIST([T(text) for text in SAMPLE_QUESTIONS])),
        sv("kept", EMPTY()),
        IF(
            ISLIST(gv("questions")),
            FOREACH("q", gv("questions"), chain(
                sv("hit", BOOL(False)),
                IF(
                    CONTAINS(G("q"), T("^")),
                    FOREACH("s", gv("samples"), IF(
                        CMP("EQUAL", UP(F(G("q"), 2)), UP(G("s"))),
                        sv("hit", BOOL(True)),
                    )),
                ),
                IF(NOT(gv("hit")), ADDITEMS(gv("kept"), G("q"))),
            )),
        ),
        TINY_STORE("questions", gv("kept")),
    )))
    blocks.append(PROC("loadData", [], chain(
        sv("seedFlag", TINY("seeded", "")),
        IF(
            NOT(CMP("EQUAL", gv("seedFlag"), T("quizbee6"))),
            chain(
                CALL("dropSamples", [], []),
                sv("users", TINY_LIST("users")),
                IF(
                    NOT(ISLIST(gv("users"))),
                    chain(sv("users", account_list()), TINY_STORE("users", gv("users"))),
                    IF(
                        MCMP("LT", LENGTH(gv("users")), N(1)),
                        chain(sv("users", account_list()), TINY_STORE("users", gv("users"))),
                    ),
                ),
                TINY_STORE("seeded", T("quizbee6")),
            ),
            sv("users", TINY_LIST("users")),
        ),
        sv("apiKey", TINY("apiKey", "")),
        IF(EMPTY_TEXT(gv("apiKey")), chain(
            sv("apiKey", T(OPENAI_KEY)),
            TINY_STORE("apiKey", gv("apiKey")),
        )),
    )))
    blocks.append(PROC("tryLogin", [], chain(
        sv("found", BOOL(False)),
        sv("known", BOOL(False)),
        FOREACH("row", gv("users"), IF(
            CMP("EQUAL", F(G("row"), 1), TRIM(TXT("txtUser"))),
            chain(
                sv("known", BOOL(True)),
                IF(CMP("EQUAL", F(G("row"), 2), TRIM(PTXT("txtPass"))), chain(
                    sv("found", BOOL(True)),
                    sv("sessionUser", F(G("row"), 1)),
                    sv("sessionName", F(G("row"), 4)),
                    sv("sessionRole", F(G("row"), 3)),
                )),
            ),
        )),
        IF(
            gv("found"),
            chain(
                TINY_STORE("sessionUser", gv("sessionUser")),
                TINY_STORE("sessionName", gv("sessionName")),
                TINY_STORE("sessionRole", gv("sessionRole")),
                OPEN("Screen_Menu"),
            ),
            IF(
                gv("known"),
                ALERT(T("Wrong password.")),
                ALERT(T("No account with that username. Tap SIGN UP.")),
            ),
        ),
    )))
    blocks.extend([
        EVENT("Form", "Screen1", "Initialize", CALL("loadData", [], [])),
        EVENT("Button", "btnLogin", "Click", IF(
            OR(EMPTY_TEXT(TRIM(TXT("txtUser"))), EMPTY_TEXT(TRIM(PTXT("txtPass")))),
            ALERT(T("Enter your username and password.")),
            CALL("tryLogin", [], []),
        )),
        EVENT("Button", "btnSign", "Click", OPEN("Screen_Register")),
    ])
    write_bky("Screen1", blocks)


def build_register():
    uid = Uid()
    write_scm("Screen_Register", "Create account", [
        pad(uid, 16),
        image("imgLogo", "quizbee_logo.jpg", uid, 120),
        label("lblBrand", "CREATE ACCOUNT", uid, True, 26, DARK, "1"),
        label("lblSub", "Quiz Bee  ·  Liceria Tech", uid, False, 14, MUTED, "1"),
        pad(uid, 8),
        card("SignCard", uid, [
            pad(uid, 8),
            label("lblUser", "Username", uid, True, 13, DARK),
            textbox("txtUser", "Choose a username", uid),
            label("lblPass", "Password", uid, True, 13, DARK),
            textbox("txtPass", "Choose a password", uid, password=True),
            label("lblName", "Full name", uid, True, 13, DARK),
            textbox("txtName", "Enter your full name", uid),
            pad(uid, 6),
            btn("btnCreate", "CREATE ACCOUNT", uid, VIOLET),
            btn("btnBack", "BACK TO LOGIN", uid, WHITE, VIOLET),
            pad(uid, 8),
        ]),
        pad(uid, 16),
        tiny(uid),
        notifier(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("users", EMPTY()),
        ("known", BOOL(False)),
    ])
    blocks.append(field_proc())
    blocks.append(PROC("signUp", [], IF(
        ANY_EMPTY([TRIM(TXT("txtUser")), TRIM(PTXT("txtPass")), TRIM(TXT("txtName"))]),
        ALERT(T("Enter a username, password, and full name.")),
        IF(
            OR(
                OR(CONTAINS(TXT("txtUser"), T("^")), CONTAINS(PTXT("txtPass"), T("^"))),
                CONTAINS(TXT("txtName"), T("^")),
            ),
            ALERT(T("Do not use the ^ character in your account.")),
            IF(
                OR(CMP("EQUAL", UP(TRIM(TXT("txtUser"))), T("ADMIN")), CMP("EQUAL", UP(TRIM(TXT("txtUser"))), T("STUDENT"))),
                ALERT(T("That username is reserved.")),
                chain(
                    sv("known", BOOL(False)),
                    FOREACH("row", gv("users"), IF(
                        CMP("EQUAL", UP(F(G("row"), 1)), UP(TRIM(TXT("txtUser")))),
                        sv("known", BOOL(True)),
                    )),
                    IF(
                        gv("known"),
                        ALERT(T("That username is already used.")),
                        chain(
                            ADDITEMS(gv("users"), JOIN([
                                TRIM(TXT("txtUser")), T("^"), TRIM(PTXT("txtPass")), T("^"),
                                T("student"), T("^"), TRIM(TXT("txtName")),
                            ])),
                            TINY_STORE("users", gv("users")),
                            ALERT(T("Account created. You can log in now.")),
                            OPEN("Screen1"),
                        ),
                    ),
                ),
            ),
        ),
    )))
    blocks.extend([
        EVENT("Form", "Screen_Register", "Initialize", sv("users", TINY_LIST("users"))),
        EVENT("Button", "btnCreate", "Click", CALL("signUp", [], [])),
        EVENT("Button", "btnBack", "Click", OPEN("Screen1")),
    ])
    write_bky("Screen_Register", blocks)


def build_menu():
    uid = Uid()
    manage = btn("btnManage", "MANAGE QUESTIONS", uid, VIOLET)
    manage["Visible"] = "False"
    write_scm("Screen_Menu", "Quiz Menu", [
        header(uid, "Hello", "Quiz menu"),
        pad(uid, 10),
        label("lblMenu", "QUIZ MENU", uid, True, 16, DARK, "1"),
        label("lblPick", "Tap a subject to answer it", uid, False, 13, MUTED, "1"),
        listview("lstCats", uid, 240),
        label("lblChosen", "Select a subject, then start.", uid, False, 14, DARK, "1"),
        pad(uid, 6),
        btn("btnStart", "START QUIZ", uid),
        btn("btnParty", "PLAY TOGETHER", uid, VIOLET),
        harr("RowLinks", uid, [
            btn("btnBoard", "LEADERBOARD", uid, PALE, DARK, 13, "48%"),
            btn("btnProgress", "MY PROGRESS", uid, PALE, DARK, 13, "48%"),
        ]),
        manage,
        btn("btnLogout", "LOGOUT", uid, WHITE, VIOLET),
        pad(uid, 12),
        tiny(uid),
        notifier(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("questions", EMPTY()), ("sessionUser", T("")), ("sessionName", T("")),
        ("sessionRole", T("")), ("category", T("")), ("cats", EMPTY()),
        ("seen", BOOL(False)),
    ])
    blocks.append(field_proc())
    blocks.append(PROC("showCats", [], chain(
        sv("questions", TINY_LIST("questions")),
        sv("cats", LIST([T(name) for name in SUBJECTS])),
        IF(
            ISLIST(gv("questions")),
            FOREACH("q", gv("questions"), IF(
                CONTAINS(G("q"), T("^")),
                chain(
                    sv("seen", BOOL(False)),
                    FOREACH("c", gv("cats"), IF(
                        CMP("EQUAL", UP(G("c")), UP(F(G("q"), 1))),
                        sv("seen", BOOL(True)),
                    )),
                    IF(NOT(gv("seen")), ADDITEMS(gv("cats"), F(G("q"), 1))),
                ),
            )),
        ),
        SETP("ListView", "lstCats", "Elements", gv("cats")),
    )))
    blocks.append(EVENT("Form", "Screen_Menu", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("sessionRole", TINY("sessionRole", "")),
        sv("category", TINY("category", "")),
        need_login(chain(
            LABEL("lblTitle", JOIN([T("Hello, "), gv("sessionName")])),
            IF(
                CMP("EQUAL", gv("sessionRole"), T("teacher")),
                LABEL("lblWelcome", T("Teacher")),
                LABEL("lblWelcome", T("Student")),
            ),
            SETP("Button", "btnManage", "Visible", CMP("EQUAL", gv("sessionRole"), T("teacher"))),
            IF(
                EMPTY_TEXT(gv("category")),
                LABEL("lblChosen", T("Select a subject, then start.")),
                LABEL("lblChosen", JOIN([T("Selected: "), gv("category")])),
            ),
            CALL("showCats", [], []),
        )),
    )))
    blocks.append(EVENT("ListView", "lstCats", "AfterPicking", IF(
        MCMP("GT", GETP("ListView", "lstCats", "SelectionIndex"), N(0)),
        chain(
            sv("category", GETP("ListView", "lstCats", "Selection")),
            TINY_STORE("category", gv("category")),
            TINY_STORE("roomPlay", T("")),
            LABEL("lblChosen", JOIN([T("Opening "), gv("category")])),
            OPEN("Screen_Quiz"),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Menu", "OtherScreenClosed", CALL("showCats", [], [])))
    blocks.extend([
        EVENT("Button", "btnStart", "Click", IF(
            EMPTY_TEXT(gv("category")),
            ALERT(T("Select a subject first.")),
            chain(TINY_STORE("roomPlay", T("")), OPEN("Screen_Quiz")),
        )),
        EVENT("Button", "btnParty", "Click", OPEN("Screen_Party")),
        EVENT("Button", "btnBoard", "Click", OPEN("Screen_Board")),
        EVENT("Button", "btnProgress", "Click", OPEN("Screen_Progress")),
        EVENT("Button", "btnManage", "Click", OPEN("Screen_Manage")),
        EVENT("Button", "btnLogout", "Click", logout()),
    ])
    write_bky("Screen_Menu", blocks)


def build_quiz():
    uid = Uid()
    write_scm("Screen_Quiz", "Quiz", [
        card("TopBar", uid, [
            pad(uid, 12),
            label("lblSubject", "Subject", uid, True, 16, WHITE, "1"),
            harr("RowMeta", uid, [
                label("lblProgress", "Question 1 of 5", uid, True, 13, WHITE, "1", "34%"),
                label("lblScore", "Score 0", uid, True, 13, WHITE, "1", "33%"),
                label("lblTime", "20", uid, True, 18, "&HFFFFE08A", "1", "28%"),
            ]),
            pad(uid, 10),
        ], DARK),
        pad(uid, 10),
        card("QuestionCard", uid, [
            pad(uid, 14),
            label("lblQuestion", "The question will appear here.", uid, True, 18, TEXT, "0"),
            pad(uid, 10),
        ]),
        pad(uid, 8),
        answer_btn("btnA", "A", uid),
        pad(uid, 6),
        answer_btn("btnB", "B", uid),
        pad(uid, 6),
        answer_btn("btnC", "C", uid),
        pad(uid, 6),
        answer_btn("btnD", "D", uid),
        label("lblFeedback", "Choose A, B, C, or D", uid, True, 15, VIOLET, "1"),
        btn("btnNext", "NEXT", uid),
        btn("btnQuit", "QUIT", uid, WHITE, MUTED),
        pad(uid, 12),
        tiny(uid),
        notifier(uid),
        clock(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("questions", EMPTY()), ("sessionUser", T("")), ("sessionName", T("")),
        ("sessionRole", T("")), ("category", T("")), ("roomPlay", T("")), ("pool", EMPTY()),
        ("quiz", EMPTY()), ("take", N(5)), ("idx", N(1)), ("qIndex", N(1)),
        ("score", N(0)), ("total", N(0)), ("row", T("")), ("locked", BOOL(False)),
        ("waiting", BOOL(False)), ("done", BOOL(False)), ("seconds", N(20)),
        ("timerSec", N(20)), ("quizSize", N(5)), ("review", EMPTY()),
        ("correct", T("")), ("letter", T("")), ("whenText", T("")), ("scores", EMPTY()),
        ("parts", EMPTY()),
    ])
    blocks.append(field_proc())
    blocks.append(PROC("showQuestion", [], IF(
        MCMP("GT", gv("qIndex"), LENGTH(gv("quiz"))),
        CALL("finish", [], []),
        chain(
            sv("row", ITEM(gv("quiz"), gv("qIndex"))),
            sv("parts", SPLIT(gv("row"), T("^"))),
            IF(
                MCMP("GTE", LENGTH(gv("parts")), N(7)),
                chain(
                    LABEL("lblQuestion", ITEM(gv("parts"), N(2))),
                    SETP("Button", "btnA", "Text", JOIN([T("A.  "), ITEM(gv("parts"), N(3))])),
                    SETP("Button", "btnB", "Text", JOIN([T("B.  "), ITEM(gv("parts"), N(4))])),
                    SETP("Button", "btnC", "Text", JOIN([T("C.  "), ITEM(gv("parts"), N(5))])),
                    SETP("Button", "btnD", "Text", JOIN([T("D.  "), ITEM(gv("parts"), N(6))])),
                ),
                chain(
                    LABEL("lblQuestion", gv("row")),
                    SETP("Button", "btnA", "Text", T("A")),
                    SETP("Button", "btnB", "Text", T("B")),
                    SETP("Button", "btnC", "Text", T("C")),
                    SETP("Button", "btnD", "Text", T("D")),
                ),
            ),
            LABEL("lblSubject", gv("category")),
            LABEL("lblProgress", JOIN([T("Question "), gv("qIndex"), T(" of "), LENGTH(gv("quiz"))])),
            LABEL("lblScore", JOIN([T("Score "), gv("score")])),
            sv("seconds", gv("timerSec")),
            IF(MCMP("LT", gv("seconds"), N(5)), sv("seconds", N(20))),
            LABEL("lblTime", JOIN([T(""), gv("seconds")])),
            LABEL("lblFeedback", T("Choose A, B, C, or D")),
            sv("locked", BOOL(False)),
            sv("waiting", BOOL(False)),
            enable_answers(True),
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(True)),
        ),
    )))
    blocks.append(PROC("finish", [], IF(
        NOT(gv("done")),
        chain(
            sv("done", BOOL(True)),
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
            sv("total", LENGTH(gv("quiz"))),
            sv("whenText", FORMAT_DATE(NOW(), "MMM d, yyyy HH:mm")),
            sv("scores", TINY_LIST("scores")),
            ADDITEMS(gv("scores"), JOIN([
                gv("sessionUser"), T("^"), gv("sessionName"), T("^"), gv("category"), T("^"),
                gv("score"), T("^"), gv("total"), T("^"), gv("whenText"),
            ])),
            TINY_STORE("scores", gv("scores")),
            TINY_STORE("lastScore", gv("score")),
            TINY_STORE("lastTotal", gv("total")),
            TINY_STORE("lastSubject", gv("category")),
            TINY_STORE("lastWhen", gv("whenText")),
            TINY_STORE("review", gv("review")),
            OPEN("Screen_Result"),
        ),
    )))
    blocks.append(PROC("goNext", [], IF(
        NOT(gv("done")),
        chain(
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
            sv("qIndex", ADD(gv("qIndex"), N(1))),
            IF(
                MCMP("GT", gv("qIndex"), LENGTH(gv("quiz"))),
                CALL("finish", [], []),
                CALL("showQuestion", [], []),
            ),
        ),
    )))
    blocks.append(PROC("pick", ["letter"], IF(
        NOT(gv("locked")),
        chain(
            sv("locked", BOOL(True)),
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
            enable_answers(False),
            sv("correct", UP(TRIM(F(gv("row"), 7)))),
            sv("letter", UP(TRIM(GP("letter")))),
            IF(
                CMP("EQUAL", gv("letter"), gv("correct")),
                chain(
                    sv("score", ADD(gv("score"), N(1))),
                    LABEL("lblFeedback", T("Correct")),
                    LABEL("lblScore", JOIN([T("Score "), gv("score")])),
                ),
                LABEL("lblFeedback", JOIN([T("Wrong. The answer is "), gv("correct"), T(".")])),
            ),
            ADDITEMS(gv("review"), JOIN([
                gv("qIndex"), T(". "), F(gv("row"), 2),
                T(" | You: "), gv("letter"), T(" | Answer: "), gv("correct"),
            ])),
            TINY_STORE("review", gv("review")),
            TINY_STORE("lastScore", gv("score")),
        ),
    )))
    blocks.append(PROC("buildQuiz", [], chain(
        sv("done", BOOL(False)),
        sv("pool", EMPTY()),
        IF(
            NOT(ISLIST(gv("questions"))),
            chain(
                LABEL("lblQuestion", T("Saved questions could not be read. Log out, then log in again.")),
                LABEL("lblFeedback", T("The quiz data was cleared.")),
            ),
            chain(
                FOREACH("q", gv("questions"), chain(
                    sv("parts", SPLIT(G("q"), T("^"))),
                    IF(
                        MCMP("GTE", LENGTH(gv("parts")), N(7)),
                        IF(
                            CMP("EQUAL", UP(TRIM(ITEM(gv("parts"), N(1)))), UP(TRIM(gv("category")))),
                            ADDITEMS(gv("pool"), G("q")),
                        ),
                    ),
                )),
                IF(
                    MCMP("LT", LENGTH(gv("pool")), N(1)),
                    chain(
                        LABEL("lblQuestion", JOIN([
                            T("No questions are saved for "), gv("category"), T("."),
                        ])),
                        LABEL("lblFeedback", T("Ask a teacher to generate questions, then open this subject again.")),
                    ),
                    None,
                ),
            ),
        ),
        IF(
            MCMP("LT", LENGTH(gv("pool")), N(1)),
            LABEL("lblSubject", gv("category")),
            chain(
                sv("take", gv("quizSize")),
                IF(MCMP("LT", gv("take"), N(1)), sv("take", N(5))),
                IF(MCMP("GT", gv("take"), LENGTH(gv("pool"))), sv("take", LENGTH(gv("pool")))),
                TINY_STORE("freshCount", N(0)),
                sv("quiz", EMPTY()),
                sv("idx", LENGTH(gv("pool"))),
                FORRANGE("i", N(1), gv("take"), N(1), chain(
                    ADDITEMS(gv("quiz"), ITEM(gv("pool"), gv("idx"))),
                    sv("idx", SUB(gv("idx"), N(1))),
                )),
                sv("qIndex", N(1)),
                sv("score", N(0)),
                sv("review", EMPTY()),
                sv("locked", BOOL(False)),
                sv("waiting", BOOL(False)),
                TINY_STORE("review", gv("review")),
                TINY_STORE("lastScore", N(0)),
                TINY_STORE("lastTotal", LENGTH(gv("quiz"))),
                CALL("showQuestion", [], []),
            ),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Quiz", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("category", TINY("category", "")),
        sv("roomPlay", TINY("roomPlay", "")),
        sv("timerSec", N(20)),
        sv("quizSize", N(5)),
        LABEL("lblSubject", gv("category")),
        IF(
            CMP("EQUAL", gv("roomPlay"), T("yes")),
            chain(
                sv("questions", TINY_LIST("roomQuiz")),
                IF(NOT(ISLIST(gv("questions"))), sv("questions", TINY_LIST("questions"))),
            ),
            sv("questions", TINY_LIST("questions")),
        ),
        need_login(IF(
            EMPTY_TEXT(gv("category")),
            chain(ALERT(T("Select a subject first.")), OPEN("Screen_Menu")),
            CALL("buildQuiz", [], []),
        )),
    )))
    blocks.append(EVENT("Clock", "Clock1", "Timer", IF(
        gv("waiting"),
        chain(
            sv("seconds", SUB(gv("seconds"), N(1))),
            IF(MCMP("LTE", gv("seconds"), N(0)), chain(
                sv("waiting", BOOL(False)),
                CALL("goNext", [], []),
            )),
        ),
        IF(NOT(gv("locked")), chain(
            sv("seconds", SUB(gv("seconds"), N(1))),
            LABEL("lblTime", JOIN([T(""), gv("seconds")])),
            IF(MCMP("LTE", gv("seconds"), N(0)), chain(
                sv("locked", BOOL(True)),
                enable_answers(False),
                LABEL("lblFeedback", T("Time is up")),
                ADDITEMS(gv("review"), JOIN([
                    gv("qIndex"), T(". "), F(gv("row"), 2),
                    T(" | Time is up | Answer: "), UP(TRIM(F(gv("row"), 7))),
                ])),
                TINY_STORE("review", gv("review")),
                sv("waiting", BOOL(True)),
                sv("seconds", N(2)),
            )),
        )),
    )))
    blocks.extend([
        EVENT("Button", "btnA", "Click", CALL("pick", ["letter"], [T("A")])),
        EVENT("Button", "btnB", "Click", CALL("pick", ["letter"], [T("B")])),
        EVENT("Button", "btnC", "Click", CALL("pick", ["letter"], [T("C")])),
        EVENT("Button", "btnD", "Click", CALL("pick", ["letter"], [T("D")])),
        EVENT("Button", "btnNext", "Click", IF(
            NOT(gv("locked")),
            chain(
                ADDITEMS(gv("review"), JOIN([
                    gv("qIndex"), T(". "), F(gv("row"), 2), T(" | Skipped"),
                ])),
                CALL("goNext", [], []),
            ),
            CALL("goNext", [], []),
        )),
        EVENT("Button", "btnQuit", "Click", chain(
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
            OPEN("Screen_Menu"),
        )),
    ])
    write_bky("Screen_Quiz", blocks)


def build_result():
    uid = Uid()
    room_btn = btn("btnRoom", "SEE WHO IS WINNING", uid, VIOLET)
    room_btn["Visible"] = "False"
    write_scm("Screen_Result", "Result", [
        header(uid, "RESULT", "Your score"),
        pad(uid, 12),
        label("lblScoreBig", "0/0", uid, True, 42, VIOLET, "1"),
        label("lblPct", "0%", uid, True, 22, DARK, "1"),
        label("lblMsg", "Quiz complete", uid, True, 22, TEXT, "1"),
        label("lblWho", "Subject", uid, False, 15, MUTED, "1"),
        label("lblRoom", "", uid, False, 14, VIOLET, "1"),
        pad(uid, 6),
        listview("lstReview", uid, 180),
        pad(uid, 6),
        btn("btnAgain", "PLAY AGAIN", uid),
        btn("btnCategory", "CHANGE CATEGORY", uid, VIOLET),
        room_btn,
        btn("btnLogout", "LOGOUT", uid, WHITE, MUTED),
        pad(uid, 12),
        tiny(uid),
        notifier(uid),
        clouddb(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("sessionUser", T("")), ("sessionName", T("")),
        ("lastScore", N(0)), ("lastTotal", N(0)), ("lastSubject", T("")),
        ("lastWhen", T("")), ("review", EMPTY()), ("pct", N(0)), ("msg", T("")),
        ("roomCode", T("")), ("roomPlay", T("")),
        ("deviceTag", T("")), ("playerId", T("")), ("mine", T("")),
    ])
    blocks.append(field_proc())
    blocks.append(EVENT("Form", "Screen_Result", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("lastScore", NUMTXT(TINY_NUM("lastScore", 0))),
        sv("lastTotal", NUMTXT(TINY_NUM("lastTotal", 0))),
        sv("lastSubject", TINY("lastSubject", "")),
        sv("lastWhen", TINY("lastWhen", "")),
        sv("review", TINY_LIST("review")),
        need_login(chain(
            sv("pct", N(0)),
            IF(
                MCMP("GT", gv("lastTotal"), N(0)),
                sv("pct", ROUND(DIV(MUL(gv("lastScore"), N(100)), gv("lastTotal")))),
            ),
            IF(
                MCMP("GTE", gv("pct"), N(90)),
                sv("msg", T("Excellent")),
                sv("msg", T("Keep practicing")),
                [
                    (MCMP("GTE", gv("pct"), N(75)), sv("msg", T("Great job"))),
                    (MCMP("GTE", gv("pct"), N(50)), sv("msg", T("Good try"))),
                ],
            ),
            LABEL("lblScoreBig", JOIN([gv("lastScore"), T("/"), gv("lastTotal")])),
            LABEL("lblPct", JOIN([gv("pct"), T("%")])),
            LABEL("lblMsg", JOIN([gv("msg"), T(", "), gv("sessionName"), T(".")])),
            LABEL("lblWho", JOIN([T("Subject: "), gv("lastSubject"), T("   "), gv("lastWhen")])),
            IF(
                MCMP("LT", LENGTH(gv("review")), N(1)),
                SETP("ListView", "lstReview", "Elements", LIST([T("No answers recorded.")])),
                SETP("ListView", "lstReview", "Elements", gv("review")),
            ),
            sv("roomCode", TINY("roomCode", "")),
            sv("roomPlay", TINY("roomPlay", "")),
            IF(
                CMP("EQUAL", gv("roomPlay"), T("yes")),
                IF(
                    EMPTY_TEXT(gv("roomCode")),
                    SETP("Button", "btnRoom", "Visible", BOOL(False)),
                    chain(
                        ensure_device(),
                        sv("playerId", player_key()),
                        sv("mine", JOIN([
                            player_key(), T("^"), player_name(), T("^"), gv("lastSubject"), T("^"),
                            gv("lastScore"), T("^"), gv("lastTotal"), T("^"), gv("lastWhen"),
                        ])),
                        CLOUD_PUT(SCORETAG(gv("roomCode"), gv("playerId")), gv("mine")),
                        SETP("Button", "btnRoom", "Visible", BOOL(True)),
                        LABEL("lblRoom", JOIN([T("Your score is in room "), gv("roomCode"), T(".")])),
                    ),
                ),
                SETP("Button", "btnRoom", "Visible", BOOL(False)),
            ),
        )),
    )))
    blocks.append(EVENT("CloudDB", "CloudDB1", "CloudDBError", LABEL(
        "lblRoom", JOIN([T("Could not send the score. "), G("message")]),
    )))
    blocks.extend([
        EVENT("Button", "btnAgain", "Click", OPEN("Screen_Quiz")),
        EVENT("Button", "btnRoom", "Click", OPEN("Screen_Party")),
        EVENT("Button", "btnCategory", "Click", OPEN("Screen_Menu")),
        EVENT("Button", "btnLogout", "Click", logout()),
    ])
    write_bky("Screen_Result", blocks)


def build_party():
    uid = Uid()
    write_scm("Screen_Party", "Play together", [
        header(uid, "PLAY TOGETHER", "Highest score wins"),
        pad(uid, 8),
        label("lblHint", "One phone creates the room. The other phone enters that code.", uid, False, 14, MUTED, "1"),
        label("lblSubj", "Subject for a new room", uid, True, 13, DARK),
        spinner("spnSubject", ",".join(SUBJECTS), uid),
        btn("btnCreate", "CREATE ROOM", uid),
        label("lblCode", "----", uid, True, 40, DARK, "1"),
        textbox("txtCode", "Enter room code", uid),
        btn("btnJoin", "JOIN ROOM", uid, VIOLET),
        label("lblStatus", "Create a room or enter a code.", uid, False, 14, VIOLET, "1"),
        label("lblWinner", "Highest score appears here.", uid, True, 16, DARK, "1"),
        listview("lstLive", uid, 220),
        btn("btnPlay", "START QUIZ", uid),
        btn("btnLeave", "LEAVE ROOM", uid, WHITE, MUTED),
        btn("btnBack", "BACK", uid, WHITE, VIOLET),
        pad(uid, 8),
        tiny(uid),
        notifier(uid),
        clouddb(uid),
        clock(uid, 4000),
    ])
    reset_ids()

    def zero_row():
        return JOIN([
            player_key(), T("^"), player_name(), T("^"), gv("category"),
            T("^"), T("0"), T("^"), T("0"), T("^"), T(""),
        ])

    blocks = globals_of([
        ("sessionUser", T("")), ("sessionName", T("")), ("category", T("")),
        ("roomCode", T("")), ("deviceTag", T("")), ("playerId", T("")),
        ("board", EMPTY()), ("lines", EMPTY()), ("copy", EMPTY()), ("ranked", EMPTY()),
        ("bestI", N(1)), ("bestP", N(0)), ("p", N(0)), ("total", N(0)),
        ("n", N(0)), ("rank", N(0)), ("foundAt", N(0)), ("mine", T("")),
        ("phase", T("")), ("busy", BOOL(False)), ("dirty", BOOL(False)),
        ("joinMode", BOOL(False)), ("qsReady", BOOL(False)),
        ("who", EMPTY()), ("ids", EMPTY()), ("rows", EMPTY()),
        ("loadAt", N(1)), ("currentId", T("")),
        ("questions", EMPTY()), ("pool", EMPTY()), ("incoming", EMPTY()),
        ("seen", BOOL(False)),
    ])
    blocks.append(field_proc())
    blocks.append(PROC("setPct", ["rec"], chain(
        sv("p", N(0)),
        sv("total", ADD(F(GP("rec"), 5), N(0))),
        IF(
            MCMP("GT", gv("total"), N(0)),
            sv("p", ROUND(DIV(MUL(ADD(F(GP("rec"), 4), N(0)), N(100)), gv("total")))),
        ),
    )))
    blocks.append(PROC("showLive", [], chain(
        IF(NOT(ISLIST(gv("board"))), sv("board", EMPTY())),
        sv("copy", EMPTY()),
        FOREACH("row", gv("board"), ADDITEMS(gv("copy"), G("row"))),
        sv("ranked", EMPTY()),
        sv("n", LENGTH(gv("board"))),
        FORRANGE("k", N(1), gv("n"), N(1), IF(
            MCMP("GT", LENGTH(gv("copy")), N(0)),
            chain(
                sv("bestI", N(1)),
                CALL("setPct", ["rec"], [ITEM(gv("copy"), N(1))]),
                sv("bestP", gv("p")),
                FORRANGE("j", N(2), LENGTH(gv("copy")), N(1), chain(
                    CALL("setPct", ["rec"], [ITEM(gv("copy"), G("j"))]),
                    IF(MCMP("GT", gv("p"), gv("bestP")), chain(
                        sv("bestP", gv("p")),
                        sv("bestI", G("j")),
                    )),
                )),
                ADDITEMS(gv("ranked"), ITEM(gv("copy"), gv("bestI"))),
                REMOVEITEM(gv("copy"), gv("bestI")),
            ),
        )),
        sv("lines", EMPTY()),
        sv("rank", N(0)),
        FOREACH("row", gv("ranked"), chain(
            sv("rank", ADD(gv("rank"), N(1))),
            CALL("setPct", ["rec"], [G("row")]),
            ADDITEMS(gv("lines"), JOIN([
                gv("rank"), T(". "), F(G("row"), 2),
                T("  "), F(G("row"), 4), T("/"), F(G("row"), 5),
                T("  "), gv("p"), T("%"),
            ])),
        )),
        IF(
            MCMP("LT", LENGTH(gv("lines")), N(1)),
            chain(
                LABEL("lblWinner", T("Waiting for players.")),
                SETP("ListView", "lstLive", "Elements", LIST([T("Waiting for players.")])),
            ),
            chain(
                CALL("setPct", ["rec"], [ITEM(gv("ranked"), N(1))]),
                LABEL("lblWinner", JOIN([
                    T("Highest: "), F(ITEM(gv("ranked"), N(1)), 2),
                    T("  "), gv("p"), T("%"),
                ])),
                SETP("ListView", "lstLive", "Elements", gv("lines")),
            ),
        ),
    )))
    blocks.append(PROC("dedupeWho", [], chain(
        sv("ids", EMPTY()),
        IF(
            ISLIST(gv("who")),
            FOREACH("pid", gv("who"), IF(
                NOT(EMPTY_TEXT(G("pid"))),
                chain(
                    sv("foundAt", N(0)),
                    FORRANGE("i", N(1), LENGTH(gv("ids")), N(1), IF(
                        AND(
                            MCMP("EQ", gv("foundAt"), N(0)),
                            CMP("EQUAL", ITEM(gv("ids"), G("i")), G("pid")),
                        ),
                        sv("foundAt", G("i")),
                    )),
                    IF(MCMP("EQ", gv("foundAt"), N(0)), ADDITEMS(gv("ids"), G("pid"))),
                ),
            )),
        ),
    )))
    blocks.append(PROC("uploadQs", [], chain(
        sv("questions", TINY_LIST("questions")),
        sv("pool", EMPTY()),
        IF(
            ISLIST(gv("questions")),
            FOREACH("q", gv("questions"), IF(
                AND(
                    CONTAINS(G("q"), T("^")),
                    CMP("EQUAL", UP(F(G("q"), 1)), UP(gv("category"))),
                ),
                ADDITEMS(gv("pool"), G("q")),
            )),
        ),
        IF(
            MCMP("GT", LENGTH(gv("pool")), N(0)),
            chain(
                CLOUD_PUT(QSTAG(gv("roomCode")), gv("pool")),
                TINY_STORE("roomQuiz", gv("pool")),
            ),
            LABEL("lblStatus", JOIN([
                T("No saved questions for this subject yet. Generate them, then come back. Code: "),
                gv("roomCode"),
            ])),
        ),
    )))
    blocks.append(PROC("mergeQs", [], chain(
        sv("questions", TINY_LIST("questions")),
        IF(NOT(ISLIST(gv("questions"))), sv("questions", EMPTY())),
        IF(
            AND(ISLIST(gv("incoming")), MCMP("GT", LENGTH(gv("incoming")), N(0))),
            FOREACH("q", gv("incoming"), chain(
                sv("seen", BOOL(False)),
                FOREACH("old", gv("questions"), IF(
                    CMP("EQUAL", G("old"), G("q")),
                    sv("seen", BOOL(True)),
                )),
                IF(NOT(gv("seen")), ADDITEMS(gv("questions"), G("q"))),
            )),
        ),
        TINY_STORE("questions", gv("questions")),
    )))
    blocks.append(PROC("loadNext", [], IF(
        MCMP("GT", gv("loadAt"), LENGTH(gv("ids"))),
        chain(
            sv("board", gv("rows")),
            CALL("showLive", [], []),
            sv("busy", BOOL(False)),
            sv("phase", T("")),
            IF(gv("dirty"), chain(sv("dirty", BOOL(False)), CALL("beginLoad", [], []))),
        ),
        chain(
            sv("phase", T("score")),
            sv("currentId", ITEM(gv("ids"), gv("loadAt"))),
            CLOUD_GET(SCORETAG(gv("roomCode"), gv("currentId")), T("")),
        ),
    )))
    blocks.append(PROC("beginLoad", [], IF(
        EMPTY_TEXT(gv("roomCode")),
        chain(sv("busy", BOOL(False)), sv("phase", T(""))),
        chain(
            sv("dirty", BOOL(False)),
            sv("busy", BOOL(True)),
            sv("phase", T("who")),
            CLOUD_GET(WHOTAG(gv("roomCode")), EMPTY()),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Party", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("category", TINY("category", "")),
        sv("roomCode", TINY("roomCode", "")),
        ensure_device(),
        sv("playerId", player_key()),
        need_login(chain(
            IF(
                EMPTY_TEXT(gv("roomCode")),
                chain(
                    LABEL("lblCode", T("----")),
                    LABEL("lblStatus", T("Create a room or enter a code.")),
                    SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
                    sv("busy", BOOL(False)),
                ),
                chain(
                    LABEL("lblCode", gv("roomCode")),
                    LABEL("lblStatus", JOIN([T("Room "), gv("roomCode"), T(" is open.")])),
                    SETP("Clock", "Clock1", "TimerEnabled", BOOL(True)),
                    sv("joinMode", BOOL(False)),
                    sv("qsReady", BOOL(False)),
                    sv("busy", BOOL(True)),
                    sv("phase", T("qs")),
                    CLOUD_GET(QSTAG(gv("roomCode")), EMPTY()),
                ),
            ),
        )),
    )))
    blocks.append(EVENT("CloudDB", "CloudDB1", "GotValue", IF(
        AND(CMP("EQUAL", gv("phase"), T("subject")), CMP("EQUAL", G("tag"), SUBTAG(gv("roomCode")))),
        IF(
            EMPTY_TEXT(G("value")),
            chain(
                sv("busy", BOOL(False)),
                sv("phase", T("")),
                sv("joinMode", BOOL(False)),
                sv("roomCode", TINY("roomCode", "")),
                LABEL("lblStatus", T("That room does not exist yet. Check the code.")),
                ALERT(T("That room does not exist yet.")),
            ),
            chain(
                sv("category", TRIM(G("value"))),
                TINY_STORE("category", gv("category")),
                TINY_STORE("roomCode", gv("roomCode")),
                TINY_STORE("roomHost", T("no")),
                LABEL("lblCode", gv("roomCode")),
                LABEL("lblStatus", JOIN([T("Joined "), gv("roomCode"), T(". Subject: "), gv("category")])),
                SETP("Clock", "Clock1", "TimerEnabled", BOOL(True)),
                sv("phase", T("qs")),
                CLOUD_GET(QSTAG(gv("roomCode")), EMPTY()),
            ),
        ),
        elseifs=[
            (
                AND(CMP("EQUAL", gv("phase"), T("qs")), CMP("EQUAL", G("tag"), QSTAG(gv("roomCode")))),
                chain(
                    sv("incoming", G("value")),
                    CALL("mergeQs", [], []),
                    IF(
                        CMP("EQUAL", TINY("roomHost", ""), T("yes")),
                        chain(sv("qsReady", BOOL(True)), CALL("uploadQs", [], [])),
                        IF(
                            AND(ISLIST(gv("incoming")), MCMP("GT", LENGTH(gv("incoming")), N(0))),
                            chain(
                                TINY_STORE("roomQuiz", gv("incoming")),
                                sv("qsReady", BOOL(True)),
                                LABEL("lblStatus", JOIN([
                                    T("Joined "), gv("roomCode"), T(". Questions are ready."),
                                ])),
                            ),
                            LABEL("lblStatus", JOIN([
                                T("Joined "), gv("roomCode"),
                                T(". Waiting for questions from the phone that made the room."),
                            ])),
                        ),
                    ),
                    IF(
                        gv("joinMode"),
                        chain(
                            sv("phase", T("mine")),
                            CLOUD_GET(SCORETAG(gv("roomCode"), gv("playerId")), T("")),
                        ),
                        CALL("beginLoad", [], []),
                    ),
                ),
            ),
            (
                AND(
                    CMP("EQUAL", gv("phase"), T("mine")),
                    CMP("EQUAL", G("tag"), SCORETAG(gv("roomCode"), gv("playerId"))),
                ),
                chain(
                    IF(EMPTY_TEXT(G("value")), CLOUD_PUT(SCORETAG(gv("roomCode"), gv("playerId")), zero_row())),
                    CLOUD_ADD(WHOTAG(gv("roomCode")), gv("playerId")),
                    sv("joinMode", BOOL(False)),
                    CALL("beginLoad", [], []),
                ),
            ),
            (
                AND(CMP("EQUAL", gv("phase"), T("who")), CMP("EQUAL", G("tag"), WHOTAG(gv("roomCode")))),
                chain(
                    IF(ISLIST(G("value")), sv("who", G("value")), els=sv("who", EMPTY())),
                    CALL("dedupeWho", [], []),
                    sv("rows", EMPTY()),
                    sv("loadAt", N(1)),
                    CALL("loadNext", [], []),
                ),
            ),
            (
                AND(
                    CMP("EQUAL", gv("phase"), T("score")),
                    CMP("EQUAL", G("tag"), SCORETAG(gv("roomCode"), gv("currentId"))),
                ),
                chain(
                    IF(
                        AND(NOT(EMPTY_TEXT(G("value"))), CONTAINS(G("value"), T("^"))),
                        ADDITEMS(gv("rows"), G("value")),
                    ),
                    sv("loadAt", ADD(gv("loadAt"), N(1))),
                    CALL("loadNext", [], []),
                ),
            ),
        ],
        els=IF(
            OR(CMP("EQUAL", gv("phase"), T("who")), CMP("EQUAL", gv("phase"), T("score"))),
            chain(sv("busy", BOOL(False)), sv("phase", T(""))),
        ),
    )))
    blocks.append(EVENT("CloudDB", "CloudDB1", "DataChanged", IF(
        NOT(EMPTY_TEXT(gv("roomCode"))),
        IF(
            CMP("EQUAL", G("tag"), QSTAG(gv("roomCode"))),
            chain(
                sv("incoming", G("value")),
                CALL("mergeQs", [], []),
                IF(
                    AND(ISLIST(gv("incoming")), MCMP("GT", LENGTH(gv("incoming")), N(0))),
                    chain(
                        TINY_STORE("roomQuiz", gv("incoming")),
                        sv("qsReady", BOOL(True)),
                        IF(
                            NOT(CMP("EQUAL", TINY("roomHost", ""), T("yes"))),
                            LABEL("lblStatus", JOIN([
                                T("Questions are ready for room "), gv("roomCode"), T("."),
                            ])),
                        ),
                    ),
                ),
            ),
            IF(
                OR(
                    CMP("EQUAL", G("tag"), WHOTAG(gv("roomCode"))),
                    MCMP("GT", STARTS(G("tag"), JOIN([T("sc-"), gv("roomCode"), T("-")])), N(0)),
                ),
                IF(gv("busy"), sv("dirty", BOOL(True)), CALL("beginLoad", [], [])),
            ),
        ),
    )))
    blocks.append(EVENT("CloudDB", "CloudDB1", "CloudDBError", chain(
        LABEL("lblStatus", JOIN([T("Room connection: "), G("message")])),
        sv("busy", BOOL(False)),
        sv("phase", T("")),
        sv("joinMode", BOOL(False)),
        IF(CMP("EQUAL", TINY("roomHost", ""), T("yes")), sv("qsReady", BOOL(True))),
    )))
    blocks.append(EVENT("Clock", "Clock1", "Timer", IF(
        AND(NOT(EMPTY_TEXT(gv("roomCode"))), NOT(gv("busy"))),
        CALL("beginLoad", [], []),
    )))
    blocks.extend([
        EVENT("Button", "btnCreate", "Click", chain(
            ensure_device(),
            sv("playerId", player_key()),
            IF(EMPTY_TEXT(SPIN()), sv("category", T("Science")), sv("category", SPIN())),
            sv("roomCode", JOIN([one_letter(), one_letter(), one_letter(), one_letter()])),
            sv("joinMode", BOOL(False)),
            sv("qsReady", BOOL(True)),
            sv("busy", BOOL(False)),
            sv("mine", zero_row()),
            sv("board", LIST([gv("mine")])),
            TINY_STORE("roomCode", gv("roomCode")),
            TINY_STORE("category", gv("category")),
            TINY_STORE("roomPlay", T("")),
            TINY_STORE("roomHost", T("yes")),
            TINY_STORE("roomQuiz", EMPTY()),
            CLOUD_PUT(SUBTAG(gv("roomCode")), gv("category")),
            CLOUD_PUT(WHOTAG(gv("roomCode")), LIST([gv("playerId")])),
            CLOUD_PUT(SCORETAG(gv("roomCode"), gv("playerId")), gv("mine")),
            LABEL("lblCode", gv("roomCode")),
            LABEL("lblStatus", JOIN([
                T("Share code "), gv("roomCode"), T(" for "), gv("category"), T("."),
            ])),
            CALL("uploadQs", [], []),
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(True)),
            CALL("showLive", [], []),
        )),
        EVENT("Button", "btnJoin", "Click", IF(
            NOT(MCMP("EQ", TEXTLEN(UP(TRIM(TXT("txtCode")))), N(4))),
            ALERT(T("Enter the 4 letter room code.")),
            chain(
                ensure_device(),
                sv("playerId", player_key()),
                sv("roomCode", UP(TRIM(TXT("txtCode")))),
                sv("category", T("")),
                sv("joinMode", BOOL(True)),
                sv("qsReady", BOOL(False)),
                TINY_STORE("roomQuiz", EMPTY()),
                sv("busy", BOOL(True)),
                sv("phase", T("subject")),
                LABEL("lblStatus", T("Looking for that room...")),
                CLOUD_GET(SUBTAG(gv("roomCode")), T("")),
            ),
        )),
        EVENT("Button", "btnPlay", "Click", IF(
            EMPTY_TEXT(gv("roomCode")),
            ALERT(T("Create or join a room first.")),
            IF(
                EMPTY_TEXT(gv("category")),
                ALERT(T("Wait until the room subject loads.")),
                IF(
                    NOT(gv("qsReady")),
                    ALERT(T("Questions are still loading. Keep this screen open.")),
                    chain(
                        IF(CMP("EQUAL", TINY("roomHost", ""), T("yes")), CALL("uploadQs", [], [])),
                        TINY_STORE("roomCode", gv("roomCode")),
                        TINY_STORE("category", gv("category")),
                        TINY_STORE("roomPlay", T("yes")),
                        OPEN("Screen_Quiz"),
                    ),
                ),
            ),
        )),
        EVENT("Button", "btnLeave", "Click", chain(
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(False)),
            sv("roomCode", T("")),
            sv("phase", T("")),
            sv("busy", BOOL(False)),
            sv("dirty", BOOL(False)),
            sv("joinMode", BOOL(False)),
            sv("qsReady", BOOL(False)),
            sv("board", EMPTY()),
            TINY_STORE("roomCode", T("")),
            TINY_STORE("roomPlay", T("")),
            TINY_STORE("roomHost", T("")),
            TINY_STORE("roomQuiz", EMPTY()),
            LABEL("lblCode", T("----")),
            LABEL("lblStatus", T("You left the room.")),
            LABEL("lblWinner", T("Highest score appears here.")),
            SETP("ListView", "lstLive", "Elements", LIST([T("Waiting for players.")])),
        )),
        EVENT("Button", "btnBack", "Click", OPEN("Screen_Menu")),
    ])
    write_bky("Screen_Party", blocks)


def build_board():
    uid = Uid()
    write_scm("Screen_Board", "Leaderboard", [
        header(uid, "LEADERBOARD", "Highest scores first"),
        pad(uid, 8),
        listview("lstBoard", uid, 360),
        btn("btnBack", "BACK", uid, WHITE, VIOLET),
        pad(uid, 12),
        tiny(uid),
        notifier(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("sessionUser", T("")), ("scores", EMPTY()), ("copy", EMPTY()),
        ("ranked", EMPTY()), ("bestI", N(1)), ("bestP", N(0)), ("p", N(0)),
        ("n", N(0)), ("rank", N(0)), ("lines", EMPTY()),
    ])
    blocks.append(field_proc())
    blocks.append(pct_proc())
    blocks.append(PROC("rankScores", [], chain(
        sv("copy", EMPTY()),
        FOREACH("row", gv("scores"), ADDITEMS(gv("copy"), G("row"))),
        sv("ranked", EMPTY()),
        sv("n", LENGTH(gv("scores"))),
        FORRANGE("k", N(1), gv("n"), N(1), IF(
            MCMP("GT", LENGTH(gv("copy")), N(0)),
            chain(
                sv("bestI", N(1)),
                sv("bestP", CALLR("pct", ["rec"], [ITEM(gv("copy"), N(1))])),
                FORRANGE("j", N(2), LENGTH(gv("copy")), N(1), chain(
                    sv("p", CALLR("pct", ["rec"], [ITEM(gv("copy"), G("j"))])),
                    IF(MCMP("GT", gv("p"), gv("bestP")), chain(
                        sv("bestP", gv("p")),
                        sv("bestI", G("j")),
                    )),
                )),
                ADDITEMS(gv("ranked"), ITEM(gv("copy"), gv("bestI"))),
                REMOVEITEM(gv("copy"), gv("bestI")),
            ),
        )),
    )))
    blocks.append(PROC("showBoard", [], chain(
        CALL("rankScores", [], []),
        sv("lines", EMPTY()),
        sv("rank", N(0)),
        FOREACH("row", gv("ranked"), chain(
            sv("rank", ADD(gv("rank"), N(1))),
            ADDITEMS(gv("lines"), JOIN([
                gv("rank"), T(". "), F(G("row"), 2), T(" - "), F(G("row"), 3),
                T(" - "), F(G("row"), 4), T("/"), F(G("row"), 5),
                T(" ("), CALLR("pct", ["rec"], [G("row")]), T("%)"),
            ])),
        )),
        IF(
            MCMP("LT", LENGTH(gv("lines")), N(1)),
            SETP("ListView", "lstBoard", "Elements", LIST([T("No scores yet.")])),
            SETP("ListView", "lstBoard", "Elements", gv("lines")),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Board", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("scores", TINY_LIST("scores")),
        need_login(CALL("showBoard", [], [])),
    )))
    blocks.append(EVENT("Button", "btnBack", "Click", OPEN("Screen_Menu")))
    write_bky("Screen_Board", blocks)


def build_progress():
    uid = Uid()
    write_scm("Screen_Progress", "My Progress", [
        header(uid, "MY PROGRESS", "Your finished quizzes"),
        pad(uid, 8),
        label("lblSummary", "No quizzes yet.", uid, False, 15, DARK, "1"),
        listview("lstProgress", uid, 320),
        btn("btnBack", "BACK", uid, WHITE, VIOLET),
        pad(uid, 12),
        tiny(uid),
        notifier(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("sessionUser", T("")), ("sessionName", T("")), ("scores", EMPTY()),
        ("lines", EMPTY()), ("attempts", N(0)), ("best", N(0)), ("p", N(0)),
    ])
    blocks.append(field_proc())
    blocks.append(pct_proc())
    blocks.append(PROC("showProgress", [], chain(
        sv("lines", EMPTY()),
        sv("attempts", N(0)),
        sv("best", N(0)),
        FOREACH("row", gv("scores"), IF(
            CMP("EQUAL", F(G("row"), 1), gv("sessionUser")),
            chain(
                sv("attempts", ADD(gv("attempts"), N(1))),
                sv("p", CALLR("pct", ["rec"], [G("row")])),
                IF(MCMP("GT", gv("p"), gv("best")), sv("best", gv("p"))),
                ADDITEMS(gv("lines"), JOIN([
                    F(G("row"), 3), T(" - "), F(G("row"), 4), T("/"), F(G("row"), 5),
                    T(" ("), gv("p"), T("%)  "), F(G("row"), 6),
                ])),
            ),
        )),
        IF(
            MCMP("LT", gv("attempts"), N(1)),
            chain(
                LABEL("lblSummary", T("No quizzes yet. Finish a quiz to see your progress.")),
                SETP("ListView", "lstProgress", "Elements", LIST([T("No quizzes yet.")])),
            ),
            chain(
                LABEL("lblSummary", JOIN([
                    T("Attempts: "), gv("attempts"), T("    Best: "), gv("best"), T("%"),
                ])),
                SETP("ListView", "lstProgress", "Elements", gv("lines")),
            ),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Progress", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionName", TINY("sessionName", "")),
        sv("scores", TINY_LIST("scores")),
        need_login(chain(
            LABEL("lblWelcome", gv("sessionName")),
            CALL("showProgress", [], []),
        )),
    )))
    blocks.append(EVENT("Button", "btnBack", "Click", OPEN("Screen_Menu")))
    write_bky("Screen_Progress", blocks)


def build_manage():
    uid = Uid()
    write_scm("Screen_Manage", "Manage questions", [
        header(uid, "MANAGE QUESTIONS", "Teachers only"),
        pad(uid, 8),
        card("AiCard", uid, [
            pad(uid, 8),
            label("lblAsk", "Ask the AI", uid, True, 18, DARK, "1"),
            label("lblSubject", "Subject", uid, True, 13, DARK),
            spinner("spnSubject", ",".join(SUBJECTS), uid),
            label("lblCount", "How many", uid, True, 13, DARK),
            textbox("txtCount", "5", uid, numbers=True, text="5"),
            label("lblNote", "Ask the AI", uid, True, 13, DARK),
            textbox("txtNote", "Example: easy questions about plants for grade 6", uid, multi=True, height=70),
            btn("btnGenerate", "GENERATE WITH AI", uid, VIOLET),
            label("lblStatus", "Generating questions needs internet.", uid, False, 14, VIOLET, "1"),
            btn("btnAnswer", "ANSWER THIS SUBJECT", uid),
            pad(uid, 6),
        ]),
        pad(uid, 8),
        card("SetCard", uid, [
            pad(uid, 8),
            label("lblSet", "Quiz settings", uid, True, 16, DARK),
            textbox("txtModel", "Model", uid, text="gpt-4o-mini"),
            textbox("txtTimer", "Seconds per question", uid, numbers=True, text="20"),
            textbox("txtSize", "Questions per quiz", uid, numbers=True, text="5"),
            btn("btnSaveSettings", "SAVE SETTINGS", uid, PALE, DARK),
            pad(uid, 6),
        ]),
        pad(uid, 8),
        card("ManualCard", uid, [
            pad(uid, 8),
            label("lblManual", "Add or edit a question", uid, True, 16, DARK),
            textbox("txtQuestion", "Question", uid, multi=True, height=70),
            textbox("txtA", "Choice A", uid),
            textbox("txtB", "Choice B", uid),
            textbox("txtC", "Choice C", uid),
            textbox("txtD", "Choice D", uid),
            textbox("txtLetter", "Correct letter: A, B, C, or D", uid),
            btn("btnAdd", "ADD QUESTION", uid),
            btn("btnUpdate", "UPDATE QUESTION", uid, VIOLET),
            btn("btnDelete", "DELETE QUESTION", uid, WHITE, DARK),
            pad(uid, 6),
        ]),
        label("lblShown", "Questions", uid, False, 13, MUTED, "1"),
        listview("lstQuestions", uid, 220),
        btn("btnRefresh", "SHOW QUESTIONS", uid, PALE, DARK),
        btn("btnBack", "BACK", uid, WHITE, VIOLET),
        pad(uid, 16),
        tiny(uid),
        notifier(uid),
        web(uid),
    ])
    reset_ids()
    blocks = globals_of([
        ("questions", EMPTY()), ("sessionUser", T("")), ("sessionRole", T("")),
        ("apiKey", T("")), ("modelName", T("gpt-4o-mini")), ("timerSec", N(20)),
        ("quizSize", N(5)), ("shown", EMPTY()), ("shownRaw", EMPTY()),
        ("selectedRaw", T("")), ("count", N(5)), ("added", N(0)),
        ("parts", EMPTY()), ("letter", T("")), ("content", T("")),
        ("parsed", T("")), ("choices", EMPTY()), ("msg", T("")),
        ("busy", BOOL(False)), ("prompt", T("")), ("blob", T("")),
        ("lines", EMPTY()), ("foundAt", N(0)), ("newRec", T("")), ("oldRec", T("")),
        ("err", T("")), ("qlist", EMPTY()), ("qtext", T("")), ("ca", T("")),
        ("cb", T("")), ("cc", T("")), ("cd", T("")), ("letterRaw", T("")),
        ("cats", EMPTY()), ("seen", BOOL(False)), ("keep", T("")),
    ])
    blocks.append(field_proc())
    blocks.append(FUN("esc", ["rec"], REPLACE(
        REPLACE(
            REPLACE(
                REPLACE(GP("rec"), T("\\"), T("\\\\")),
                T('"'),
                T('\\"'),
            ),
            NEWLINE(),
            T(" "),
        ),
        CR(),
        T(" "),
    )))
    blocks.append(PROC("fillSubjects", [], chain(
        sv("cats", LIST([T(name) for name in SUBJECTS])),
        FOREACH("q", gv("questions"), chain(
            sv("seen", BOOL(False)),
            FOREACH("c", gv("cats"), IF(
                CMP("EQUAL", UP(G("c")), UP(F(G("q"), 1))),
                sv("seen", BOOL(True)),
            )),
            IF(
                AND(NOT(gv("seen")), NOT(EMPTY_TEXT(F(G("q"), 1)))),
                ADDITEMS(gv("cats"), F(G("q"), 1)),
            ),
        )),
        SETP("Spinner", "spnSubject", "Elements", gv("cats")),
    )))
    blocks.append(PROC("refresh", [], chain(
        sv("shown", EMPTY()),
        sv("shownRaw", EMPTY()),
        FOREACH("q", gv("questions"), IF(
            CMP("EQUAL", UP(F(G("q"), 1)), UP(CLEAN(SPIN()))),
            chain(
                ADDITEMS(gv("shownRaw"), G("q")),
                ADDITEMS(gv("shown"), JOIN([F(G("q"), 1), T(" - "), F(G("q"), 2)])),
            ),
        )),
        SETP("ListView", "lstQuestions", "Elements", gv("shown")),
        LABEL("lblShown", JOIN([T("Showing "), LENGTH(gv("shown")), T(" "), CLEAN(SPIN()), T(" questions")])),
    )))
    blocks.append(PROC("clearForm", [], chain(
        SETP("TextBox", "txtQuestion", "Text", T("")),
        SETP("TextBox", "txtA", "Text", T("")),
        SETP("TextBox", "txtB", "Text", T("")),
        SETP("TextBox", "txtC", "Text", T("")),
        SETP("TextBox", "txtD", "Text", T("")),
        SETP("TextBox", "txtLetter", "Text", T("")),
    )))
    blocks.append(PROC("makeRec", [], chain(
        sv("newRec", T("")),
        sv("letter", UP(TRIM(TXT("txtLetter")))),
        IF(
            EMPTY_TEXT(CLEAN(SPIN())),
            ALERT(T("Choose a subject.")),
            IF(
                ANY_EMPTY([
                    CLEAN(TXT("txtQuestion")), CLEAN(TXT("txtA")),
                    CLEAN(TXT("txtB")), CLEAN(TXT("txtC")), CLEAN(TXT("txtD")),
                ]),
                ALERT(T("Fill in the question and all four choices.")),
                IF(
                    NOT(IS_ABCD()),
                    ALERT(T("The correct answer must be A, B, C, or D.")),
                    sv("newRec", JOIN([
                        CLEAN(SPIN()), T("^"), CLEAN(TXT("txtQuestion")), T("^"),
                        CLEAN(TXT("txtA")), T("^"), CLEAN(TXT("txtB")), T("^"),
                        CLEAN(TXT("txtC")), T("^"), CLEAN(TXT("txtD")), T("^"), gv("letter"),
                    ])),
                ),
            ),
        ),
    )))
    blocks.append(PROC("findSelected", [], chain(
        sv("foundAt", N(0)),
        FORRANGE("i", N(1), LENGTH(gv("questions")), N(1), IF(
            AND(MCMP("EQ", gv("foundAt"), N(0)), CMP("EQUAL", ITEM(gv("questions"), G("i")), gv("oldRec"))),
            sv("foundAt", G("i")),
        )),
    )))
    blocks.append(PROC("keepOne", [], IF(
        AND(
            AND(NOT(EMPTY_TEXT(gv("qtext"))), NOT(EMPTY_TEXT(gv("ca")))),
            AND(
                AND(NOT(EMPTY_TEXT(gv("cb"))), NOT(EMPTY_TEXT(gv("cc")))),
                AND(NOT(EMPTY_TEXT(gv("cd"))), IS_ABCD()),
            ),
        ),
        chain(
            ADDITEMS(gv("questions"), JOIN([
                CLEAN(SPIN()), T("^"), CLEAN(gv("qtext")), T("^"),
                CLEAN(gv("ca")), T("^"), CLEAN(gv("cb")), T("^"),
                CLEAN(gv("cc")), T("^"), CLEAN(gv("cd")), T("^"), gv("letter"),
            ])),
            sv("added", ADD(gv("added"), N(1))),
        ),
    )))
    blocks.append(PROC("readLetter", [], chain(
        sv("letter", UP(TRIM(gv("letterRaw")))),
        IF(
            AND(NOT(IS_ABCD()), MCMP("LTE", TEXTLEN(gv("letter")), N(2))),
            IF(MCMP("GT", TEXTLEN(gv("letter")), N(0)), sv("letter", SEG(gv("letter"), N(1), N(1)))),
        ),
    )))
    blocks.append(PROC("importJson", ["rec"], chain(
        sv("blob", REPLACE(GP("rec"), T("```json"), T(""))),
        sv("blob", REPLACE(gv("blob"), T("```"), T(""))),
        sv("parsed", METHOD("Web", "Web1", "JsonTextDecodeWithDictionaries", [TRIM(gv("blob"))])),
        sv("qlist", LOOKUP(T("questions"), gv("parsed"), EMPTY())),
        FOREACH("item", gv("qlist"), chain(
            sv("qtext", LOOKUP(T("q"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("qtext")), sv("qtext", LOOKUP(T("question"), G("item"), T("")))),
            sv("ca", LOOKUP(T("a"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("ca")), sv("ca", LOOKUP(T("A"), G("item"), T("")))),
            sv("cb", LOOKUP(T("b"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("cb")), sv("cb", LOOKUP(T("B"), G("item"), T("")))),
            sv("cc", LOOKUP(T("c"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("cc")), sv("cc", LOOKUP(T("C"), G("item"), T("")))),
            sv("cd", LOOKUP(T("d"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("cd")), sv("cd", LOOKUP(T("D"), G("item"), T("")))),
            sv("letterRaw", LOOKUP(T("answer"), G("item"), T(""))),
            IF(EMPTY_TEXT(gv("letterRaw")), sv("letterRaw", LOOKUP(T("correct"), G("item"), T("")))),
            CALL("readLetter", [], []),
            CALL("keepOne", [], []),
        )),
    )))
    blocks.append(PROC("importPlain", ["rec"], chain(
        sv("blob", REPLACE(GP("rec"), NEWLINE(), T("||"))),
        sv("blob", REPLACE(gv("blob"), CR(), T(""))),
        sv("lines", SPLIT(gv("blob"), T("||"))),
        FOREACH("line", gv("lines"), chain(
            sv("parts", SPLIT(TRIM(G("line")), T("^"))),
            IF(MCMP("GTE", LENGTH(gv("parts")), N(6)), chain(
                sv("qtext", ITEM(gv("parts"), N(1))),
                sv("ca", ITEM(gv("parts"), N(2))),
                sv("cb", ITEM(gv("parts"), N(3))),
                sv("cc", ITEM(gv("parts"), N(4))),
                sv("cd", ITEM(gv("parts"), N(5))),
                sv("letterRaw", ITEM(gv("parts"), N(6))),
                IF(MCMP("GTE", LENGTH(gv("parts")), N(7)), chain(
                    sv("qtext", ITEM(gv("parts"), N(2))),
                    sv("ca", ITEM(gv("parts"), N(3))),
                    sv("cb", ITEM(gv("parts"), N(4))),
                    sv("cc", ITEM(gv("parts"), N(5))),
                    sv("cd", ITEM(gv("parts"), N(6))),
                    sv("letterRaw", ITEM(gv("parts"), N(7))),
                )),
                CALL("readLetter", [], []),
                CALL("keepOne", [], []),
            )),
        )),
    )))
    blocks.append(PROC("importLines", ["rec"], chain(
        sv("added", N(0)),
        IF(
            CONTAINS(GP("rec"), T("questions")),
            CALL("importJson", ["rec"], [GP("rec")]),
            CALL("importPlain", ["rec"], [GP("rec")]),
        ),
        IF(
            AND(MCMP("LT", gv("added"), N(1)), NOT(CONTAINS(GP("rec"), T("questions")))),
            CALL("importPlain", ["rec"], [GP("rec")]),
        ),
        TINY_STORE("questions", gv("questions")),
        sv("keep", CLEAN(SPIN())),
        CALL("fillSubjects", [], []),
        IF(NOT(EMPTY_TEXT(gv("keep"))), SETP("Spinner", "spnSubject", "Selection", gv("keep"))),
        CALL("refresh", [], []),
        IF(
            MCMP("GT", gv("added"), N(0)),
            chain(
                TINY_STORE("category", gv("keep")),
                TINY_STORE("freshCount", gv("added")),
                LABEL("lblStatus", JOIN([
                    T("Saved "), gv("added"), T(" questions under "), gv("keep"),
                    T(". Tap ANSWER THIS SUBJECT."),
                ])),
                ALERT(JOIN([
                    T("Saved under "), gv("keep"), T(". Tap ANSWER THIS SUBJECT to answer them."),
                ])),
            ),
            LABEL("lblStatus", T("The AI did not return multiple-choice questions. Try again.")),
        ),
    )))
    blocks.append(PROC("askAI", [], IF(
        gv("busy"),
        ALERT(T("Please wait. The AI is still writing questions.")),
        IF(
            EMPTY_TEXT(CLEAN(SPIN())),
            ALERT(T("Choose a subject.")),
            chain(
                sv("apiKey", T(OPENAI_KEY)),
                sv("busy", BOOL(True)),
                SETP("Button", "btnGenerate", "Enabled", BOOL(False)),
                IF(EMPTY_TEXT(TXT("txtCount")), sv("count", N(5)), sv("count", NUMTXT(TXT("txtCount")))),
                IF(MCMP("LT", gv("count"), N(1)), sv("count", N(1))),
                IF(MCMP("GT", gv("count"), N(15)), sv("count", N(15))),
                sv("modelName", TRIM(TXT("txtModel"))),
                IF(EMPTY_TEXT(gv("modelName")), sv("modelName", T("gpt-4o-mini"))),
                TINY_STORE("modelName", gv("modelName")),
                sv("prompt", JOIN([
                    T("Subject: "), CLEAN(SPIN()),
                    T(". Make "), gv("count"),
                    T(" multiple-choice questions for this subject. Each question needs 4 choices and the correct answer letter. Teacher request: "),
                    CLEAN(TXT("txtNote")),
                    T(". Turn that request into multiple-choice questions. Include the answer."),
                ])),
                LABEL("lblStatus", JOIN([T("Writing "), CLEAN(SPIN()), T(" multiple-choice questions...")])),
                SETP("Web", "Web1", "Url", T("https://api.openai.com/v1/chat/completions")),
                SETP("Web", "Web1", "RequestHeaders", LIST([
                    LIST([T("Authorization"), JOIN([T("Bearer "), gv("apiKey")])]),
                    LIST([T("Content-Type"), T("application/json")]),
                ])),
                METHOD("Web", "Web1", "PostText", [JOIN([
                    T('{"model":"'), CALLR("esc", ["rec"], [gv("modelName")]),
                    T('","messages":[{"role":"system","content":"'),
                    CALLR("esc", ["rec"], [T(SYSTEM_PROMPT)]),
                    T('"},{"role":"user","content":"'),
                    CALLR("esc", ["rec"], [gv("prompt")]),
                    T('"}]}'),
                ])]),
            ),
        ),
    )))
    blocks.append(PROC("saveSettings", [], chain(
        IF(EMPTY_TEXT(TXT("txtTimer")), sv("timerSec", N(20)), sv("timerSec", NUMTXT(TXT("txtTimer")))),
        IF(MCMP("LT", gv("timerSec"), N(5)), sv("timerSec", N(5))),
        IF(MCMP("GT", gv("timerSec"), N(120)), sv("timerSec", N(120))),
        IF(EMPTY_TEXT(TXT("txtSize")), sv("quizSize", N(5)), sv("quizSize", NUMTXT(TXT("txtSize")))),
        IF(MCMP("LT", gv("quizSize"), N(1)), sv("quizSize", N(1))),
        IF(MCMP("GT", gv("quizSize"), N(20)), sv("quizSize", N(20))),
        sv("modelName", TRIM(TXT("txtModel"))),
        IF(EMPTY_TEXT(gv("modelName")), sv("modelName", T("gpt-4o-mini"))),
        TINY_STORE("timerSec", gv("timerSec")),
        TINY_STORE("quizSize", gv("quizSize")),
        TINY_STORE("modelName", gv("modelName")),
        ALERT(T("Settings saved.")),
    )))
    blocks.append(EVENT("Form", "Screen_Manage", "Initialize", chain(
        sv("sessionUser", TINY("sessionUser", "")),
        sv("sessionRole", TINY("sessionRole", "")),
        sv("questions", TINY_LIST("questions")),
        sv("apiKey", T(OPENAI_KEY)),
        sv("modelName", TINY("modelName", "gpt-4o-mini")),
        sv("timerSec", NUMTXT(TINY_NUM("timerSec", 20))),
        sv("quizSize", NUMTXT(TINY_NUM("quizSize", 5))),
        sv("busy", BOOL(False)),
        need_login(IF(
            NOT(CMP("EQUAL", gv("sessionRole"), T("teacher"))),
            chain(ALERT(T("Only a teacher can manage questions.")), OPEN("Screen_Menu")),
            chain(
                SETP("TextBox", "txtModel", "Text", gv("modelName")),
                SETP("TextBox", "txtTimer", "Text", JOIN([T(""), gv("timerSec")])),
                SETP("TextBox", "txtSize", "Text", JOIN([T(""), gv("quizSize")])),
                sv("keep", TINY("category", "")),
                CALL("fillSubjects", [], []),
                IF(
                    EMPTY_TEXT(gv("keep")),
                    SETP("Spinner", "spnSubject", "Selection", T("Science")),
                    SETP("Spinner", "spnSubject", "Selection", gv("keep")),
                ),
                LABEL("lblStatus", T("Pick a subject, generate, then tap ANSWER THIS SUBJECT.")),
                CALL("refresh", [], []),
            ),
        )),
    )))
    blocks.append(EVENT("Web", "Web1", "GotText", chain(
        sv("busy", BOOL(False)),
        SETP("Button", "btnGenerate", "Enabled", BOOL(True)),
        IF(
            MCMP("EQ", G("responseCode"), N(200)),
            chain(
                sv("parsed", METHOD("Web", "Web1", "JsonTextDecodeWithDictionaries", [G("responseContent")])),
                sv("choices", LOOKUP(T("choices"), gv("parsed"), EMPTY())),
                IF(
                    MCMP("GT", LENGTH(gv("choices")), N(0)),
                    chain(
                        sv("msg", LOOKUP(T("message"), ITEM(gv("choices"), N(1)), T(""))),
                        sv("content", LOOKUP(T("content"), gv("msg"), T(""))),
                        IF(
                            EMPTY_TEXT(gv("content")),
                            LABEL("lblStatus", T("The AI returned an empty answer.")),
                            CALL("importLines", ["rec"], [gv("content")]),
                        ),
                    ),
                    LABEL("lblStatus", T("The AI returned no questions.")),
                ),
            ),
            chain(
                IF(
                    MCMP("GTE", TEXTLEN(G("responseContent")), N(180)),
                    sv("err", SEG(G("responseContent"), N(1), N(180))),
                    sv("err", G("responseContent")),
                ),
                LABEL("lblStatus", JOIN([T("Error "), G("responseCode"), T(" "), gv("err")])),
            ),
        ),
    )))
    blocks.append(EVENT("Form", "Screen_Manage", "ErrorOccurred", chain(
        sv("busy", BOOL(False)),
        SETP("Button", "btnGenerate", "Enabled", BOOL(True)),
        LABEL("lblStatus", JOIN([T("Could not reach the AI. "), G("message")])),
    )))
    blocks.extend([
        EVENT("Spinner", "spnSubject", "AfterSelecting", CALL("refresh", [], [])),
        EVENT("Button", "btnGenerate", "Click", CALL("askAI", [], [])),
        EVENT("Button", "btnAnswer", "Click", IF(
            EMPTY_TEXT(CLEAN(SPIN())),
            ALERT(T("Choose a subject.")),
            chain(
                TINY_STORE("category", CLEAN(SPIN())),
                OPEN("Screen_Quiz"),
            ),
        )),
        EVENT("Button", "btnSaveSettings", "Click", CALL("saveSettings", [], [])),
        EVENT("Button", "btnRefresh", "Click", CALL("refresh", [], [])),
        EVENT("ListView", "lstQuestions", "AfterPicking", IF(
            MCMP("GT", GETP("ListView", "lstQuestions", "SelectionIndex"), N(0)),
            chain(
                sv("selectedRaw", ITEM(gv("shownRaw"), GETP("ListView", "lstQuestions", "SelectionIndex"))),
                sv("parts", SPLIT(gv("selectedRaw"), T("^"))),
                SETP("Spinner", "spnSubject", "Selection", ITEM(gv("parts"), N(1))),
                SETP("TextBox", "txtQuestion", "Text", ITEM(gv("parts"), N(2))),
                SETP("TextBox", "txtA", "Text", ITEM(gv("parts"), N(3))),
                SETP("TextBox", "txtB", "Text", ITEM(gv("parts"), N(4))),
                SETP("TextBox", "txtC", "Text", ITEM(gv("parts"), N(5))),
                SETP("TextBox", "txtD", "Text", ITEM(gv("parts"), N(6))),
                SETP("TextBox", "txtLetter", "Text", ITEM(gv("parts"), N(7))),
            ),
        )),
        EVENT("Button", "btnAdd", "Click", chain(
            CALL("makeRec", [], []),
            IF(NOT(EMPTY_TEXT(gv("newRec"))), chain(
                ADDITEMS(gv("questions"), gv("newRec")),
                TINY_STORE("questions", gv("questions")),
                CALL("refresh", [], []),
                CALL("clearForm", [], []),
                ALERT(T("Question saved.")),
            )),
        )),
        EVENT("Button", "btnUpdate", "Click", IF(
            EMPTY_TEXT(gv("selectedRaw")),
            ALERT(T("Tap a question in the list first.")),
            chain(
                sv("oldRec", gv("selectedRaw")),
                CALL("makeRec", [], []),
                IF(NOT(EMPTY_TEXT(gv("newRec"))), chain(
                    CALL("findSelected", [], []),
                    IF(
                        MCMP("GT", gv("foundAt"), N(0)),
                        chain(
                            REPLACEITEM(gv("questions"), gv("foundAt"), gv("newRec")),
                            sv("selectedRaw", gv("newRec")),
                            TINY_STORE("questions", gv("questions")),
                            CALL("refresh", [], []),
                            ALERT(T("Question updated.")),
                        ),
                        ALERT(T("That question is no longer in the list.")),
                    ),
                )),
            ),
        )),
        EVENT("Button", "btnDelete", "Click", IF(
            EMPTY_TEXT(gv("selectedRaw")),
            ALERT(T("Tap a question in the list first.")),
            chain(
                sv("oldRec", gv("selectedRaw")),
                CALL("findSelected", [], []),
                IF(
                    MCMP("GT", gv("foundAt"), N(0)),
                    chain(
                        REMOVEITEM(gv("questions"), gv("foundAt")),
                        sv("selectedRaw", T("")),
                        TINY_STORE("questions", gv("questions")),
                        CALL("refresh", [], []),
                        CALL("clearForm", [], []),
                        ALERT(T("Question deleted.")),
                    ),
                    ALERT(T("That question is no longer in the list.")),
                ),
            ),
        )),
        EVENT("Button", "btnBack", "Click", CLOSE()),
    ])
    write_bky("Screen_Manage", blocks)


EXPECTED = {
    "Screen1", "Screen_Register", "Screen_Menu", "Screen_Quiz", "Screen_Result",
    "Screen_Board", "Screen_Party", "Screen_Progress", "Screen_Manage",
}

METHOD_ARGS = {
    ("TinyDB", "GetValue"): 2,
    ("TinyDB", "StoreValue"): 2,
    ("Notifier", "ShowAlert"): 1,
    ("Web", "PostText"): 1,
    ("Web", "JsonTextDecodeWithDictionaries"): 1,
    ("Clock", "Now"): 0,
    ("Clock", "FormatDate"): 2,
    ("TinyDB", "ClearAll"): 0,
    ("CloudDB", "GetValue"): 2,
    ("CloudDB", "StoreValue"): 2,
    ("CloudDB", "AppendValueToList"): 2,
}


def check_questions():
    for text in SAMPLE_QUESTIONS:
        if "^" in text or not text.strip():
            raise SystemExit("bad sample question: %s" % text)


def _names(components, found):
    for comp in components:
        found.add(comp["$Name"])
        _names(comp.get("$Components", []), found)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _check_lengths(stem, components):
    for comp in components:
        for key in ("Width", "Height"):
            if key in comp and not re.fullmatch(r"-?\d+", str(comp[key])):
                raise SystemExit("%s %s %s is not a number: %s" % (stem, comp["$Name"], key, comp[key]))
        _check_lengths(stem, comp.get("$Components", []))


def _check_methods(stem, bky):
    root = ET.fromstring(bky)
    for block in root.iter():
        if _local(block.tag) != "block" or block.get("type") != "component_method":
            continue
        mutation = next(child for child in block if _local(child.tag) == "mutation")
        ctype = mutation.get("component_type")
        method = mutation.get("method_name")
        if (ctype, method) not in METHOD_ARGS:
            raise SystemExit("%s unknown method %s.%s" % (stem, ctype, method))
        args = [
            child for child in block
            if _local(child.tag) == "value" and (child.get("name") or "").startswith("ARG")
        ]
        expect = METHOD_ARGS[(ctype, method)]
        if len(args) != expect:
            raise SystemExit("%s %s.%s has %d args, expected %d" % (stem, ctype, method, len(args), expect))


def _check_next(stem, bky):
    root = ET.fromstring(bky)
    for block in root.iter():
        if _local(block.tag) != "block":
            continue
        nexts = [child for child in block if _local(child.tag) == "next"]
        if len(nexts) > 1:
            raise SystemExit("%s block %s has two next connections" % (stem, block.get("id")))


def validate():
    screens = sorted(p.stem for p in SRC.glob("*.scm"))
    missing = EXPECTED - set(screens)
    if missing:
        raise SystemExit("Missing screens: %s" % ", ".join(sorted(missing)))
    for stem in screens:
        scm_text = (SRC / ("%s.scm" % stem)).read_text(encoding="utf-8")
        raw = scm_text.split("$JSON", 1)[1].rsplit("|#", 1)[0].strip()
        doc = json.loads(raw)
        props = doc["Properties"]
        if props["$Name"] != stem:
            raise SystemExit("%s name mismatch" % stem)
        found = {stem}
        _names(props["$Components"], found)
        bky = (SRC / ("%s.bky" % stem)).read_text(encoding="utf-8")
        ET.fromstring(bky)
        ids = re.findall(r'\sid="([^"]+)"', bky)
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise SystemExit("%s duplicate block ids: %s" % (stem, ", ".join(sorted(dupes)[:8])))
        for inst in re.findall(r'instance_name="([^"]+)"', bky):
            if inst not in found:
                raise SystemExit("%s missing component %s" % (stem, inst))
        defs = re.findall(
            r'<block type="procedures_def(?:noreturn|return)" id="[^"]*"><mutation[^>]*>.*?</mutation><field name="NAME">([^<]+)</field>',
            bky,
        )
        calls = re.findall(r'<mutation name="([^"]+)"', bky)
        undefined = sorted(set(calls) - set(defs))
        if undefined:
            raise SystemExit("%s calls missing procedures: %s" % (stem, ", ".join(undefined)))
        for screen in re.findall(r'<block type="controls_openAnotherScreen".*?<field name="TEXT">([^<]+)</field>', bky, re.S):
            if screen not in EXPECTED:
                raise SystemExit("%s opens unknown screen %s" % (stem, screen))
        _check_lengths(stem, props["$Components"])
        _check_methods(stem, bky)
        _check_next(stem, bky)


def copy_media():
    ASSETS.mkdir(parents=True, exist_ok=True)
    DESIGNS.mkdir(parents=True, exist_ok=True)
    needed = [
        "quizbee_icon.jpg", "quizbee_logo.jpg", "quizbee_login.jpg",
        "quizbee_menu.jpg", "quizbee_quiz.jpg", "quizbee_result.jpg", "quizbee_admin.jpg",
    ]
    for name in needed:
        src = MEDIA / name
        if not src.exists():
            raise SystemExit("missing design %s" % src)
        shutil.copyfile(src, DESIGNS / name)
    shutil.copyfile(MEDIA / "quizbee_icon.jpg", ASSETS / "quizbee_icon.jpg")
    shutil.copyfile(MEDIA / "quizbee_logo.jpg", ASSETS / "quizbee_logo.jpg")


def write_properties():
    YAP.mkdir(parents=True, exist_ok=True)
    (YAP / "project.properties").write_text(
        "\n".join([
            "main=appinventor.ai_liceria.QuizBee.Screen1",
            "name=QuizBee",
            "assets=../assets",
            "source=../src",
            "build=../build",
            "versioncode=1",
            "versionname=1.0",
            "useslocation=False",
            "aname=Quiz Bee",
            "sizing=Responsive",
            "showlistsasjson=True",
            "actionbar=True",
            "theme=AppTheme.Light.DarkActionBar",
            "color.primary=#3428BA",
            "color.primary.dark=#240960",
            "color.accent=#795AC6",
            "",
        ]),
        encoding="utf-8",
    )


def package_aia():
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
    check_questions()
    SRC.mkdir(parents=True, exist_ok=True)
    copy_media()
    write_properties()
    build_login()
    build_register()
    build_menu()
    build_quiz()
    build_result()
    build_party()
    build_board()
    build_progress()
    build_manage()
    validate()
    size = package_aia()
    print("Created %s (%s bytes)" % (OUT_AIA, size))


if __name__ == "__main__":
    main()
