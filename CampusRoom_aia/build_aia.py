# -*- coding: utf-8 -*-
"""Generate CampusRoom MIT App Inventor sources and package CampusRoom.aia"""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src" / "appinventor" / "ai_campusroom" / "CampusRoom"
ASSETS = ROOT / "assets"
YAP = ROOT / "youngandroidproject"
OUT_AIA = ROOT.parent / "CampusRoom.aia"

FB = "https://campus-locator-e62eb-default-rtdb.firebaseio.com/"
BUCKET = "CampusRoom"
AUTH = (
    "// This source code form is made available by MIT, under the Creative Commons "
    "Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 "
    "license can be found here: https://creativecommons.org/licenses/by-sa/3.0/"
)

TEAL = "&HFF0D9488"
TEAL_DARK = "&HFF0F766E"
BG = "&HFFF0FDFA"
WHITE = "&HFFFFFFFF"
MUTED = "&HFF64748B"
TEXT = "&HFF134E4A"
SOFT = "&HFFCCFBF1"
ERR = "&HFFDC2626"


def scm(name, title, components, bg=BG):
    props = {
        "$Name": name,
        "$Type": "Form",
        "$Version": "27",
        "AppName": "CampusRoom",
        "Title": title,
        "AlignHorizontal": "3",
        "BackgroundColor": bg,
        "Scrollable": "True",
        "Uuid": "0",
        "$Components": components,
    }
    doc = {"authStatement": AUTH, "YaVersion": "208", "Source": "Form", "Properties": props}
    (SRC / f"{name}.scm").write_text("#|\n$JSON\n" + json.dumps(doc, separators=(",", ":")) + "\n|#", encoding="utf-8")


def pad(uid, h=12):
    return {"$Name": f"pad{uid}", "$Type": "Label", "$Version": "5", "Height": str(h), "Text": "", "Uuid": str(uid)}


def label(name, text, uid, bold=False, size=14, color=TEXT, align="0", width="-2"):
    d = {
        "$Name": name, "$Type": "Label", "$Version": "5", "FontSize": str(size),
        "Text": text, "TextColor": color, "Width": width, "Uuid": str(uid),
    }
    if bold:
        d["FontBold"] = "True"
    if align != "0":
        d["TextAlignment"] = align
    return d


def btn(name, text, uid, bg=TEAL, fg=WHITE, size=15):
    return {
        "$Name": name, "$Type": "Button", "$Version": "6", "BackgroundColor": bg,
        "FontBold": "True", "FontSize": str(size), "Shape": "1", "Text": text,
        "TextColor": fg, "Width": "-2", "Uuid": str(uid),
    }


def textbox(name, hint, uid, password=False):
    return {
        "$Name": name,
        "$Type": "PasswordTextBox" if password else "TextBox",
        "$Version": "4" if password else "5",
        "BackgroundColor": WHITE, "Hint": hint, "TextColor": TEXT, "Width": "-2", "Uuid": str(uid),
    }


def nonvis(uid_base=-9901):
    return [
        {"$Name": "FirebaseDB1", "$Type": "FirebaseDB", "$Version": "3", "FirebaseURL": FB, "ProjectBucket": BUCKET, "Uuid": str(uid_base)},
        {"$Name": "TinyDB1", "$Type": "TinyDB", "$Version": "2", "Namespace": "CampusRoom", "Uuid": str(uid_base - 1)},
        {"$Name": "Notifier1", "$Type": "Notifier", "$Version": "5", "Uuid": str(uid_base - 2)},
    ]


def card(name, uid, kids):
    return {
        "$Name": name, "$Type": "VerticalArrangement", "$Version": "4",
        "AlignHorizontal": "3", "BackgroundColor": WHITE, "Width": "-2",
        "Uuid": str(uid), "$Components": kids,
    }


def write_bky(name, body):
    (SRC / f"{name}.bky").write_text(
        '<?xml version="1.0" encoding="utf-8" standalone="no"?>\n'
        '<xml xmlns="http://www.w3.org/1999/xhtml">\n' + body + "\n</xml>\n",
        encoding="utf-8",
    )


# ---------- Screens UI ----------

def build_screen1():
    scm("Screen1", "CampusRoom", [
        pad(-100, 40),
        label("lblBrand", "CampusRoom", -101, True, 34, TEAL, "1"),
        label("lblTag", "Find rooms. Follow the way.", -102, False, 14, MUTED, "1"),
        pad(-103, 28),
        card("Card", -200, [
            pad(-201, 20),
            label("lblWelcome", "Sign in", -202, True, 22, TEXT, "1"),
            label("lblHint", "Students register here. Admin is seeded in Firebase.", -203, False, 12, MUTED, "1"),
            pad(-204, 16),
            label("lblUser", "USERNAME", -205, True, 11, MUTED),
            textbox("txtUsername", "e.g. juan123", -206),
            pad(-207, 10),
            label("lblPass", "PASSWORD", -208, True, 11, MUTED),
            textbox("txtPassword", "Your password", -209, True),
            pad(-210, 18),
            btn("btnLogin", "Login", -211),
            pad(-212, 8),
            btn("btnGoRegister", "Create student account", -213, SOFT, TEAL_DARK, 14),
            pad(-214, 10),
            label("lblStatus", "", -215, False, 12, ERR, "1"),
            pad(-216, 16),
        ]),
        *nonvis(),
    ])


def build_register():
    scm("Screen_Register", "Register", [
        pad(-300, 28),
        label("lblBrand", "Join CampusRoom", -301, True, 28, TEAL, "1"),
        label("lblSub", "Student accounts only", -302, False, 13, MUTED, "1"),
        pad(-303, 20),
        card("Card", -310, [
            pad(-311, 18),
            label("lblUser", "USERNAME", -312, True, 11, MUTED),
            textbox("txtUsername", "simple username (no email)", -313),
            pad(-314, 10),
            label("lblPass", "PASSWORD", -315, True, 11, MUTED),
            textbox("txtPassword", "Choose a password", -316, True),
            pad(-317, 10),
            label("lblPass2", "CONFIRM PASSWORD", -318, True, 11, MUTED),
            textbox("txtPassword2", "Repeat password", -319, True),
            pad(-320, 16),
            btn("btnRegister", "Create account", -321),
            pad(-322, 8),
            btn("btnBack", "Back to login", -323, WHITE, TEAL_DARK, 14),
            pad(-324, 8),
            label("lblStatus", "", -325, False, 12, ERR, "1"),
            pad(-326, 14),
        ]),
        *nonvis(-9911),
    ])


def build_dashboard():
    scm("Screen_Dashboard", "Find a room", [
        {
            "$Name": "Header", "$Type": "VerticalArrangement", "$Version": "4",
            "BackgroundColor": TEAL, "Width": "-2", "Uuid": "-400",
            "$Components": [
                pad(-401, 10),
                {
                    "$Name": "rowHead", "$Type": "HorizontalArrangement", "$Version": "4",
                    "AlignVertical": "2", "Width": "-2", "Uuid": "-402",
                    "$Components": [
                        label("lblBrandH", "CampusRoom", -403, True, 20, WHITE),
                        btn("btnLogout", "Logout", -404, TEAL_DARK, WHITE, 12),
                    ],
                },
                label("lblHello", "Hello", -405, False, 12, SOFT),
                pad(-406, 8),
            ],
        },
        pad(-410, 8),
        {
            "$Name": "rowSearch", "$Type": "HorizontalArrangement", "$Version": "4",
            "AlignVertical": "2", "Width": "-2", "Uuid": "-411",
            "$Components": [
                {
                    "$Name": "txtSearch", "$Type": "TextBox", "$Version": "5",
                    "BackgroundColor": WHITE, "Hint": "Search room or building...",
                    "TextColor": TEXT, "Width": "-2", "Uuid": "-412",
                },
                btn("btnSearch", "Go", -413, TEAL, WHITE, 13),
            ],
        },
        pad(-414, 6),
        label("lblEmpty", "No rooms yet — waiting for admin to add locations.", -415, False, 13, MUTED, "1"),
        {
            "$Name": "Map1", "$Type": "Map", "$Version": "5",
            "CenterFromString": "14.5906, 120.9778", "EnablePan": "True", "EnableZoom": "True",
            "Height": "260", "Width": "-2", "Uuid": "-420",
            "$Components": [
                {
                    "$Name": "MarkerMe", "$Type": "Marker", "$Version": "3",
                    "AnchorHorizontal": "3", "AnchorVertical": "3", "FillColor": TEAL,
                    "Latitude": "14.5906", "Longitude": "120.9778", "Title": "You",
                    "Visible": "False", "Uuid": "-421",
                },
                {
                    "$Name": "MarkerSelected", "$Type": "Marker", "$Version": "3",
                    "AnchorHorizontal": "3", "AnchorVertical": "3", "FillColor": "&HFFEA580C",
                    "Latitude": "14.5906", "Longitude": "120.9778", "Title": "Room",
                    "Visible": "False", "Uuid": "-422",
                },
                {
                    "$Name": "LineWay", "$Type": "LineString", "$Version": "2",
                    "StrokeColor": TEAL, "StrokeWidth": "6", "Visible": "False", "Uuid": "-423",
                },
            ],
        },
        pad(-430, 6),
        label("lblPick", "Select a room", -431, True, 14, TEXT),
        {
            "$Name": "lstRooms", "$Type": "ListView", "$Version": "5",
            "BackgroundColor": WHITE, "Height": "160", "TextColor": TEXT, "Width": "-2", "Uuid": "-432",
        },
        pad(-433, 6),
        label("lblSelected", "Select a room to draw the way line.", -434, False, 12, MUTED),
        pad(-435, 6),
        btn("btnShowWay", "Show way line", -436),
        pad(-437, 4),
        btn("btnOpenDetail", "Room details", -438, TEAL_DARK, WHITE, 14),
        pad(-439, 4),
        btn("btnRefresh", "Refresh rooms", -440, SOFT, TEAL_DARK, 13),
        {"$Name": "LocationSensor1", "$Type": "LocationSensor", "$Version": "3", "TimeInterval": "1000", "Uuid": "-450"},
        {"$Name": "ActivityStarter1", "$Type": "ActivityStarter", "$Version": "6", "Action": "android.intent.action.VIEW", "Uuid": "-451"},
        *nonvis(-9921),
    ])


def build_detail():
    scm("Screen_Detail", "Room detail", [
        pad(-500, 16),
        label("lblCode", "Room", -501, True, 26, TEAL, "1"),
        label("lblBuilding", "Building", -502, False, 16, TEXT, "1"),
        label("lblFloor", "Floor", -503, False, 14, MUTED, "1"),
        label("lblType", "Type", -504, False, 14, MUTED, "1"),
        pad(-505, 12),
        card("TipCard", -510, [
            pad(-511, 12),
            label("lblTipTitle", "How to find it", -512, True, 13, MUTED),
            label("lblTip", "", -513, False, 15, TEXT),
            pad(-514, 12),
        ]),
        pad(-520, 14),
        btn("btnMaps", "Open in Google Maps", -521),
        pad(-522, 6),
        btn("btnFavorite", "Save favorite", -523, SOFT, TEAL_DARK),
        pad(-524, 6),
        btn("btnBack", "Back to map", -525, WHITE, TEAL_DARK),
        {"$Name": "ActivityStarter1", "$Type": "ActivityStarter", "$Version": "6", "Action": "android.intent.action.VIEW", "Uuid": "-530"},
        *nonvis(-9931),
    ])


def build_admin_hub():
    scm("Screen_AdminHub", "Admin", [
        {
            "$Name": "Header", "$Type": "VerticalArrangement", "$Version": "4",
            "BackgroundColor": TEAL_DARK, "Width": "-2", "Uuid": "-600",
            "$Components": [
                pad(-601, 12),
                label("lblBrandH", "Admin · CampusRoom", -602, True, 20, WHITE, "1"),
                label("lblSub", "Pin rooms with live GPS", -603, False, 12, SOFT, "1"),
                pad(-604, 10),
            ],
        },
        pad(-610, 12),
        btn("btnAdd", "Add location (GPS)", -611),
        pad(-612, 8),
        btn("btnRefresh", "Refresh list", -613, SOFT, TEAL_DARK),
        pad(-614, 8),
        label("lblList", "Saved rooms", -615, True, 14, TEXT),
        {
            "$Name": "lstRooms", "$Type": "ListView", "$Version": "5",
            "BackgroundColor": WHITE, "Height": "280", "TextColor": TEXT, "Width": "-2", "Uuid": "-616",
        },
        pad(-617, 8),
        btn("btnDelete", "Delete selected", -618, ERR, WHITE, 14),
        pad(-619, 8),
        btn("btnLogout", "Logout", -620, WHITE, TEAL_DARK),
        *nonvis(-9941),
    ])


def build_admin_add():
    scm("Screen_AdminAdd", "Add location", [
        pad(-700, 12),
        label("lblTitle", "Pin a room", -701, True, 24, TEAL, "1"),
        label("lblSub", "Stand at the spot, then capture GPS", -702, False, 13, MUTED, "1"),
        pad(-703, 12),
        card("Form", -710, [
            pad(-711, 12),
            label("lblCode", "ROOM CODE", -712, True, 11, MUTED),
            textbox("txtCode", "e.g. A-301", -713),
            pad(-714, 8),
            label("lblBuilding", "BUILDING", -715, True, 11, MUTED),
            textbox("txtBuilding", "e.g. Building A", -716),
            pad(-717, 8),
            label("lblFloor", "FLOOR", -718, True, 11, MUTED),
            textbox("txtFloor", "e.g. 3", -719),
            pad(-720, 8),
            label("lblType", "TYPE", -721, True, 11, MUTED),
            textbox("txtType", "Classroom / Lab / Office", -722),
            pad(-723, 8),
            label("lblTip", "TIP / DIRECTIONS", -724, True, 11, MUTED),
            textbox("txtTip", "Near elevator, left corridor", -725),
            pad(-726, 12),
            label("lblGps", "GPS: not captured yet", -727, False, 13, MUTED, "1"),
            pad(-728, 8),
            btn("btnCapture", "Use my location", -729, TEAL_DARK, WHITE),
            pad(-730, 8),
            btn("btnSave", "Save to Firebase", -731),
            pad(-732, 8),
            btn("btnBack", "Back", -733, WHITE, TEAL_DARK),
            pad(-734, 8),
            label("lblStatus", "", -735, False, 12, ERR, "1"),
            pad(-736, 10),
        ]),
        {"$Name": "LocationSensor1", "$Type": "LocationSensor", "$Version": "3", "TimeInterval": "1000", "Uuid": "-740"},
        *nonvis(-9951),
    ])


# ---------- Blockly (hand-authored XML, FoodGo style) ----------

BKY_SCREEN1 = r'''  <block type="global_declaration" id="g_pending" x="520" y="20">
    <field name="NAME">pendingUser</field>
    <value name="VALUE"><block type="text" id="g_pendingt"><field name="TEXT"></field></block></value>
  </block>
  <block type="global_declaration" id="g_role" x="520" y="80">
    <field name="NAME">savedRole</field>
    <value name="VALUE"><block type="text" id="g_rolet"><field name="TEXT">student</field></block></value>
  </block>
  <block type="global_declaration" id="g_seeding" x="520" y="140">
    <field name="NAME">seeding</field>
    <value name="VALUE"><block type="logic_boolean" id="g_seedingt"><field name="BOOL">FALSE</field></block></value>
  </block>

  <block type="component_event" id="s1_init" inline="false" x="20" y="20">
    <mutation component_type="Form" is_generic="false" instance_name="Screen1" event_name="Initialize"></mutation>
    <field name="COMPONENT_SELECTOR" id="s1_initc" decomposable="false">Screen1</field>
    <statement name="DO">
      <block type="lexical_variable_set" id="s1_setseedflag">
        <mutation></mutation>
        <field name="VAR">global seeding</field>
        <value name="VALUE"><block type="logic_boolean" id="s1_setseedflagv"><field name="BOOL">TRUE</field></block></value>
        <next>
          <block type="component_method" id="s1_seed">
            <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
            <field name="COMPONENT_SELECTOR" id="s1_seedc" decomposable="false">FirebaseDB1</field>
            <value name="ARG0"><block type="text" id="s1_seedtag"><field name="TEXT">pass_admin</field></block></value>
            <value name="ARG1"><block type="text" id="s1_seeddef"><field name="TEXT"></field></block></value>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="s1_goreg" inline="false" x="20" y="160">
    <mutation component_type="Button" is_generic="false" instance_name="btnGoRegister" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="s1_goregc" decomposable="false">btnGoRegister</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="s1_osreg">
        <value name="SCREEN"><block type="text" id="s1_osregt"><field name="TEXT">Screen_Register</field></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="s1_login" inline="false" x="20" y="260">
    <mutation component_type="Button" is_generic="false" instance_name="btnLogin" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="s1_loginc" decomposable="false">btnLogin</field>
    <statement name="DO">
      <block type="controls_if" id="s1_lif">
        <mutation else="1"></mutation>
        <value name="IF0">
          <block type="logic_operation" id="s1_lor">
            <field name="OP">OR</field>
            <value name="A">
              <block type="text_isEmpty" id="s1_leu">
                <value name="VALUE">
                  <block type="component_set_get" id="s1_lgu">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtUsername"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_lguc" decomposable="false">txtUsername</field>
                    <field name="PROP" id="s1_lgup" decomposable="false">Text</field>
                  </block>
                </value>
              </block>
            </value>
            <value name="B">
              <block type="text_isEmpty" id="s1_lep">
                <value name="VALUE">
                  <block type="component_set_get" id="s1_lgp">
                    <mutation component_type="PasswordTextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtPassword"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_lgpc" decomposable="false">txtPassword</field>
                    <field name="PROP" id="s1_lgpp" decomposable="false">Text</field>
                  </block>
                </value>
              </block>
            </value>
          </block>
        </value>
        <statement name="DO0">
          <block type="component_method" id="s1_ln">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="s1_lnc" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="s1_lnt"><field name="TEXT">Enter username and password</field></block></value>
          </block>
        </statement>
        <statement name="ELSE">
          <block type="lexical_variable_set" id="s1_setpending">
            <mutation></mutation>
            <field name="VAR">global pendingUser</field>
            <value name="VALUE">
              <block type="component_set_get" id="s1_pendu">
                <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtUsername"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_penduc" decomposable="false">txtUsername</field>
                <field name="PROP" id="s1_pendup" decomposable="false">Text</field>
              </block>
            </value>
            <next>
              <block type="lexical_variable_set" id="s1_clearsseed">
                <mutation></mutation>
                <field name="VAR">global seeding</field>
                <value name="VALUE"><block type="logic_boolean" id="s1_clearsseedv"><field name="BOOL">FALSE</field></block></value>
                <next>
                  <block type="component_set_get" id="s1_st">
                    <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblStatus"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_stc" decomposable="false">lblStatus</field>
                    <field name="PROP" id="s1_stp" decomposable="false">Text</field>
                    <value name="VALUE"><block type="text" id="s1_stt"><field name="TEXT">Checking...</field></block></value>
                    <next>
                      <block type="component_method" id="s1_getpass">
                        <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                        <field name="COMPONENT_SELECTOR" id="s1_getpassc" decomposable="false">FirebaseDB1</field>
                        <value name="ARG0">
                          <block type="text_join" id="s1_ltag">
                            <mutation items="2"></mutation>
                            <value name="ADD0"><block type="text" id="s1_ltaga"><field name="TEXT">pass_</field></block></value>
                            <value name="ADD1"><block type="lexical_variable_get" id="s1_ltagu"><mutation></mutation><field name="VAR">global pendingUser</field></block></value>
                          </block>
                        </value>
                        <value name="ARG1"><block type="text" id="s1_ldef"><field name="TEXT"></field></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>

  <block type="component_event" id="s1_got" inline="false" x="20" y="700">
    <mutation component_type="FirebaseDB" is_generic="false" instance_name="FirebaseDB1" event_name="GotValue"></mutation>
    <field name="COMPONENT_SELECTOR" id="s1_gotc" decomposable="false">FirebaseDB1</field>
    <statement name="DO">
      <block type="controls_if" id="s1_top">
        <mutation elseif="2"></mutation>
        <value name="IF0">
          <block type="logic_operation" id="s1_seedcheck">
            <field name="OP">AND</field>
            <value name="A"><block type="lexical_variable_get" id="s1_seedflag"><mutation></mutation><field name="VAR">global seeding</field></block></value>
            <value name="B">
              <block type="text_compare" id="s1_ispassadmin">
                <field name="OP">EQUAL</field>
                <value name="TEXT1"><block type="lexical_variable_get" id="s1_tagseed"><mutation></mutation><field name="VAR">tag</field></block></value>
                <value name="TEXT2"><block type="text" id="s1_tagseedt"><field name="TEXT">pass_admin</field></block></value>
              </block>
            </value>
          </block>
        </value>
        <statement name="DO0">
          <block type="controls_if" id="s1_needseed">
            <value name="IF0">
              <block type="text_isEmpty" id="s1_emptypass">
                <value name="VALUE"><block type="lexical_variable_get" id="s1_valseed"><mutation></mutation><field name="VAR">value</field></block></value>
              </block>
            </value>
            <statement name="DO0">
              <block type="component_method" id="s1_storeap">
                <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_storeapc" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="s1_storeapt"><field name="TEXT">pass_admin</field></block></value>
                <value name="ARG1"><block type="text" id="s1_storeapv"><field name="TEXT">admin123</field></block></value>
                <next>
                  <block type="component_method" id="s1_storear">
                    <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_storearc" decomposable="false">FirebaseDB1</field>
                    <value name="ARG0"><block type="text" id="s1_storeart"><field name="TEXT">role_admin</field></block></value>
                    <value name="ARG1"><block type="text" id="s1_storearv"><field name="TEXT">admin</field></block></value>
                    <next>
                      <block type="lexical_variable_set" id="s1_endseed">
                        <mutation></mutation>
                        <field name="VAR">global seeding</field>
                        <value name="VALUE"><block type="logic_boolean" id="s1_endseedv"><field name="BOOL">FALSE</field></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </statement>
            <next>
              <block type="lexical_variable_set" id="s1_endseed2">
                <mutation></mutation>
                <field name="VAR">global seeding</field>
                <value name="VALUE"><block type="logic_boolean" id="s1_endseed2v"><field name="BOOL">FALSE</field></block></value>
              </block>
            </next>
          </block>
        </statement>
        <value name="IF1">
          <block type="logic_operation" id="s1_isloginpass">
            <field name="OP">AND</field>
            <value name="A">
              <block type="logic_negate" id="s1_notseed">
                <value name="BOOL"><block type="lexical_variable_get" id="s1_seedflag2"><mutation></mutation><field name="VAR">global seeding</field></block></value>
              </block>
            </value>
            <value name="B">
              <block type="text_contains" id="s1_istagpass">
                <value name="TEXT"><block type="lexical_variable_get" id="s1_tag1"><mutation></mutation><field name="VAR">tag</field></block></value>
                <value name="PIECE"><block type="text" id="s1_piecep"><field name="TEXT">pass_</field></block></value>
              </block>
            </value>
          </block>
        </value>
        <statement name="DO1">
          <block type="controls_if" id="s1_pwcheck">
            <mutation elseif="1" else="1"></mutation>
            <value name="IF0">
              <block type="text_isEmpty" id="s1_nopass">
                <value name="VALUE"><block type="lexical_variable_get" id="s1_val1"><mutation></mutation><field name="VAR">value</field></block></value>
              </block>
            </value>
            <statement name="DO0">
              <block type="component_method" id="s1_nofound">
                <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_nofoundc" decomposable="false">Notifier1</field>
                <value name="ARG0"><block type="text" id="s1_nofoundt"><field name="TEXT">Account not found. Create a student account, or login as admin / admin123</field></block></value>
              </block>
            </statement>
            <value name="IF1">
              <block type="text_compare" id="s1_pwok">
                <field name="OP">EQUAL</field>
                <value name="TEXT1"><block type="lexical_variable_get" id="s1_val2"><mutation></mutation><field name="VAR">value</field></block></value>
                <value name="TEXT2">
                  <block type="component_set_get" id="s1_entered">
                    <mutation component_type="PasswordTextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtPassword"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_enteredc" decomposable="false">txtPassword</field>
                    <field name="PROP" id="s1_enteredp" decomposable="false">Text</field>
                  </block>
                </value>
              </block>
            </value>
            <statement name="DO1">
              <block type="component_method" id="s1_getrole">
                <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_getrolec" decomposable="false">FirebaseDB1</field>
                <value name="ARG0">
                  <block type="text_join" id="s1_rtag">
                    <mutation items="2"></mutation>
                    <value name="ADD0"><block type="text" id="s1_rtaga"><field name="TEXT">role_</field></block></value>
                    <value name="ADD1"><block type="lexical_variable_get" id="s1_rtagu"><mutation></mutation><field name="VAR">global pendingUser</field></block></value>
                  </block>
                </value>
                <value name="ARG1"><block type="text" id="s1_rdef"><field name="TEXT">student</field></block></value>
              </block>
            </statement>
            <statement name="ELSE">
              <block type="component_method" id="s1_badpw">
                <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_badpwc" decomposable="false">Notifier1</field>
                <value name="ARG0"><block type="text" id="s1_badpwt"><field name="TEXT">Wrong password</field></block></value>
              </block>
            </statement>
          </block>
        </statement>
        <value name="IF2">
          <block type="text_contains" id="s1_istagrole">
            <value name="TEXT"><block type="lexical_variable_get" id="s1_tag2"><mutation></mutation><field name="VAR">tag</field></block></value>
            <value name="PIECE"><block type="text" id="s1_piecer"><field name="TEXT">role_</field></block></value>
          </block>
        </value>
        <statement name="DO2">
          <block type="lexical_variable_set" id="s1_setrole">
            <mutation></mutation>
            <field name="VAR">global savedRole</field>
            <value name="VALUE"><block type="lexical_variable_get" id="s1_valrole"><mutation></mutation><field name="VAR">value</field></block></value>
            <next>
              <block type="component_method" id="s1_su">
                <mutation component_type="TinyDB" method_name="StoreValue" is_generic="false" instance_name="TinyDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_suc" decomposable="false">TinyDB1</field>
                <value name="ARG0"><block type="text" id="s1_sut"><field name="TEXT">username</field></block></value>
                <value name="ARG1"><block type="lexical_variable_get" id="s1_suu"><mutation></mutation><field name="VAR">global pendingUser</field></block></value>
                <next>
                  <block type="component_method" id="s1_sr">
                    <mutation component_type="TinyDB" method_name="StoreValue" is_generic="false" instance_name="TinyDB1"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_src" decomposable="false">TinyDB1</field>
                    <value name="ARG0"><block type="text" id="s1_srt"><field name="TEXT">role</field></block></value>
                    <value name="ARG1"><block type="lexical_variable_get" id="s1_srr"><mutation></mutation><field name="VAR">global savedRole</field></block></value>
                    <next>
                      <block type="controls_if" id="s1_roleif">
                        <mutation else="1"></mutation>
                        <value name="IF0">
                          <block type="text_compare" id="s1_isadmin">
                            <field name="OP">EQUAL</field>
                            <value name="TEXT1"><block type="lexical_variable_get" id="s1_ra"><mutation></mutation><field name="VAR">global savedRole</field></block></value>
                            <value name="TEXT2"><block type="text" id="s1_tadmin"><field name="TEXT">admin</field></block></value>
                          </block>
                        </value>
                        <statement name="DO0">
                          <block type="controls_openAnotherScreen" id="s1_oa">
                            <value name="SCREEN"><block type="text" id="s1_oat"><field name="TEXT">Screen_AdminHub</field></block></value>
                          </block>
                        </statement>
                        <statement name="ELSE">
                          <block type="controls_openAnotherScreen" id="s1_od">
                            <value name="SCREEN"><block type="text" id="s1_odt"><field name="TEXT">Screen_Dashboard</field></block></value>
                          </block>
                        </statement>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>'''

# Fix seeding: clear seeding always after seed branch (even if not empty)
# The next on controls_if may not run when DO0 runs. Put clear seeding outside the empty check.
BKY_SCREEN1 = BKY_SCREEN1.replace(
'''        <statement name="DO0">
          <block type="controls_if" id="s1_needseed">
            <value name="IF0">
              <block type="text_isEmpty" id="s1_emptypass">
                <value name="VALUE"><block type="lexical_variable_get" id="s1_valseed"><mutation></mutation><field name="VAR">value</field></block></value>
              </block>
            </value>
            <statement name="DO0">
              <block type="component_method" id="s1_storeap">
                <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_storeapc" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="s1_storeapt"><field name="TEXT">pass_admin</field></block></value>
                <value name="ARG1"><block type="text" id="s1_storeapv"><field name="TEXT">admin123</field></block></value>
                <next>
                  <block type="component_method" id="s1_storear">
                    <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_storearc" decomposable="false">FirebaseDB1</field>
                    <value name="ARG0"><block type="text" id="s1_storeart"><field name="TEXT">role_admin</field></block></value>
                    <value name="ARG1"><block type="text" id="s1_storearv"><field name="TEXT">admin</field></block></value>
                    <next>
                      <block type="lexical_variable_set" id="s1_endseed">
                        <mutation></mutation>
                        <field name="VAR">global seeding</field>
                        <value name="VALUE"><block type="logic_boolean" id="s1_endseedv"><field name="BOOL">FALSE</field></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </statement>
            <next>
              <block type="lexical_variable_set" id="s1_endseed2">
                <mutation></mutation>
                <field name="VAR">global seeding</field>
                <value name="VALUE"><block type="logic_boolean" id="s1_endseed2v"><field name="BOOL">FALSE</field></block></value>
              </block>
            </next>
          </block>
        </statement>''',
'''        <statement name="DO0">
          <block type="controls_if" id="s1_needseed">
            <value name="IF0">
              <block type="text_isEmpty" id="s1_emptypass">
                <value name="VALUE"><block type="lexical_variable_get" id="s1_valseed"><mutation></mutation><field name="VAR">value</field></block></value>
              </block>
            </value>
            <statement name="DO0">
              <block type="component_method" id="s1_storeap">
                <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="s1_storeapc" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="s1_storeapt"><field name="TEXT">pass_admin</field></block></value>
                <value name="ARG1"><block type="text" id="s1_storeapv"><field name="TEXT">admin123</field></block></value>
                <next>
                  <block type="component_method" id="s1_storear">
                    <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                    <field name="COMPONENT_SELECTOR" id="s1_storearc" decomposable="false">FirebaseDB1</field>
                    <value name="ARG0"><block type="text" id="s1_storeart"><field name="TEXT">role_admin</field></block></value>
                    <value name="ARG1"><block type="text" id="s1_storearv"><field name="TEXT">admin</field></block></value>
                  </block>
                </next>
              </block>
            </statement>
            <next>
              <block type="lexical_variable_set" id="s1_endseed">
                <mutation></mutation>
                <field name="VAR">global seeding</field>
                <value name="VALUE"><block type="logic_boolean" id="s1_endseedv"><field name="BOOL">FALSE</field></block></value>
              </block>
            </next>
          </block>
        </statement>'''
)


def bky_dashboard():
    write_bky("Screen_Dashboard", r'''  <block type="global_declaration" id="d_rooms" x="700" y="20">
    <field name="NAME">allRooms</field>
    <value name="VALUE"><block type="lists_create_with" id="d_roomsl"><mutation items="0"></mutation></block></value>
  </block>
  <block type="global_declaration" id="d_filt" x="700" y="80">
    <field name="NAME">filteredRooms</field>
    <value name="VALUE"><block type="lists_create_with" id="d_filtl"><mutation items="0"></mutation></block></value>
  </block>
  <block type="global_declaration" id="d_sel" x="700" y="140">
    <field name="NAME">selectedRoom</field>
    <value name="VALUE"><block type="text" id="d_selt"><field name="TEXT"></field></block></value>
  </block>
  <block type="global_declaration" id="d_mylat" x="700" y="200">
    <field name="NAME">myLat</field>
    <value name="VALUE"><block type="math_number" id="d_mylatn"><field name="NUM">0</field></block></value>
  </block>
  <block type="global_declaration" id="d_mylng" x="700" y="260">
    <field name="NAME">myLng</field>
    <value name="VALUE"><block type="math_number" id="d_mylngn"><field name="NUM">0</field></block></value>
  </block>
  <block type="global_declaration" id="d_parts" x="700" y="320">
    <field name="NAME">parts</field>
    <value name="VALUE"><block type="lists_create_with" id="d_partsl"><mutation items="0"></mutation></block></value>
  </block>

  <block type="component_event" id="d_init" inline="false" x="20" y="20">
    <mutation component_type="Form" is_generic="false" instance_name="Screen_Dashboard" event_name="Initialize"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_initc" decomposable="false">Screen_Dashboard</field>
    <statement name="DO">
      <block type="component_set_get" id="d_hello">
        <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblHello"></mutation>
        <field name="COMPONENT_SELECTOR" id="d_helloc" decomposable="false">lblHello</field>
        <field name="PROP" id="d_hellop" decomposable="false">Text</field>
        <value name="VALUE">
          <block type="text_join" id="d_helloj">
            <mutation items="2"></mutation>
            <value name="ADD0"><block type="text" id="d_hellot"><field name="TEXT">Hi, </field></block></value>
            <value name="ADD1">
              <block type="component_method" id="d_getu">
                <mutation component_type="TinyDB" method_name="GetValue" is_generic="false" instance_name="TinyDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_getuc" decomposable="false">TinyDB1</field>
                <value name="ARG0"><block type="text" id="d_getuk"><field name="TEXT">username</field></block></value>
                <value name="ARG1"><block type="text" id="d_getud"><field name="TEXT">student</field></block></value>
              </block>
            </value>
          </block>
        </value>
        <next>
          <block type="component_set_get" id="d_locon">
            <mutation component_type="LocationSensor" set_or_get="set" property_name="Enabled" is_generic="false" instance_name="LocationSensor1"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_loconc" decomposable="false">LocationSensor1</field>
            <field name="PROP" id="d_loconp" decomposable="false">Enabled</field>
            <value name="VALUE"><block type="logic_boolean" id="d_loconv"><field name="BOOL">TRUE</field></block></value>
            <next>
              <block type="component_method" id="d_load">
                <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_loadc" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="d_loadt"><field name="TEXT">rooms</field></block></value>
                <value name="ARG1"><block type="lists_create_with" id="d_loadd"><mutation items="0"></mutation></block></value>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_refresh" inline="false" x="20" y="260">
    <mutation component_type="Button" is_generic="false" instance_name="btnRefresh" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_refreshc" decomposable="false">btnRefresh</field>
    <statement name="DO">
      <block type="component_method" id="d_load2">
        <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
        <field name="COMPONENT_SELECTOR" id="d_load2c" decomposable="false">FirebaseDB1</field>
        <value name="ARG0"><block type="text" id="d_load2t"><field name="TEXT">rooms</field></block></value>
        <value name="ARG1"><block type="lists_create_with" id="d_load2d"><mutation items="0"></mutation></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_logout" inline="false" x="20" y="380">
    <mutation component_type="Button" is_generic="false" instance_name="btnLogout" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_logoutc" decomposable="false">btnLogout</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="d_olo">
        <value name="SCREEN"><block type="text" id="d_olot"><field name="TEXT">Screen1</field></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_got" inline="false" x="20" y="500">
    <mutation component_type="FirebaseDB" is_generic="false" instance_name="FirebaseDB1" event_name="GotValue"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_gotc" decomposable="false">FirebaseDB1</field>
    <statement name="DO">
      <block type="controls_if" id="d_isrooms">
        <value name="IF0">
          <block type="text_compare" id="d_tagrooms">
            <field name="OP">EQUAL</field>
            <value name="TEXT1"><block type="lexical_variable_get" id="d_tag"><mutation></mutation><field name="VAR">tag</field></block></value>
            <value name="TEXT2"><block type="text" id="d_tagt"><field name="TEXT">rooms</field></block></value>
          </block>
        </value>
        <statement name="DO0">
          <block type="controls_if" id="d_isempty">
            <mutation else="1"></mutation>
            <value name="IF0">
              <block type="math_compare" id="d_len0">
                <field name="OP">EQ</field>
                <value name="A">
                  <block type="lists_length" id="d_len">
                    <value name="LIST"><block type="lexical_variable_get" id="d_vall"><mutation></mutation><field name="VAR">value</field></block></value>
                  </block>
                </value>
                <value name="B"><block type="math_number" id="d_zero"><field name="NUM">0</field></block></value>
              </block>
            </value>
            <statement name="DO0">
              <block type="lexical_variable_set" id="d_clear">
                <mutation></mutation>
                <field name="VAR">global allRooms</field>
                <value name="VALUE"><block type="lists_create_with" id="d_clearl"><mutation items="0"></mutation></block></value>
                <next>
                  <block type="component_set_get" id="d_emptylbl">
                    <mutation component_type="Label" set_or_get="set" property_name="Visible" is_generic="false" instance_name="lblEmpty"></mutation>
                    <field name="COMPONENT_SELECTOR" id="d_emptylblc" decomposable="false">lblEmpty</field>
                    <field name="PROP" id="d_emptylblp" decomposable="false">Visible</field>
                    <value name="VALUE"><block type="logic_boolean" id="d_emptylblv"><field name="BOOL">TRUE</field></block></value>
                    <next>
                      <block type="component_set_get" id="d_lstclear">
                        <mutation component_type="ListView" set_or_get="set" property_name="Elements" is_generic="false" instance_name="lstRooms"></mutation>
                        <field name="COMPONENT_SELECTOR" id="d_lstclearc" decomposable="false">lstRooms</field>
                        <field name="PROP" id="d_lstclearp" decomposable="false">Elements</field>
                        <value name="VALUE"><block type="lists_create_with" id="d_lstclearl"><mutation items="0"></mutation></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </statement>
            <statement name="ELSE">
              <block type="lexical_variable_set" id="d_setrooms">
                <mutation></mutation>
                <field name="VAR">global allRooms</field>
                <value name="VALUE"><block type="lexical_variable_get" id="d_val2"><mutation></mutation><field name="VAR">value</field></block></value>
                <next>
                  <block type="component_set_get" id="d_hideempty">
                    <mutation component_type="Label" set_or_get="set" property_name="Visible" is_generic="false" instance_name="lblEmpty"></mutation>
                    <field name="COMPONENT_SELECTOR" id="d_hideemptyc" decomposable="false">lblEmpty</field>
                    <field name="PROP" id="d_hideemptyp" decomposable="false">Visible</field>
                    <value name="VALUE"><block type="logic_boolean" id="d_hideemptyv"><field name="BOOL">FALSE</field></block></value>
                    <next>
                      <block type="procedures_callnoreturn" id="d_rebuild">
                        <mutation name="rebuildDisplay"><arg name="filter"></arg></mutation>
                        <value name="ARG0"><block type="text" id="d_rebuildf"><field name="TEXT"></field></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </statement>
          </block>
        </statement>
      </block>
    </statement>
  </block>

  <block type="procedures_defnoreturn" id="d_proc" x="20" y="1000">
    <mutation><arg name="filter"></arg></mutation>
    <field name="NAME">rebuildDisplay</field>
    <statement name="STACK">
      <block type="lexical_variable_set" id="d_newfilt">
        <mutation></mutation>
        <field name="VAR">global filteredRooms</field>
        <value name="VALUE"><block type="lists_create_with" id="d_newfiltl"><mutation items="0"></mutation></block></value>
        <next>
          <block type="controls_forEach" id="d_foreach">
            <field name="VAR">item</field>
            <value name="LIST"><block type="lexical_variable_get" id="d_foreachl"><mutation></mutation><field name="VAR">global allRooms</field></block></value>
            <statement name="DO">
              <block type="controls_if" id="d_fif">
                <value name="IF0">
                  <block type="logic_operation" id="d_for">
                    <field name="OP">OR</field>
                    <value name="A">
                      <block type="text_isEmpty" id="d_fe">
                        <value name="VALUE"><block type="lexical_variable_get" id="d_fq"><mutation><eventparam name="filter"></eventparam></mutation><field name="VAR">filter</field></block></value>
                      </block>
                    </value>
                    <value name="B">
                      <block type="text_contains" id="d_fc">
                        <value name="TEXT"><block type="lexical_variable_get" id="d_fi"><mutation></mutation><field name="VAR">item</field></block></value>
                        <value name="PIECE"><block type="lexical_variable_get" id="d_fp"><mutation><eventparam name="filter"></eventparam></mutation><field name="VAR">filter</field></block></value>
                      </block>
                    </value>
                  </block>
                </value>
                <statement name="DO0">
                  <block type="lists_add_items" id="d_addf">
                    <mutation items="1"></mutation>
                    <value name="LIST"><block type="lexical_variable_get" id="d_addfl"><mutation></mutation><field name="VAR">global filteredRooms</field></block></value>
                    <value name="ITEM0"><block type="lexical_variable_get" id="d_addfi"><mutation></mutation><field name="VAR">item</field></block></value>
                  </block>
                </statement>
              </block>
            </statement>
            <next>
              <block type="component_set_get" id="d_setlst">
                <mutation component_type="ListView" set_or_get="set" property_name="Elements" is_generic="false" instance_name="lstRooms"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_setlstc" decomposable="false">lstRooms</field>
                <field name="PROP" id="d_setlstp" decomposable="false">Elements</field>
                <value name="VALUE"><block type="lexical_variable_get" id="d_setlstv"><mutation></mutation><field name="VAR">global filteredRooms</field></block></value>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_search" inline="false" x="700" y="420">
    <mutation component_type="Button" is_generic="false" instance_name="btnSearch" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_searchc" decomposable="false">btnSearch</field>
    <statement name="DO">
      <block type="procedures_callnoreturn" id="d_searchcall">
        <mutation name="rebuildDisplay"><arg name="filter"></arg></mutation>
        <value name="ARG0">
          <block type="component_set_get" id="d_sq">
            <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtSearch"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_sqc" decomposable="false">txtSearch</field>
            <field name="PROP" id="d_sqp" decomposable="false">Text</field>
          </block>
        </value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_pick" inline="false" x="700" y="560">
    <mutation component_type="ListView" is_generic="false" instance_name="lstRooms" event_name="AfterPicking"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_pickc" decomposable="false">lstRooms</field>
    <statement name="DO">
      <block type="lexical_variable_set" id="d_setseli">
        <mutation></mutation>
        <field name="VAR">global selectedRoom</field>
        <value name="VALUE">
          <block type="component_set_get" id="d_selsel">
            <mutation component_type="ListView" set_or_get="get" property_name="Selection" is_generic="false" instance_name="lstRooms"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_selselc" decomposable="false">lstRooms</field>
            <field name="PROP" id="d_selselp" decomposable="false">Selection</field>
          </block>
        </value>
        <next>
          <block type="component_method" id="d_tinysel">
            <mutation component_type="TinyDB" method_name="StoreValue" is_generic="false" instance_name="TinyDB1"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_tinyselc" decomposable="false">TinyDB1</field>
            <value name="ARG0"><block type="text" id="d_tinyselk"><field name="TEXT">selectedRoom</field></block></value>
            <value name="ARG1"><block type="lexical_variable_get" id="d_tinyselv"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
            <next>
              <block type="component_set_get" id="d_sellbl">
                <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblSelected"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_sellblc" decomposable="false">lblSelected</field>
                <field name="PROP" id="d_sellblp" decomposable="false">Text</field>
                <value name="VALUE">
                  <block type="text_join" id="d_sellblj">
                    <mutation items="2"></mutation>
                    <value name="ADD0"><block type="text" id="d_sellblt"><field name="TEXT">Selected: </field></block></value>
                    <value name="ADD1"><block type="lexical_variable_get" id="d_sellblv"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
                  </block>
                </value>
                <next>
                  <block type="procedures_callnoreturn" id="d_applymark">
                    <mutation name="applySelectionOnMap"></mutation>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="procedures_defnoreturn" id="d_apply" x="20" y="1600">
    <field name="NAME">applySelectionOnMap</field>
    <statement name="STACK">
      <block type="lexical_variable_set" id="d_aparts">
        <mutation></mutation>
        <field name="VAR">global parts</field>
        <value name="VALUE">
          <block type="text_split" id="d_asplit">
            <value name="TEXT"><block type="lexical_variable_get" id="d_asplitt"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
            <value name="AT"><block type="text" id="d_asplitat"><field name="TEXT">|</field></block></value>
          </block>
        </value>
        <next>
          <block type="component_set_get" id="d_mlat">
            <mutation component_type="Marker" set_or_get="set" property_name="Latitude" is_generic="false" instance_name="MarkerSelected"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_mlatc" decomposable="false">MarkerSelected</field>
            <field name="PROP" id="d_mlatp" decomposable="false">Latitude</field>
            <value name="VALUE">
              <block type="lists_select_item" id="d_latitem">
                <value name="LIST"><block type="lexical_variable_get" id="d_latlist"><mutation></mutation><field name="VAR">global parts</field></block></value>
                <value name="NUM"><block type="math_number" id="d_latn"><field name="NUM">6</field></block></value>
              </block>
            </value>
            <next>
              <block type="component_set_get" id="d_mlng">
                <mutation component_type="Marker" set_or_get="set" property_name="Longitude" is_generic="false" instance_name="MarkerSelected"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_mlngc" decomposable="false">MarkerSelected</field>
                <field name="PROP" id="d_mlngp" decomposable="false">Longitude</field>
                <value name="VALUE">
                  <block type="lists_select_item" id="d_lngitem">
                    <value name="LIST"><block type="lexical_variable_get" id="d_lnglist"><mutation></mutation><field name="VAR">global parts</field></block></value>
                    <value name="NUM"><block type="math_number" id="d_lngn"><field name="NUM">7</field></block></value>
                  </block>
                </value>
                <next>
                  <block type="component_set_get" id="d_mtitle">
                    <mutation component_type="Marker" set_or_get="set" property_name="Title" is_generic="false" instance_name="MarkerSelected"></mutation>
                    <field name="COMPONENT_SELECTOR" id="d_mtitlec" decomposable="false">MarkerSelected</field>
                    <field name="PROP" id="d_mtitlep" decomposable="false">Title</field>
                    <value name="VALUE">
                      <block type="lists_select_item" id="d_titleitem">
                        <value name="LIST"><block type="lexical_variable_get" id="d_titlelist"><mutation></mutation><field name="VAR">global parts</field></block></value>
                        <value name="NUM"><block type="math_number" id="d_titlen"><field name="NUM">1</field></block></value>
                      </block>
                    </value>
                    <next>
                      <block type="component_set_get" id="d_mvis">
                        <mutation component_type="Marker" set_or_get="set" property_name="Visible" is_generic="false" instance_name="MarkerSelected"></mutation>
                        <field name="COMPONENT_SELECTOR" id="d_mvisc" decomposable="false">MarkerSelected</field>
                        <field name="PROP" id="d_mvisp" decomposable="false">Visible</field>
                        <value name="VALUE"><block type="logic_boolean" id="d_mvisv"><field name="BOOL">TRUE</field></block></value>
                        <next>
                          <block type="component_set_get" id="d_mcenter">
                            <mutation component_type="Map" set_or_get="set" property_name="CenterFromString" is_generic="false" instance_name="Map1"></mutation>
                            <field name="COMPONENT_SELECTOR" id="d_mcenterc" decomposable="false">Map1</field>
                            <field name="PROP" id="d_mcenterp" decomposable="false">CenterFromString</field>
                            <value name="VALUE">
                              <block type="text_join" id="d_centerj">
                                <mutation items="3"></mutation>
                                <value name="ADD0">
                                  <block type="lists_select_item" id="d_clat">
                                    <value name="LIST"><block type="lexical_variable_get" id="d_clatl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                                    <value name="NUM"><block type="math_number" id="d_clatn"><field name="NUM">6</field></block></value>
                                  </block>
                                </value>
                                <value name="ADD1"><block type="text" id="d_commac"><field name="TEXT">, </field></block></value>
                                <value name="ADD2">
                                  <block type="lists_select_item" id="d_clng">
                                    <value name="LIST"><block type="lexical_variable_get" id="d_clngl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                                    <value name="NUM"><block type="math_number" id="d_clngn"><field name="NUM">7</field></block></value>
                                  </block>
                                </value>
                              </block>
                            </value>
                          </block>
                        </next>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_loc" inline="false" x="700" y="900">
    <mutation component_type="LocationSensor" is_generic="false" instance_name="LocationSensor1" event_name="LocationChanged"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_locc" decomposable="false">LocationSensor1</field>
    <statement name="DO">
      <block type="lexical_variable_set" id="d_setlat">
        <mutation></mutation>
        <field name="VAR">global myLat</field>
        <value name="VALUE"><block type="lexical_variable_get" id="d_evlat"><mutation></mutation><field name="VAR">latitude</field></block></value>
        <next>
          <block type="lexical_variable_set" id="d_setlng">
            <mutation></mutation>
            <field name="VAR">global myLng</field>
            <value name="VALUE"><block type="lexical_variable_get" id="d_evlng"><mutation></mutation><field name="VAR">longitude</field></block></value>
            <next>
              <block type="component_set_get" id="d_melat">
                <mutation component_type="Marker" set_or_get="set" property_name="Latitude" is_generic="false" instance_name="MarkerMe"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_melatc" decomposable="false">MarkerMe</field>
                <field name="PROP" id="d_melatp" decomposable="false">Latitude</field>
                <value name="VALUE"><block type="lexical_variable_get" id="d_melatv"><mutation></mutation><field name="VAR">global myLat</field></block></value>
                <next>
                  <block type="component_set_get" id="d_melng">
                    <mutation component_type="Marker" set_or_get="set" property_name="Longitude" is_generic="false" instance_name="MarkerMe"></mutation>
                    <field name="COMPONENT_SELECTOR" id="d_melngc" decomposable="false">MarkerMe</field>
                    <field name="PROP" id="d_melngp" decomposable="false">Longitude</field>
                    <value name="VALUE"><block type="lexical_variable_get" id="d_melngv"><mutation></mutation><field name="VAR">global myLng</field></block></value>
                    <next>
                      <block type="component_set_get" id="d_mevis">
                        <mutation component_type="Marker" set_or_get="set" property_name="Visible" is_generic="false" instance_name="MarkerMe"></mutation>
                        <field name="COMPONENT_SELECTOR" id="d_mevisc" decomposable="false">MarkerMe</field>
                        <field name="PROP" id="d_mevisp" decomposable="false">Visible</field>
                        <value name="VALUE"><block type="logic_boolean" id="d_mevisv"><field name="BOOL">TRUE</field></block></value>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_way" inline="false" x="700" y="1200">
    <mutation component_type="Button" is_generic="false" instance_name="btnShowWay" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_wayc" decomposable="false">btnShowWay</field>
    <statement name="DO">
      <block type="controls_if" id="d_wayif">
        <mutation else="1"></mutation>
        <value name="IF0">
          <block type="text_isEmpty" id="d_wayempty">
            <value name="VALUE"><block type="lexical_variable_get" id="d_waysel"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
          </block>
        </value>
        <statement name="DO0">
          <block type="component_method" id="d_wayalert">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_wayalertc" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="d_wayalertt"><field name="TEXT">Select a room first</field></block></value>
          </block>
        </statement>
        <statement name="ELSE">
          <block type="lexical_variable_set" id="d_wayparts">
            <mutation></mutation>
            <field name="VAR">global parts</field>
            <value name="VALUE">
              <block type="text_split" id="d_waysplit">
                <value name="TEXT"><block type="lexical_variable_get" id="d_waysplitt"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
                <value name="AT"><block type="text" id="d_waysplitat"><field name="TEXT">|</field></block></value>
              </block>
            </value>
            <next>
              <block type="component_set_get" id="d_linepts">
                <mutation component_type="LineString" set_or_get="set" property_name="Points" is_generic="false" instance_name="LineWay"></mutation>
                <field name="COMPONENT_SELECTOR" id="d_lineptsc" decomposable="false">LineWay</field>
                <field name="PROP" id="d_lineptsp" decomposable="false">Points</field>
                <value name="VALUE">
                  <block type="lists_create_with" id="d_pts">
                    <mutation items="2"></mutation>
                    <value name="ADD0">
                      <block type="lists_create_with" id="d_pt1">
                        <mutation items="2"></mutation>
                        <value name="ADD0"><block type="lexical_variable_get" id="d_pt1lat"><mutation></mutation><field name="VAR">global myLat</field></block></value>
                        <value name="ADD1"><block type="lexical_variable_get" id="d_pt1lng"><mutation></mutation><field name="VAR">global myLng</field></block></value>
                      </block>
                    </value>
                    <value name="ADD1">
                      <block type="lists_create_with" id="d_pt2">
                        <mutation items="2"></mutation>
                        <value name="ADD0">
                          <block type="lists_select_item" id="d_pt2lat">
                            <value name="LIST"><block type="lexical_variable_get" id="d_pt2latl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                            <value name="NUM"><block type="math_number" id="d_pt2latn"><field name="NUM">6</field></block></value>
                          </block>
                        </value>
                        <value name="ADD1">
                          <block type="lists_select_item" id="d_pt2lng">
                            <value name="LIST"><block type="lexical_variable_get" id="d_pt2lngl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                            <value name="NUM"><block type="math_number" id="d_pt2lngn"><field name="NUM">7</field></block></value>
                          </block>
                        </value>
                      </block>
                    </value>
                  </block>
                </value>
                <next>
                  <block type="component_set_get" id="d_linevis">
                    <mutation component_type="LineString" set_or_get="set" property_name="Visible" is_generic="false" instance_name="LineWay"></mutation>
                    <field name="COMPONENT_SELECTOR" id="d_linevisc" decomposable="false">LineWay</field>
                    <field name="PROP" id="d_linevisp" decomposable="false">Visible</field>
                    <value name="VALUE"><block type="logic_boolean" id="d_linevisv"><field name="BOOL">TRUE</field></block></value>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>

  <block type="component_event" id="d_detail" inline="false" x="700" y="1600">
    <mutation component_type="Button" is_generic="false" instance_name="btnOpenDetail" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="d_detailc" decomposable="false">btnOpenDetail</field>
    <statement name="DO">
      <block type="controls_if" id="d_detailif">
        <mutation else="1"></mutation>
        <value name="IF0">
          <block type="text_isEmpty" id="d_detailempty">
            <value name="VALUE"><block type="lexical_variable_get" id="d_detailsel"><mutation></mutation><field name="VAR">global selectedRoom</field></block></value>
          </block>
        </value>
        <statement name="DO0">
          <block type="component_method" id="d_detailalert">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="d_detailalertc" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="d_detailalertt"><field name="TEXT">Select a room first</field></block></value>
          </block>
        </statement>
        <statement name="ELSE">
          <block type="controls_openAnotherScreen" id="d_opendetail">
            <value name="SCREEN"><block type="text" id="d_opendetailt"><field name="TEXT">Screen_Detail</field></block></value>
          </block>
        </statement>
      </block>
    </statement>
  </block>''')


def bky_detail():
    write_bky("Screen_Detail", r'''  <block type="global_declaration" id="dt_parts" x="520" y="20">
    <field name="NAME">parts</field>
    <value name="VALUE"><block type="lists_create_with" id="dt_partsl"><mutation items="0"></mutation></block></value>
  </block>
  <block type="global_declaration" id="dt_room" x="520" y="80">
    <field name="NAME">roomRaw</field>
    <value name="VALUE"><block type="text" id="dt_roomt"><field name="TEXT"></field></block></value>
  </block>

  <block type="component_event" id="dt_init" inline="false" x="20" y="20">
    <mutation component_type="Form" is_generic="false" instance_name="Screen_Detail" event_name="Initialize"></mutation>
    <field name="COMPONENT_SELECTOR" id="dt_initc" decomposable="false">Screen_Detail</field>
    <statement name="DO">
      <block type="lexical_variable_set" id="dt_load">
        <mutation></mutation>
        <field name="VAR">global roomRaw</field>
        <value name="VALUE">
          <block type="component_method" id="dt_get">
            <mutation component_type="TinyDB" method_name="GetValue" is_generic="false" instance_name="TinyDB1"></mutation>
            <field name="COMPONENT_SELECTOR" id="dt_getc" decomposable="false">TinyDB1</field>
            <value name="ARG0"><block type="text" id="dt_getk"><field name="TEXT">selectedRoom</field></block></value>
            <value name="ARG1"><block type="text" id="dt_getd"><field name="TEXT"></field></block></value>
          </block>
        </value>
        <next>
          <block type="lexical_variable_set" id="dt_splitset">
            <mutation></mutation>
            <field name="VAR">global parts</field>
            <value name="VALUE">
              <block type="text_split" id="dt_split">
                <value name="TEXT"><block type="lexical_variable_get" id="dt_splitt"><mutation></mutation><field name="VAR">global roomRaw</field></block></value>
                <value name="AT"><block type="text" id="dt_splitat"><field name="TEXT">|</field></block></value>
              </block>
            </value>
            <next>
              <block type="component_set_get" id="dt_code">
                <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblCode"></mutation>
                <field name="COMPONENT_SELECTOR" id="dt_codec" decomposable="false">lblCode</field>
                <field name="PROP" id="dt_codep" decomposable="false">Text</field>
                <value name="VALUE">
                  <block type="lists_select_item" id="dt_codei">
                    <value name="LIST"><block type="lexical_variable_get" id="dt_codel"><mutation></mutation><field name="VAR">global parts</field></block></value>
                    <value name="NUM"><block type="math_number" id="dt_coden"><field name="NUM">1</field></block></value>
                  </block>
                </value>
                <next>
                  <block type="component_set_get" id="dt_bldg">
                    <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblBuilding"></mutation>
                    <field name="COMPONENT_SELECTOR" id="dt_bldgc" decomposable="false">lblBuilding</field>
                    <field name="PROP" id="dt_bldgp" decomposable="false">Text</field>
                    <value name="VALUE">
                      <block type="lists_select_item" id="dt_bldgi">
                        <value name="LIST"><block type="lexical_variable_get" id="dt_bldgl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                        <value name="NUM"><block type="math_number" id="dt_bldgn"><field name="NUM">2</field></block></value>
                      </block>
                    </value>
                    <next>
                      <block type="component_set_get" id="dt_floor">
                        <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblFloor"></mutation>
                        <field name="COMPONENT_SELECTOR" id="dt_floorc" decomposable="false">lblFloor</field>
                        <field name="PROP" id="dt_floorp" decomposable="false">Text</field>
                        <value name="VALUE">
                          <block type="text_join" id="dt_floorj">
                            <mutation items="2"></mutation>
                            <value name="ADD0"><block type="text" id="dt_floort"><field name="TEXT">Floor </field></block></value>
                            <value name="ADD1">
                              <block type="lists_select_item" id="dt_floori">
                                <value name="LIST"><block type="lexical_variable_get" id="dt_floorl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                                <value name="NUM"><block type="math_number" id="dt_floorn"><field name="NUM">3</field></block></value>
                              </block>
                            </value>
                          </block>
                        </value>
                        <next>
                          <block type="component_set_get" id="dt_type">
                            <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblType"></mutation>
                            <field name="COMPONENT_SELECTOR" id="dt_typec" decomposable="false">lblType</field>
                            <field name="PROP" id="dt_typep" decomposable="false">Text</field>
                            <value name="VALUE">
                              <block type="lists_select_item" id="dt_typei">
                                <value name="LIST"><block type="lexical_variable_get" id="dt_typel"><mutation></mutation><field name="VAR">global parts</field></block></value>
                                <value name="NUM"><block type="math_number" id="dt_typen"><field name="NUM">4</field></block></value>
                              </block>
                            </value>
                            <next>
                              <block type="component_set_get" id="dt_tip">
                                <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblTip"></mutation>
                                <field name="COMPONENT_SELECTOR" id="dt_tipc" decomposable="false">lblTip</field>
                                <field name="PROP" id="dt_tipp" decomposable="false">Text</field>
                                <value name="VALUE">
                                  <block type="lists_select_item" id="dt_tipi">
                                    <value name="LIST"><block type="lexical_variable_get" id="dt_tipl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                                    <value name="NUM"><block type="math_number" id="dt_tipn"><field name="NUM">5</field></block></value>
                                  </block>
                                </value>
                              </block>
                            </next>
                          </block>
                        </next>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="dt_fav" inline="false" x="20" y="700">
    <mutation component_type="Button" is_generic="false" instance_name="btnFavorite" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="dt_favc" decomposable="false">btnFavorite</field>
    <statement name="DO">
      <block type="component_method" id="dt_storefav">
        <mutation component_type="TinyDB" method_name="StoreValue" is_generic="false" instance_name="TinyDB1"></mutation>
        <field name="COMPONENT_SELECTOR" id="dt_storefavc" decomposable="false">TinyDB1</field>
        <value name="ARG0"><block type="text" id="dt_storefavk"><field name="TEXT">favoriteRoom</field></block></value>
        <value name="ARG1"><block type="lexical_variable_get" id="dt_storefavv"><mutation></mutation><field name="VAR">global roomRaw</field></block></value>
        <next>
          <block type="component_method" id="dt_favalert">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="dt_favalertc" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="dt_favalertt"><field name="TEXT">Saved as favorite</field></block></value>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="dt_maps" inline="false" x="20" y="880">
    <mutation component_type="Button" is_generic="false" instance_name="btnMaps" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="dt_mapsc" decomposable="false">btnMaps</field>
    <statement name="DO">
      <block type="component_set_get" id="dt_uri">
        <mutation component_type="ActivityStarter" set_or_get="set" property_name="DataUri" is_generic="false" instance_name="ActivityStarter1"></mutation>
        <field name="COMPONENT_SELECTOR" id="dt_uric" decomposable="false">ActivityStarter1</field>
        <field name="PROP" id="dt_urip" decomposable="false">DataUri</field>
        <value name="VALUE">
          <block type="text_join" id="dt_urij">
            <mutation items="4"></mutation>
            <value name="ADD0"><block type="text" id="dt_urit"><field name="TEXT">geo:</field></block></value>
            <value name="ADD1">
              <block type="lists_select_item" id="dt_urilat">
                <value name="LIST"><block type="lexical_variable_get" id="dt_urilatl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                <value name="NUM"><block type="math_number" id="dt_urilatn"><field name="NUM">6</field></block></value>
              </block>
            </value>
            <value name="ADD2"><block type="text" id="dt_uricomma"><field name="TEXT">,</field></block></value>
            <value name="ADD3">
              <block type="lists_select_item" id="dt_urilng">
                <value name="LIST"><block type="lexical_variable_get" id="dt_urilngl"><mutation></mutation><field name="VAR">global parts</field></block></value>
                <value name="NUM"><block type="math_number" id="dt_urilngn"><field name="NUM">7</field></block></value>
              </block>
            </value>
          </block>
        </value>
        <next>
          <block type="component_method" id="dt_start">
            <mutation component_type="ActivityStarter" method_name="StartActivity" is_generic="false" instance_name="ActivityStarter1"></mutation>
            <field name="COMPONENT_SELECTOR" id="dt_startc" decomposable="false">ActivityStarter1</field>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="dt_back" inline="false" x="20" y="1100">
    <mutation component_type="Button" is_generic="false" instance_name="btnBack" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="dt_backc" decomposable="false">btnBack</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="dt_obo">
        <value name="SCREEN"><block type="text" id="dt_obot"><field name="TEXT">Screen_Dashboard</field></block></value>
      </block>
    </statement>
  </block>''')


def bky_admin_hub():
    write_bky("Screen_AdminHub", r'''  <block type="global_declaration" id="ah_rooms" x="520" y="20">
    <field name="NAME">allRooms</field>
    <value name="VALUE"><block type="lists_create_with" id="ah_roomsl"><mutation items="0"></mutation></block></value>
  </block>

  <block type="component_event" id="ah_init" inline="false" x="20" y="20">
    <mutation component_type="Form" is_generic="false" instance_name="Screen_AdminHub" event_name="Initialize"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_initc" decomposable="false">Screen_AdminHub</field>
    <statement name="DO">
      <block type="component_method" id="ah_load">
        <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
        <field name="COMPONENT_SELECTOR" id="ah_loadc" decomposable="false">FirebaseDB1</field>
        <value name="ARG0"><block type="text" id="ah_loadt"><field name="TEXT">rooms</field></block></value>
        <value name="ARG1"><block type="lists_create_with" id="ah_loadd"><mutation items="0"></mutation></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="ah_refresh" inline="false" x="20" y="140">
    <mutation component_type="Button" is_generic="false" instance_name="btnRefresh" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_refreshc" decomposable="false">btnRefresh</field>
    <statement name="DO">
      <block type="component_method" id="ah_load2">
        <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
        <field name="COMPONENT_SELECTOR" id="ah_load2c" decomposable="false">FirebaseDB1</field>
        <value name="ARG0"><block type="text" id="ah_load2t"><field name="TEXT">rooms</field></block></value>
        <value name="ARG1"><block type="lists_create_with" id="ah_load2d"><mutation items="0"></mutation></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="ah_add" inline="false" x="20" y="260">
    <mutation component_type="Button" is_generic="false" instance_name="btnAdd" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_addc" decomposable="false">btnAdd</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="ah_oa">
        <value name="SCREEN"><block type="text" id="ah_oat"><field name="TEXT">Screen_AdminAdd</field></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="ah_logout" inline="false" x="20" y="380">
    <mutation component_type="Button" is_generic="false" instance_name="btnLogout" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_logoutc" decomposable="false">btnLogout</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="ah_olo">
        <value name="SCREEN"><block type="text" id="ah_olot"><field name="TEXT">Screen1</field></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="ah_got" inline="false" x="20" y="500">
    <mutation component_type="FirebaseDB" is_generic="false" instance_name="FirebaseDB1" event_name="GotValue"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_gotc" decomposable="false">FirebaseDB1</field>
    <statement name="DO">
      <block type="controls_if" id="ah_isrooms">
        <value name="IF0">
          <block type="text_compare" id="ah_tagrooms">
            <field name="OP">EQUAL</field>
            <value name="TEXT1"><block type="lexical_variable_get" id="ah_tag"><mutation></mutation><field name="VAR">tag</field></block></value>
            <value name="TEXT2"><block type="text" id="ah_tagt"><field name="TEXT">rooms</field></block></value>
          </block>
        </value>
        <statement name="DO0">
          <block type="lexical_variable_set" id="ah_set">
            <mutation></mutation>
            <field name="VAR">global allRooms</field>
            <value name="VALUE"><block type="lexical_variable_get" id="ah_val"><mutation></mutation><field name="VAR">value</field></block></value>
            <next>
              <block type="component_set_get" id="ah_lst">
                <mutation component_type="ListView" set_or_get="set" property_name="Elements" is_generic="false" instance_name="lstRooms"></mutation>
                <field name="COMPONENT_SELECTOR" id="ah_lstc" decomposable="false">lstRooms</field>
                <field name="PROP" id="ah_lstp" decomposable="false">Elements</field>
                <value name="VALUE"><block type="lexical_variable_get" id="ah_lstv"><mutation></mutation><field name="VAR">global allRooms</field></block></value>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>

  <block type="component_event" id="ah_del" inline="false" x="20" y="760">
    <mutation component_type="Button" is_generic="false" instance_name="btnDelete" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="ah_delc" decomposable="false">btnDelete</field>
    <statement name="DO">
      <block type="controls_if" id="ah_delif">
        <mutation else="1"></mutation>
        <value name="IF0">
          <block type="text_isEmpty" id="ah_delempty">
            <value name="VALUE">
              <block type="component_set_get" id="ah_delse">
                <mutation component_type="ListView" set_or_get="get" property_name="Selection" is_generic="false" instance_name="lstRooms"></mutation>
                <field name="COMPONENT_SELECTOR" id="ah_delsec" decomposable="false">lstRooms</field>
                <field name="PROP" id="ah_delsep" decomposable="false">Selection</field>
              </block>
            </value>
          </block>
        </value>
        <statement name="DO0">
          <block type="component_method" id="ah_delalert">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="ah_delalertc" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="ah_delalertt"><field name="TEXT">Select a room to delete</field></block></value>
          </block>
        </statement>
        <statement name="ELSE">
          <block type="lists_remove_item" id="ah_remove">
            <value name="LIST"><block type="lexical_variable_get" id="ah_removel"><mutation></mutation><field name="VAR">global allRooms</field></block></value>
            <value name="INDEX">
              <block type="component_set_get" id="ah_delidx">
                <mutation component_type="ListView" set_or_get="get" property_name="SelectionIndex" is_generic="false" instance_name="lstRooms"></mutation>
                <field name="COMPONENT_SELECTOR" id="ah_delidxc" decomposable="false">lstRooms</field>
                <field name="PROP" id="ah_delidxp" decomposable="false">SelectionIndex</field>
              </block>
            </value>
            <next>
              <block type="component_method" id="ah_store">
                <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="ah_storec" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="ah_storet"><field name="TEXT">rooms</field></block></value>
                <value name="ARG1"><block type="lexical_variable_get" id="ah_storev"><mutation></mutation><field name="VAR">global allRooms</field></block></value>
                <next>
                  <block type="component_set_get" id="ah_lst2">
                    <mutation component_type="ListView" set_or_get="set" property_name="Elements" is_generic="false" instance_name="lstRooms"></mutation>
                    <field name="COMPONENT_SELECTOR" id="ah_lst2c" decomposable="false">lstRooms</field>
                    <field name="PROP" id="ah_lst2p" decomposable="false">Elements</field>
                    <value name="VALUE"><block type="lexical_variable_get" id="ah_lst2v"><mutation></mutation><field name="VAR">global allRooms</field></block></value>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>''')


def bky_admin_add():
    write_bky("Screen_AdminAdd", r'''  <block type="global_declaration" id="aa_lat" x="520" y="20">
    <field name="NAME">capturedLat</field>
    <value name="VALUE"><block type="math_number" id="aa_latn"><field name="NUM">0</field></block></value>
  </block>
  <block type="global_declaration" id="aa_lng" x="520" y="80">
    <field name="NAME">capturedLng</field>
    <value name="VALUE"><block type="math_number" id="aa_lngn"><field name="NUM">0</field></block></value>
  </block>
  <block type="global_declaration" id="aa_rooms" x="520" y="140">
    <field name="NAME">pendingRooms</field>
    <value name="VALUE"><block type="lists_create_with" id="aa_roomsl"><mutation items="0"></mutation></block></value>
  </block>
  <block type="global_declaration" id="aa_row" x="520" y="200">
    <field name="NAME">newRow</field>
    <value name="VALUE"><block type="text" id="aa_rowt"><field name="TEXT"></field></block></value>
  </block>

  <block type="component_event" id="aa_back" inline="false" x="20" y="20">
    <mutation component_type="Button" is_generic="false" instance_name="btnBack" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="aa_backc" decomposable="false">btnBack</field>
    <statement name="DO">
      <block type="controls_openAnotherScreen" id="aa_obo">
        <value name="SCREEN"><block type="text" id="aa_obot"><field name="TEXT">Screen_AdminHub</field></block></value>
      </block>
    </statement>
  </block>

  <block type="component_event" id="aa_cap" inline="false" x="20" y="140">
    <mutation component_type="Button" is_generic="false" instance_name="btnCapture" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="aa_capc" decomposable="false">btnCapture</field>
    <statement name="DO">
      <block type="component_set_get" id="aa_locon">
        <mutation component_type="LocationSensor" set_or_get="set" property_name="Enabled" is_generic="false" instance_name="LocationSensor1"></mutation>
        <field name="COMPONENT_SELECTOR" id="aa_loconc" decomposable="false">LocationSensor1</field>
        <field name="PROP" id="aa_loconp" decomposable="false">Enabled</field>
        <value name="VALUE"><block type="logic_boolean" id="aa_loconv"><field name="BOOL">TRUE</field></block></value>
        <next>
          <block type="component_set_get" id="aa_gpslbl">
            <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblGps"></mutation>
            <field name="COMPONENT_SELECTOR" id="aa_gpslblc" decomposable="false">lblGps</field>
            <field name="PROP" id="aa_gpslblp" decomposable="false">Text</field>
            <value name="VALUE"><block type="text" id="aa_gpslblt"><field name="TEXT">Waiting for GPS...</field></block></value>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="aa_loc" inline="false" x="20" y="320">
    <mutation component_type="LocationSensor" is_generic="false" instance_name="LocationSensor1" event_name="LocationChanged"></mutation>
    <field name="COMPONENT_SELECTOR" id="aa_locc" decomposable="false">LocationSensor1</field>
    <statement name="DO">
      <block type="lexical_variable_set" id="aa_setlat">
        <mutation></mutation>
        <field name="VAR">global capturedLat</field>
        <value name="VALUE"><block type="lexical_variable_get" id="aa_evlat"><mutation></mutation><field name="VAR">latitude</field></block></value>
        <next>
          <block type="lexical_variable_set" id="aa_setlng">
            <mutation></mutation>
            <field name="VAR">global capturedLng</field>
            <value name="VALUE"><block type="lexical_variable_get" id="aa_evlng"><mutation></mutation><field name="VAR">longitude</field></block></value>
            <next>
              <block type="component_set_get" id="aa_showgps">
                <mutation component_type="Label" set_or_get="set" property_name="Text" is_generic="false" instance_name="lblGps"></mutation>
                <field name="COMPONENT_SELECTOR" id="aa_showgpsc" decomposable="false">lblGps</field>
                <field name="PROP" id="aa_showgpsp" decomposable="false">Text</field>
                <value name="VALUE">
                  <block type="text_join" id="aa_gpsj">
                    <mutation items="4"></mutation>
                    <value name="ADD0"><block type="text" id="aa_gpst"><field name="TEXT">GPS: </field></block></value>
                    <value name="ADD1"><block type="lexical_variable_get" id="aa_gpslat"><mutation></mutation><field name="VAR">global capturedLat</field></block></value>
                    <value name="ADD2"><block type="text" id="aa_gpscomma"><field name="TEXT">, </field></block></value>
                    <value name="ADD3"><block type="lexical_variable_get" id="aa_gpslng"><mutation></mutation><field name="VAR">global capturedLng</field></block></value>
                  </block>
                </value>
              </block>
            </next>
          </block>
        </next>
      </block>
    </statement>
  </block>

  <block type="component_event" id="aa_save" inline="false" x="20" y="560">
    <mutation component_type="Button" is_generic="false" instance_name="btnSave" event_name="Click"></mutation>
    <field name="COMPONENT_SELECTOR" id="aa_savec" decomposable="false">btnSave</field>
    <statement name="DO">
      <block type="controls_if" id="aa_saveif">
        <mutation elseif="1" else="1"></mutation>
        <value name="IF0">
          <block type="logic_operation" id="aa_emptyor">
            <field name="OP">OR</field>
            <value name="A">
              <block type="text_isEmpty" id="aa_ecode">
                <value name="VALUE">
                  <block type="component_set_get" id="aa_gcode">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtCode"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_gcodec" decomposable="false">txtCode</field>
                    <field name="PROP" id="aa_gcodep" decomposable="false">Text</field>
                  </block>
                </value>
              </block>
            </value>
            <value name="B">
              <block type="text_isEmpty" id="aa_ebldg">
                <value name="VALUE">
                  <block type="component_set_get" id="aa_gbldg">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtBuilding"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_gbldgc" decomposable="false">txtBuilding</field>
                    <field name="PROP" id="aa_gbldgp" decomposable="false">Text</field>
                  </block>
                </value>
              </block>
            </value>
          </block>
        </value>
        <statement name="DO0">
          <block type="component_method" id="aa_a1">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="aa_a1c" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="aa_a1t"><field name="TEXT">Fill code and building</field></block></value>
          </block>
        </statement>
        <value name="IF1">
          <block type="math_compare" id="aa_nogps">
            <field name="OP">EQ</field>
            <value name="A"><block type="lexical_variable_get" id="aa_nogpslat"><mutation></mutation><field name="VAR">global capturedLat</field></block></value>
            <value name="B"><block type="math_number" id="aa_nogps0"><field name="NUM">0</field></block></value>
          </block>
        </value>
        <statement name="DO1">
          <block type="component_method" id="aa_a2">
            <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
            <field name="COMPONENT_SELECTOR" id="aa_a2c" decomposable="false">Notifier1</field>
            <value name="ARG0"><block type="text" id="aa_a2t"><field name="TEXT">Capture GPS first</field></block></value>
          </block>
        </statement>
        <statement name="ELSE">
          <block type="lexical_variable_set" id="aa_makerow">
            <mutation></mutation>
            <field name="VAR">global newRow</field>
            <value name="VALUE">
              <block type="text_join" id="aa_rowj">
                <mutation items="13"></mutation>
                <value name="ADD0">
                  <block type="component_set_get" id="aa_rc">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtCode"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_rcc" decomposable="false">txtCode</field>
                    <field name="PROP" id="aa_rcp" decomposable="false">Text</field>
                  </block>
                </value>
                <value name="ADD1"><block type="text" id="aa_p1"><field name="TEXT">|</field></block></value>
                <value name="ADD2">
                  <block type="component_set_get" id="aa_rb">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtBuilding"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_rbc" decomposable="false">txtBuilding</field>
                    <field name="PROP" id="aa_rbp" decomposable="false">Text</field>
                  </block>
                </value>
                <value name="ADD3"><block type="text" id="aa_p2"><field name="TEXT">|</field></block></value>
                <value name="ADD4">
                  <block type="component_set_get" id="aa_rf">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtFloor"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_rfc" decomposable="false">txtFloor</field>
                    <field name="PROP" id="aa_rfp" decomposable="false">Text</field>
                  </block>
                </value>
                <value name="ADD5"><block type="text" id="aa_p3"><field name="TEXT">|</field></block></value>
                <value name="ADD6">
                  <block type="component_set_get" id="aa_rt">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtType"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_rtc" decomposable="false">txtType</field>
                    <field name="PROP" id="aa_rtp" decomposable="false">Text</field>
                  </block>
                </value>
                <value name="ADD7"><block type="text" id="aa_p4"><field name="TEXT">|</field></block></value>
                <value name="ADD8">
                  <block type="component_set_get" id="aa_rti">
                    <mutation component_type="TextBox" set_or_get="get" property_name="Text" is_generic="false" instance_name="txtTip"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_rtic" decomposable="false">txtTip</field>
                    <field name="PROP" id="aa_rtip" decomposable="false">Text</field>
                  </block>
                </value>
                <value name="ADD9"><block type="text" id="aa_p5"><field name="TEXT">|</field></block></value>
                <value name="ADD10"><block type="lexical_variable_get" id="aa_rlat"><mutation></mutation><field name="VAR">global capturedLat</field></block></value>
                <value name="ADD11"><block type="text" id="aa_p6"><field name="TEXT">|</field></block></value>
                <value name="ADD12"><block type="lexical_variable_get" id="aa_rlng"><mutation></mutation><field name="VAR">global capturedLng</field></block></value>
              </block>
            </value>
            <next>
              <block type="component_method" id="aa_getrooms">
                <mutation component_type="FirebaseDB" method_name="GetValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                <field name="COMPONENT_SELECTOR" id="aa_getroomsc" decomposable="false">FirebaseDB1</field>
                <value name="ARG0"><block type="text" id="aa_getroomst"><field name="TEXT">rooms</field></block></value>
                <value name="ARG1"><block type="lists_create_with" id="aa_getroomsd"><mutation items="0"></mutation></block></value>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>

  <block type="component_event" id="aa_got" inline="false" x="20" y="1100">
    <mutation component_type="FirebaseDB" is_generic="false" instance_name="FirebaseDB1" event_name="GotValue"></mutation>
    <field name="COMPONENT_SELECTOR" id="aa_gotc" decomposable="false">FirebaseDB1</field>
    <statement name="DO">
      <block type="controls_if" id="aa_isrooms">
        <value name="IF0">
          <block type="text_compare" id="aa_tagrooms">
            <field name="OP">EQUAL</field>
            <value name="TEXT1"><block type="lexical_variable_get" id="aa_tag"><mutation></mutation><field name="VAR">tag</field></block></value>
            <value name="TEXT2"><block type="text" id="aa_tagt"><field name="TEXT">rooms</field></block></value>
          </block>
        </value>
        <statement name="DO0">
          <block type="lexical_variable_set" id="aa_setrooms">
            <mutation></mutation>
            <field name="VAR">global pendingRooms</field>
            <value name="VALUE"><block type="lexical_variable_get" id="aa_val"><mutation></mutation><field name="VAR">value</field></block></value>
            <next>
              <block type="lists_add_items" id="aa_append">
                <mutation items="1"></mutation>
                <value name="LIST"><block type="lexical_variable_get" id="aa_appendl"><mutation></mutation><field name="VAR">global pendingRooms</field></block></value>
                <value name="ITEM0"><block type="lexical_variable_get" id="aa_appendi"><mutation></mutation><field name="VAR">global newRow</field></block></value>
                <next>
                  <block type="component_method" id="aa_store">
                    <mutation component_type="FirebaseDB" method_name="StoreValue" is_generic="false" instance_name="FirebaseDB1"></mutation>
                    <field name="COMPONENT_SELECTOR" id="aa_storec" decomposable="false">FirebaseDB1</field>
                    <value name="ARG0"><block type="text" id="aa_storet"><field name="TEXT">rooms</field></block></value>
                    <value name="ARG1"><block type="lexical_variable_get" id="aa_storev"><mutation></mutation><field name="VAR">global pendingRooms</field></block></value>
                    <next>
                      <block type="component_method" id="aa_ok">
                        <mutation component_type="Notifier" method_name="ShowAlert" is_generic="false" instance_name="Notifier1"></mutation>
                        <field name="COMPONENT_SELECTOR" id="aa_okc" decomposable="false">Notifier1</field>
                        <value name="ARG0"><block type="text" id="aa_okt"><field name="TEXT">Room saved</field></block></value>
                        <next>
                          <block type="controls_openAnotherScreen" id="aa_go">
                            <value name="SCREEN"><block type="text" id="aa_gotxt"><field name="TEXT">Screen_AdminHub</field></block></value>
                          </block>
                        </next>
                      </block>
                    </next>
                  </block>
                </next>
              </block>
            </next>
          </block>
        </statement>
      </block>
    </statement>
  </block>''')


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
                    # Exclude build helper from package
                    if path.name == "build_aia.py":
                        continue
                    arc = f"{folder}/{path.relative_to(base).as_posix()}"
                    zf.write(path, arcname=arc)
        # do not include SEED_ADMIN.md or build_aia.py at zip root of aia
    zip_path.replace(OUT_AIA)
    return OUT_AIA.stat().st_size


def main():
    SRC.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / ".gitkeep").touch()

    print("Building SCM screens...")
    build_screen1()
    build_register()
    build_dashboard()
    build_detail()
    build_admin_hub()
    build_admin_add()

    print("Building BKY screens...")
    write_bky("Screen1", BKY_SCREEN1)
    # Keep existing Screen_Register.bky (already written)
    if not (SRC / "Screen_Register.bky").exists():
        raise SystemExit("Screen_Register.bky missing")
    bky_dashboard()
    bky_detail()
    bky_admin_hub()
    bky_admin_add()

    size = package_aia()
    print(f"Created {OUT_AIA} ({size} bytes)")
    files = sorted(p.relative_to(ROOT).as_posix() for p in SRC.glob("*") if p.is_file())
    print("SRC files:", ", ".join(files))


if __name__ == "__main__":
    main()
