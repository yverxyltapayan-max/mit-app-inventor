# -*- coding: utf-8 -*-
"""Generate the offline Text & Speech MIT App Inventor project and package TextSpeech.aia.

Speech uses the phone's TextToSpeech and SpeechRecognizer components.
There is no Web component and no API key.
"""
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "appinventor" / "ai_textspeech" / "TextSpeech"
ASSETS = ROOT / "assets"
YAP = ROOT / "youngandroidproject"
OUT_AIA = ROOT.parent / "TextSpeech.aia"

AUTH = (
    "// This source code form is made available by MIT, under the Creative Commons "
    "Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 "
    "license can be found here: https://creativecommons.org/licenses/by-sa/3.0/"
)

BLUE = "&HFF1D4E89"
BLUE_DARK = "&HFF163A66"
BG = "&HFFF4F7FB"
WHITE = "&HFFFFFFFF"
MUTED = "&HFF5C6B7A"
TEXT = "&HFF1A2433"
SOFT = "&HFFD6E4F5"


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


def T(s):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return '<block type="text" id="%s"><field name="TEXT">%s</field></block>' % (xid(), s)


def N(n):
    return '<block type="math_number" id="%s"><field name="NUM">%s</field></block>' % (xid(), n)


def gv(name):
    return (
        '<block type="lexical_variable_get" id="%s"><mutation></mutation>'
        '<field name="VAR">global %s</field></block>' % (xid(), name)
    )


def GP(name):
    return (
        '<block type="lexical_variable_get" id="%s"><mutation><eventparam name="%s"></eventparam></mutation>'
        '<field name="VAR">%s</field></block>' % (xid(), name, name)
    )


def sv(name, value):
    return (
        '<block type="lexical_variable_set" id="%s"><mutation></mutation>'
        '<field name="VAR">global %s</field><value name="VALUE">%s</value></block>'
        % (xid(), name, value)
    )


def chain(*stmts):
    stmts = [s for s in stmts if s]
    if not stmts:
        raise ValueError("empty chain")
    acc = stmts[-1]
    for s in reversed(stmts[:-1]):
        idx = s.rfind("</block>")
        if idx < 0:
            raise ValueError("chain item is not a block")
        acc = s[:idx] + "<next>" + acc + "</next></block>"
    return acc


def IF(cond, do, els=None):
    bits = []
    if els:
        bits.append('<mutation else="1"></mutation>')
    bits.append('<value name="IF0">%s</value><statement name="DO0">%s</statement>' % (cond, do))
    if els:
        bits.append('<statement name="ELSE">%s</statement>' % els)
    return '<block type="controls_if" id="%s">%s</block>' % (xid(), "".join(bits))


def PROC(name, body):
    return (
        '<block type="procedures_defnoreturn" id="%s"><mutation></mutation>'
        '<field name="NAME">%s</field><statement name="STACK">%s</statement></block>'
        % (xid(), name, body)
    )


def CALL(name):
    return (
        '<block type="procedures_callnoreturn" id="%s"><mutation name="%s"></mutation></block>'
        % (xid(), name)
    )


def JOIN(parts):
    vals = "".join('<value name="ADD%d">%s</value>' % (i, p) for i, p in enumerate(parts))
    return '<block type="text_join" id="%s"><mutation items="%d"></mutation>%s</block>' % (
        xid(), len(parts), vals
    )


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


def EVENT(ctype, inst, ev, body, args=None):
    argmut = "".join('<arg name="%s"></arg>' % a for a in (args or []))
    return (
        '<block type="component_event" id="%s" inline="false"><mutation component_type="%s" '
        'is_generic="false" instance_name="%s" event_name="%s">%s</mutation>'
        '<field name="COMPONENT_SELECTOR" id="%s" decomposable="false">%s</field>'
        '<statement name="DO">%s</statement></block>'
        % (xid(), ctype, inst, ev, argmut, xid(), inst, body)
    )


def GLOBAL(name, value):
    return (
        '<block type="global_declaration" id="%s"><field name="NAME">%s</field>'
        '<value name="VALUE">%s</value></block>' % (xid(), name, value)
    )


def EMPTY_TEXT(v):
    return '<block type="text_isEmpty" id="%s"><value name="VALUE">%s</value></block>' % (xid(), v)


def MCMP(op, a, b):
    return (
        '<block type="math_compare" id="%s"><field name="OP">%s</field>'
        '<value name="A">%s</value><value name="B">%s</value></block>' % (xid(), op, a, b)
    )


def SUB(a, b):
    return '<block type="math_subtract" id="%s"><value name="A">%s</value><value name="B">%s</value></block>' % (
        xid(), a, b
    )


def ADD(a, b):
    return (
        '<block type="math_add" id="%s"><mutation items="2"></mutation>'
        '<value name="NUM0">%s</value><value name="NUM1">%s</value></block>' % (xid(), a, b)
    )


def LABEL(inst, value):
    return SETP("Label", inst, "Text", value)


def TXT(inst):
    return GETP("TextBox", inst, "Text")


class Uid:
    def __init__(self):
        self.n = 0
        self.pads = 0

    def __call__(self):
        self.n -= 1
        return str(self.n)

    def pad_name(self):
        self.pads += 1
        return "pad%d" % self.pads


def pad(uid, h=10):
    return {
        "$Name": uid.pad_name(), "$Type": "Label", "$Version": "6",
        "Height": str(h), "Text": "", "Uuid": uid(),
    }


def label(name, text, uid, bold=False, size=14, color=TEXT, align="0"):
    d = {
        "$Name": name, "$Type": "Label", "$Version": "6", "FontSize": str(size),
        "Text": text, "TextColor": color, "Width": "-2", "Uuid": uid(),
    }
    if bold:
        d["FontBold"] = "True"
    if align != "0":
        d["TextAlignment"] = align
    return d


def btn(name, text, uid, bg=BLUE, fg=WHITE, size=15, width="-2"):
    return {
        "$Name": name, "$Type": "Button", "$Version": "8", "BackgroundColor": bg,
        "FontBold": "True", "FontSize": str(size), "Shape": "1", "Text": text,
        "TextColor": fg, "Width": width, "Uuid": uid(),
    }


def harr(name, uid, kids):
    return {
        "$Name": name, "$Type": "HorizontalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "Width": "-2", "Uuid": uid(), "$Components": kids,
    }


def write_properties():
    YAP.mkdir(parents=True, exist_ok=True)
    (YAP / "project.properties").write_text(
        "\n".join([
            "main=appinventor.ai_textspeech.TextSpeech.Screen1",
            "name=TextSpeech",
            "assets=../assets",
            "source=../src",
            "build=../build",
            "versioncode=1",
            "versionname=1.0",
            "useslocation=False",
            "aname=Text and Speech",
            "sizing=Responsive",
            "showlistsasjson=True",
            "actionbar=True",
            "theme=AppTheme.Light.DarkActionBar",
            "color.primary=#1D4E89",
            "color.primary.dark=#163A66",
            "color.accent=#1D4E89",
            "",
        ]),
        encoding="utf-8",
        newline="\n",
    )


def screen_components():
    uid = Uid()
    return [
        {
            "$Name": "Header", "$Type": "VerticalArrangement", "$Version": "4",
            "AlignHorizontal": "3", "BackgroundColor": BLUE, "Width": "-2",
            "Uuid": uid(), "$Components": [
                pad(uid, 22),
                label("lblTitle", "TEXT & SPEECH APP", uid, True, 26, WHITE, "1"),
                pad(uid, 14),
            ],
        },
        pad(uid, 16),
        label("lblInstruction", "Enter or speak your text:", uid, False, 15, MUTED, "1"),
        pad(uid, 8),
        {
            "$Name": "txtText", "$Type": "TextBox", "$Version": "15",
            "BackgroundColor": WHITE, "FontSize": "16", "Height": "120",
            "Hint": "Type here", "MultiLine": "True",
            "Text": "Hello, welcome to my app.", "TextColor": TEXT,
            "Width": "-2", "Uuid": uid(),
        },
        pad(uid, 12),
        btn("btnSpeak", "SPEAK", uid),
        pad(uid, 8),
        btn("btnRecognize", "SPEECH RECOGNIZER", uid, SOFT, BLUE_DARK),
        pad(uid, 8),
        btn("btnClear", "CLEAR", uid, WHITE, MUTED),
        pad(uid, 8),
        # 48% of the screen is stored as -1048, not the text "48%".
        # The designer parses every width with Integer.parseInt while laying
        # out the phone. A percent sign throws, and that locks the browser.
        harr("RowRate", uid, [
            btn("btnSlower", "SLOWER", uid, SOFT, BLUE_DARK, 14, "-1048"),
            btn("btnFaster", "FASTER", uid, SOFT, BLUE_DARK, 14, "-1048"),
        ]),
        pad(uid, 8),
        harr("RowPitch", uid, [
            btn("btnLowerPitch", "LOWER", uid, SOFT, BLUE_DARK, 14, "-1048"),
            btn("btnHigherPitch", "HIGHER", uid, SOFT, BLUE_DARK, 14, "-1048"),
        ]),
        pad(uid, 12),
        label("lblStatus", "Speed 1.0    Pitch 1.0", uid, False, 14, BLUE, "1"),
        pad(uid, 16),
        {
            "$Name": "TextToSpeech1", "$Type": "TextToSpeech", "$Version": "6",
            "Pitch": "1.0", "SpeechRate": "1.0", "Uuid": uid(),
        },
        {
            "$Name": "SpeechRecognizer1", "$Type": "SpeechRecognizer", "$Version": "4",
            "UseLegacy": "True", "Uuid": uid(),
        },
    ]


def nudge(name, prop, low_op, limit, step_op, step):
    """Move rate or pitch by one step, then apply it, staying inside 0.5 to 2."""
    changed = sv(name, step_op(gv(name), N(step)))
    return chain(
        IF(MCMP(low_op, gv(name), N(limit)), changed),
        SETP("TextToSpeech", "TextToSpeech1", prop, gv(name)),
        CALL("showVoice"),
    )


def screen_blocks():
    ID.reset()
    show = PROC("showVoice", LABEL("lblStatus", JOIN([
        T("Speed "), gv("rate"), T("    Pitch "), gv("pitch"),
    ])))
    blocks = [
        GLOBAL("rate", N("1")),
        GLOBAL("pitch", N("1")),
        show,
        EVENT("Form", "Screen1", "Initialize", chain(
            sv("rate", N("1")),
            sv("pitch", N("1")),
            # Country uses the 3-letter code. "USA" is the US English voice.
            SETP("TextToSpeech", "TextToSpeech1", "Language", T("en")),
            SETP("TextToSpeech", "TextToSpeech1", "Country", T("USA")),
            SETP("TextToSpeech", "TextToSpeech1", "SpeechRate", gv("rate")),
            SETP("TextToSpeech", "TextToSpeech1", "Pitch", gv("pitch")),
            SETP("SpeechRecognizer", "SpeechRecognizer1", "Language", T("en-US")),
            CALL("showVoice"),
        )),
        EVENT("Button", "btnSpeak", "Click", IF(
            EMPTY_TEXT(TXT("txtText")),
            LABEL("lblStatus", T("Type or speak some text first.")),
            chain(
                METHOD("TextToSpeech", "TextToSpeech1", "Speak", [TXT("txtText")]),
                CALL("showVoice"),
            ),
        )),
        EVENT("Button", "btnRecognize", "Click", chain(
            LABEL("lblStatus", T("Listening...")),
            METHOD("SpeechRecognizer", "SpeechRecognizer1", "GetText", []),
        )),
        EVENT("SpeechRecognizer", "SpeechRecognizer1", "AfterGettingText", chain(
            SETP("TextBox", "txtText", "Text", GP("result")),
            LABEL("lblStatus", T("Speech converted to text.")),
        ), ["result", "partial"]),
        EVENT("Button", "btnClear", "Click", chain(
            SETP("TextBox", "txtText", "Text", T("")),
            CALL("showVoice"),
        )),
        EVENT("Button", "btnSlower", "Click", nudge("rate", "SpeechRate", "GT", "0.5", SUB, "0.25")),
        EVENT("Button", "btnFaster", "Click", nudge("rate", "SpeechRate", "LT", "2", ADD, "0.25")),
        EVENT("Button", "btnLowerPitch", "Click", nudge("pitch", "Pitch", "GT", "0.5", SUB, "0.25")),
        EVENT("Button", "btnHigherPitch", "Click", nudge("pitch", "Pitch", "LT", "2", ADD, "0.25")),
    ]
    return "\n".join(blocks)


def write_sources():
    SRC.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    keep = ASSETS / ".gitkeep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")
    props = {
        "$Name": "Screen1",
        "$Type": "Form",
        "$Version": "32",
        "AppName": "Text & Speech",
        "Title": "Text & Speech App",
        "AlignHorizontal": "3",
        "BackgroundColor": BG,
        "Scrollable": "True",
        "AboutScreen": "Type text to hear it, or speak to turn your voice into text. Works with the phone's own speech services.",
        "Uuid": "0",
        "$Components": screen_components(),
    }
    doc = {"authStatement": AUTH, "YaVersion": "237", "Source": "Form", "Properties": props}
    (SRC / "Screen1.scm").write_text(
        "#|\n$JSON\n" + json.dumps(doc, separators=(",", ":")) + "\n|#",
        encoding="utf-8",
        newline="\n",
    )
    (SRC / "Screen1.bky").write_text(
        '<xml xmlns="http://www.w3.org/1999/xhtml">\n' + screen_blocks() +
        '\n<yacodeblocks xmlns="https://appinventor.mit.edu/ns/project/" ya-version="237" language-version="39"></yacodeblocks>\n</xml>\n',
        encoding="utf-8",
        newline="\n",
    )


def _names(components, found):
    for comp in components:
        found.add(comp["$Name"])
        _names(comp.get("$Components", []), found)


def _types(components, found):
    for comp in components:
        found.add(comp["$Type"])
        _types(comp.get("$Components", []), found)


def validate():
    scm_text = (SRC / "Screen1.scm").read_text(encoding="utf-8")
    raw = scm_text.split("$JSON", 1)[1].rsplit("|#", 1)[0].strip()
    doc = json.loads(raw)
    props = doc["Properties"]
    if props["$Name"] != "Screen1":
        raise SystemExit("Screen name mismatch")
    if doc["YaVersion"] != "237":
        raise SystemExit("Unexpected YaVersion")
    found = {"Screen1"}
    _names(props["$Components"], found)
    types = set()
    _types(props["$Components"], types)
    if "Web" in types:
        raise SystemExit("Web component is not allowed")
    required = {
        "lblTitle", "lblInstruction", "txtText", "btnSpeak", "btnRecognize", "btnClear",
        "btnSlower", "btnFaster", "btnLowerPitch", "btnHigherPitch", "lblStatus",
        "TextToSpeech1", "SpeechRecognizer1",
    }
    missing = required - found
    if missing:
        raise SystemExit("Missing components: %s" % ", ".join(sorted(missing)))
    bky = (SRC / "Screen1.bky").read_text(encoding="utf-8")
    ET.fromstring(bky)
    ids = re.findall(r'\sid="([^"]+)"', bky)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit("Duplicate block ids: %s" % ", ".join(dupes[:8]))
    for inst in re.findall(r'instance_name="([^"]+)"', bky):
        if inst not in found:
            raise SystemExit("Missing component %s" % inst)
    for name in found:
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
            raise SystemExit("Illegal component name %s" % name)
    raw_widths = re.findall(r'"Width":"([^"]+)"', raw)
    for width in raw_widths:
        if not re.match(r"-?\d+$", width):
            raise SystemExit("Width must be a number, found %s" % width)
    defs = re.findall(
        r'<block type="procedures_defnoreturn" id="[^"]*"><mutation></mutation><field name="NAME">([^<]+)</field>',
        bky,
    )
    calls = re.findall(r'<mutation name="([^"]+)"', bky)
    undefined = sorted(set(calls) - set(defs))
    if undefined:
        raise SystemExit("Missing procedures: %s" % ", ".join(undefined))
    for needed in ("Speak", "GetText", "SpeechRate", "Pitch", "AfterGettingText"):
        if needed not in bky:
            raise SystemExit("Missing block reference %s" % needed)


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
                if path.is_file() and not path.name.startswith("."):
                    arc = "%s/%s" % (folder, path.relative_to(base).as_posix())
                    zf.write(path, arcname=arc)
    zip_path.replace(OUT_AIA)
    return OUT_AIA.stat().st_size


def main():
    write_properties()
    write_sources()
    validate()
    size = package_aia()
    print("Created %s (%s bytes)" % (OUT_AIA, size))


if __name__ == "__main__":
    main()
