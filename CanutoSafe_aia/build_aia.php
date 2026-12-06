<?php
/** Build CanutoSafe.aia without a Python install. Mirrors build_aia.py. */

$ROOT = __DIR__;
$SRC = $ROOT . "/src/appinventor/ai_canutosafe/CanutoSafe";
$ASSETS = $ROOT . "/assets";
$YAP = $ROOT . "/youngandroidproject";
$OUT = dirname($ROOT) . "/CanutoSafe.aia";

$FB = "https://aichatbot-aba0d-default-rtdb.firebaseio.com/";
$BUCKET = "CanutoSafe";
$AUTH = "// This source code form is made available by MIT, under the Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0) license. A copy of the CC BY-SA 3.0 license can be found here: https://creativecommons.org/licenses/by-sa/3.0/";

$NAVY = "&HFF0E2A47";
$NAVY_DARK = "&HFF081828";
$RED = "&HFFE11D48";
$BG = "&HFFF4F7FB";
$WHITE = "&HFFFFFFFF";
$MUTED = "&HFF64748B";
$TEXT = "&HFF0F172A";
$SOFT = "&HFFE2E8F0";
$GREEN = "&HFF15803D";
$AMBER = "&HFFB45309";

$NID = 0;
function reset_ids() { global $NID; $NID = 0; }
function xid() { global $NID; $NID++; return "b" . $NID; }

function T($s) {
    $s = str_replace(["&", "<", ">"], ["&amp;", "&lt;", "&gt;"], (string)$s);
    return '<block type="text" id="' . xid() . '"><field name="TEXT">' . $s . '</field></block>';
}
function N($n) { return '<block type="math_number" id="' . xid() . '"><field name="NUM">' . $n . '</field></block>'; }
function BOOL($v) { return '<block type="logic_boolean" id="' . xid() . '"><field name="BOOL">' . ($v ? "TRUE" : "FALSE") . '</field></block>'; }
function G($name) { return '<block type="lexical_variable_get" id="' . xid() . '"><mutation></mutation><field name="VAR">' . $name . '</field></block>'; }
function gv($name) { return G("global " . $name); }
function sv($name, $value) {
    return '<block type="lexical_variable_set" id="' . xid() . '"><mutation></mutation><field name="VAR">global ' . $name . '</field><value name="VALUE">' . $value . '</value></block>';
}
function chain(...$stmts) {
    $stmts = array_values(array_filter($stmts, function ($s) { return $s !== null && $s !== ""; }));
    if (!$stmts) throw new Exception("empty chain");
    $acc = $stmts[count($stmts) - 1];
    for ($i = count($stmts) - 2; $i >= 0; $i--) {
        $idx = strrpos($stmts[$i], "</block>");
        if ($idx === false) throw new Exception("chain item is not a block");
        $acc = substr($stmts[$i], 0, $idx) . "<next>" . $acc . "</next></block>";
    }
    return $acc;
}
function IF_($cond, $do, $els = null, $elseifs = []) {
    $bits = [];
    if ($elseifs || $els) {
        $attrs = [];
        if ($elseifs) $attrs[] = 'elseif="' . count($elseifs) . '"';
        if ($els) $attrs[] = 'else="1"';
        $bits[] = "<mutation " . implode(" ", $attrs) . "></mutation>";
    }
    $bits[] = '<value name="IF0">' . $cond . '</value><statement name="DO0">' . $do . '</statement>';
    $i = 1;
    foreach ($elseifs as $pair) {
        $bits[] = '<value name="IF' . $i . '">' . $pair[0] . '</value><statement name="DO' . $i . '">' . $pair[1] . '</statement>';
        $i++;
    }
    if ($els) $bits[] = '<statement name="ELSE">' . $els . '</statement>';
    return '<block type="controls_if" id="' . xid() . '">' . implode("", $bits) . '</block>';
}
function FOREACH_($var, $list, $do) {
    return '<block type="controls_forEach" id="' . xid() . '"><field name="VAR">' . $var . '</field><value name="LIST">' . $list . '</value><statement name="DO">' . $do . '</statement></block>';
}
function PROC_($name, $body) {
    return '<block type="procedures_defnoreturn" id="' . xid() . '"><mutation></mutation><field name="NAME">' . $name . '</field><statement name="STACK">' . $body . '</statement></block>';
}
function CALL_($name) {
    return '<block type="procedures_callnoreturn" id="' . xid() . '"><mutation name="' . $name . '"></mutation></block>';
}
function JOIN_($parts) {
    $vals = "";
    foreach ($parts as $i => $p) $vals .= '<value name="ADD' . $i . '">' . $p . '</value>';
    return '<block type="text_join" id="' . xid() . '"><mutation items="' . count($parts) . '"></mutation>' . $vals . '</block>';
}
function LIST_($items) {
    $vals = "";
    foreach ($items as $i => $p) $vals .= '<value name="ADD' . $i . '">' . $p . '</value>';
    return '<block type="lists_create_with" id="' . xid() . '"><mutation items="' . count($items) . '"></mutation>' . $vals . '</block>';
}
function EMPTY_() { return '<block type="lists_create_with" id="' . xid() . '"><mutation items="0"></mutation></block>'; }
function METHOD_($ctype, $inst, $method, $args) {
    $vals = "";
    foreach ($args as $i => $a) $vals .= '<value name="ARG' . $i . '">' . $a . '</value>';
    $id = xid();
    $sel = xid();
    return '<block type="component_method" id="' . $id . '"><mutation component_type="' . $ctype . '" method_name="' . $method . '" is_generic="false" instance_name="' . $inst . '"></mutation><field name="COMPONENT_SELECTOR" id="' . $sel . '" decomposable="false">' . $inst . '</field>' . $vals . '</block>';
}
function GETP($ctype, $inst, $prop) {
    $id = xid(); $c = xid(); $p = xid();
    return '<block type="component_set_get" id="' . $id . '"><mutation component_type="' . $ctype . '" set_or_get="get" property_name="' . $prop . '" is_generic="false" instance_name="' . $inst . '"></mutation><field name="COMPONENT_SELECTOR" id="' . $c . '" decomposable="false">' . $inst . '</field><field name="PROP" id="' . $p . '" decomposable="false">' . $prop . '</field></block>';
}
function SETP($ctype, $inst, $prop, $value) {
    $id = xid(); $c = xid(); $p = xid();
    return '<block type="component_set_get" id="' . $id . '"><mutation component_type="' . $ctype . '" set_or_get="set" property_name="' . $prop . '" is_generic="false" instance_name="' . $inst . '"></mutation><field name="COMPONENT_SELECTOR" id="' . $c . '" decomposable="false">' . $inst . '</field><field name="PROP" id="' . $p . '" decomposable="false">' . $prop . '</field><value name="VALUE">' . $value . '</value></block>';
}
function EVENT_($ctype, $inst, $ev, $body) {
    $id = xid(); $c = xid();
    return '<block type="component_event" id="' . $id . '" inline="false"><mutation component_type="' . $ctype . '" is_generic="false" instance_name="' . $inst . '" event_name="' . $ev . '"></mutation><field name="COMPONENT_SELECTOR" id="' . $c . '" decomposable="false">' . $inst . '</field><statement name="DO">' . $body . '</statement></block>';
}
function GLOBAL_($name, $value) {
    return '<block type="global_declaration" id="' . xid() . '"><field name="NAME">' . $name . '</field><value name="VALUE">' . $value . '</value></block>';
}
function OPEN_($screen) {
    return '<block type="controls_openAnotherScreen" id="' . xid() . '"><value name="SCREEN">' . T($screen) . '</value></block>';
}
function AND_($a, $b) { return '<block type="logic_operation" id="' . xid() . '"><field name="OP">AND</field><value name="A">' . $a . '</value><value name="B">' . $b . '</value></block>'; }
function OR_($a, $b) { return '<block type="logic_operation" id="' . xid() . '"><field name="OP">OR</field><value name="A">' . $a . '</value><value name="B">' . $b . '</value></block>'; }
function NOT_($a) { return '<block type="logic_negate" id="' . xid() . '"><value name="BOOL">' . $a . '</value></block>'; }
function EMPTY_TEXT($v) { return '<block type="text_isEmpty" id="' . xid() . '"><value name="VALUE">' . $v . '</value></block>'; }
function CMP($op, $a, $b) { return '<block type="text_compare" id="' . xid() . '"><field name="OP">' . $op . '</field><value name="TEXT1">' . $a . '</value><value name="TEXT2">' . $b . '</value></block>'; }
function MCMP($op, $a, $b) { return '<block type="math_compare" id="' . xid() . '"><field name="OP">' . $op . '</field><value name="A">' . $a . '</value><value name="B">' . $b . '</value></block>'; }
function ITEM_($list, $num) { return '<block type="lists_select_item" id="' . xid() . '"><value name="LIST">' . $list . '</value><value name="NUM">' . $num . '</value></block>'; }
function LENGTH_($list) { return '<block type="lists_length" id="' . xid() . '"><value name="LIST">' . $list . '</value></block>'; }
function ADDITEMS($list, $item) { return '<block type="lists_add_items" id="' . xid() . '"><mutation items="1"></mutation><value name="LIST">' . $list . '</value><value name="ITEM0">' . $item . '</value></block>'; }
function REPLACEITEM($list, $num, $item) { return '<block type="lists_replace_item" id="' . xid() . '"><value name="LIST">' . $list . '</value><value name="NUM">' . $num . '</value><value name="ITEM">' . $item . '</value></block>'; }
function NOW_() { return METHOD_("Clock", "Clock1", "Now", []); }
function FORMAT_DATE($instant) { return METHOD_("Clock", "Clock1", "FormatDate", [$instant, T("MMM d, yyyy")]); }
function FORMAT_TIME($instant) { return METHOD_("Clock", "Clock1", "FormatTime", [$instant]); }
function FB_GET($tag, $default) { return METHOD_("FirebaseDB", "FirebaseDB1", "GetValue", [$tag, $default]); }
function FB_STORE($tag, $value) { return METHOD_("FirebaseDB", "FirebaseDB1", "StoreValue", [$tag, $value]); }
function TINY($key, $default = "") { return METHOD_("TinyDB", "TinyDB1", "GetValue", [T($key), T($default)]); }
function TINY_STORE($key, $value) { return METHOD_("TinyDB", "TinyDB1", "StoreValue", [T($key), $value]); }
function ALERT_($msg) { return METHOD_("Notifier", "Notifier1", "ShowAlert", [$msg]); }
function LABEL_($inst, $value) { return SETP("Label", $inst, "Text", $value); }
function TXT($inst) { return GETP("TextBox", $inst, "Text"); }
function PTXT($inst) { return GETP("PasswordTextBox", $inst, "Text"); }
function IS_LIST($v) { return '<block type="lists_is_list" id="' . xid() . '"><value name="ITEM">' . $v . '</value></block>'; }
function DOWNCASE($v) { return '<block type="text_changeCase" id="' . xid() . '"><field name="OP">DOWNCASE</field><value name="TEXT">' . $v . '</value></block>'; }
function CONTAINS_($text, $piece) { return '<block type="text_contains" id="' . xid() . '"><mutation mode="CONTAINS"></mutation><field name="OP">CONTAINS</field><value name="TEXT">' . $text . '</value><value name="PIECE">' . $piece . '</value></block>'; }
function user_tag($prefix) { return JOIN_([T($prefix), gv("pendingUser")]); }
function when_stamp() { return JOIN_([FORMAT_DATE(NOW_()), T(" "), FORMAT_TIME(NOW_())]); }
function maps_link($lat, $lng) { return JOIN_([T("https://maps.google.com/?q="), $lat, T(","), $lng]); }
function help_message() { return JOIN_([T("Need help. This is my location: "), maps_link(gv("lat"), gv("lng"))]); }

$uidn = 0;
function uid() { global $uidn; $uidn--; return (string)$uidn; }
function reset_uid() { global $uidn; $uidn = 0; }

function pad($h = 12) {
    return ['$Name' => 'pad' . uid(), '$Type' => 'Label', '$Version' => '6', 'Height' => (string)$h, 'Text' => '', 'Uuid' => uid()];
}
function label($name, $text, $bold = false, $size = 14, $color = null, $align = "0") {
    global $TEXT;
    if ($color === null) $color = $TEXT;
    $d = ['$Name' => $name, '$Type' => 'Label', '$Version' => '6', 'FontSize' => (string)$size, 'Text' => $text, 'TextColor' => $color, 'Width' => '-2', 'Uuid' => uid()];
    if ($bold) $d['FontBold'] = 'True';
    if ($align !== '0') $d['TextAlignment'] = $align;
    return $d;
}
function btn($name, $text, $bg, $fg, $size = 16, $height = null) {
    $d = ['$Name' => $name, '$Type' => 'Button', '$Version' => '8', 'BackgroundColor' => $bg, 'FontBold' => 'True', 'FontSize' => (string)$size, 'Shape' => '1', 'Text' => $text, 'TextColor' => $fg, 'Width' => '-2', 'Uuid' => uid()];
    if ($height) $d['Height'] = (string)$height;
    return $d;
}
function textbox($name, $hint, $password = false) {
    global $WHITE, $TEXT;
    return ['$Name' => $name, '$Type' => $password ? 'PasswordTextBox' : 'TextBox', '$Version' => $password ? '8' : '15', 'BackgroundColor' => $WHITE, 'Hint' => $hint, 'TextColor' => $TEXT, 'Width' => '-2', 'Uuid' => uid()];
}
function card($name, $kids, $bg) {
    return ['$Name' => $name, '$Type' => 'VerticalArrangement', '$Version' => '4', 'AlignHorizontal' => '3', 'BackgroundColor' => $bg, 'Width' => '-2', 'Uuid' => uid(), '$Components' => $kids];
}
function gadgets() {
    global $FB, $BUCKET;
    return [
        ['$Name' => 'FirebaseDB1', '$Type' => 'FirebaseDB', '$Version' => '3', 'FirebaseURL' => $FB, 'ProjectBucket' => $BUCKET, 'Uuid' => uid()],
        ['$Name' => 'TinyDB1', '$Type' => 'TinyDB', '$Version' => '3', 'Namespace' => 'CanutoSafe', 'Uuid' => uid()],
        ['$Name' => 'Notifier1', '$Type' => 'Notifier', '$Version' => '7', 'Uuid' => uid()],
    ];
}
function scm($name, $title, $components) {
    global $SRC, $AUTH, $BG;
    $props = ['$Name' => $name, '$Type' => 'Form', '$Version' => '32', 'AppName' => 'CanutoSafe', 'Title' => $title, 'AlignHorizontal' => '3', 'BackgroundColor' => $BG, 'Scrollable' => 'True', 'Uuid' => '0', '$Components' => $components];
    $doc = ['authStatement' => $AUTH, 'YaVersion' => '237', 'Source' => 'Form', 'Properties' => $props];
    file_put_contents($SRC . "/$name.scm", "#|\n\$JSON\n" . json_encode($doc, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . "\n|#");
}
function write_bky($name, $blocks) {
    global $SRC;
    $body = '<xml xmlns="http://www.w3.org/1999/xhtml">' . "\n" . implode("\n", $blocks) . "\n" . '<yacodeblocks xmlns="https://appinventor.mit.edu/ns/project/" ya-version="237" language-version="39"></yacodeblocks>' . "\n</xml>\n";
    file_put_contents($SRC . "/$name.bky", $body);
}

function build_screens() {
    global $NAVY, $NAVY_DARK, $RED, $WHITE, $MUTED, $TEXT, $SOFT, $GREEN, $AMBER;
    reset_uid();
    scm("Screen1", "CanutoSafe", array_merge([
        pad(28),
        label("lblBrand", "CanutoSafe", true, 32, $NAVY, "1"),
        label("lblTag", "Emergency button", false, 14, $MUTED, "1"),
        pad(16),
        card("Card", [
            pad(16),
            label("lblWelcome", "Sign in", true, 22, $TEXT, "1"),
            label("lblHint", "Register first. Admin is seeded: admin / admin123", false, 12, $MUTED, "1"),
            pad(12),
            label("lblUser", "USERNAME", true, 11, $MUTED),
            textbox("txtUsername", "your username"),
            pad(8),
            label("lblPass", "PASSWORD", true, 11, $MUTED),
            textbox("txtPassword", "your password", true),
            pad(14),
            btn("btnLogin", "Login", $NAVY, $WHITE),
            pad(8),
            btn("btnGoRegister", "Create account", $SOFT, $NAVY_DARK, 14),
            pad(8),
            label("lblStatus", "", false, 12, $RED, "1"),
            pad(12),
        ], $WHITE),
    ], gadgets()));

    reset_uid();
    scm("Screen_Register", "Register", array_merge([
        pad(20),
        label("lblBrand", "Create account", true, 28, $NAVY, "1"),
        label("lblSub", "Normal users register here. Admin is already seeded.", false, 13, $MUTED, "1"),
        pad(12),
        card("Card", [
            pad(14),
            label("lblUser", "USERNAME", true, 11, $MUTED),
            textbox("txtUsername", "simple username"),
            pad(8),
            label("lblName", "FULL NAME", true, 11, $MUTED),
            textbox("txtFullName", "name shown to admin"),
            pad(8),
            label("lblPhone", "EMERGENCY NUMBER", true, 11, $MUTED),
            textbox("txtPhone", "09xxxxxxxxx"),
            pad(8),
            label("lblPass", "PASSWORD", true, 11, $MUTED),
            textbox("txtPassword", "choose a password", true),
            pad(8),
            label("lblPass2", "CONFIRM PASSWORD", true, 11, $MUTED),
            textbox("txtPassword2", "repeat password", true),
            pad(14),
            btn("btnRegister", "Register", $NAVY, $WHITE),
            pad(8),
            btn("btnBack", "Back to login", $WHITE, $NAVY, 14),
            pad(8),
            label("lblStatus", "", false, 12, $RED, "1"),
            pad(12),
        ], $WHITE),
    ], gadgets()));

    reset_uid();
    scm("Screen_SOS", "SOS", array_merge([
        card("Header", [
            pad(14),
            label("lblBrand", "CanutoSafe", true, 22, $WHITE, "1"),
            label("lblHello", "Hello", false, 14, $SOFT, "1"),
            pad(10),
        ], $NAVY),
        pad(16),
        label("lblPhone", "Emergency contact", false, 14, $TEXT, "1"),
        label("lblLocation", "Last location: waiting for GPS", false, 13, $MUTED, "1"),
        pad(18),
        btn("btnAllow", "Allow location and SMS", $NAVY, $WHITE, 15),
        pad(8),
        btn("btnSOS", "SOS", $RED, $WHITE, 32, 150),
        pad(8),
        label("lblHint", "Tap Allow location and SMS. A popup will ask you to enable them.", false, 12, $MUTED, "1"),
        pad(8),
        label("lblStatus", "", false, 13, $NAVY, "1"),
        pad(16),
        btn("btnLogout", "Logout", $WHITE, $NAVY, 14),
        ['$Name' => 'LocationSensor1', '$Type' => 'LocationSensor', '$Version' => '3', 'TimeInterval' => '1000', 'Uuid' => uid()],
        ['$Name' => 'Texting1', '$Type' => 'Texting', '$Version' => '5', 'GoogleVoiceEnabled' => 'False', 'ReceivingEnabled' => '1', 'Uuid' => uid()],
        ['$Name' => 'Clock1', '$Type' => 'Clock', '$Version' => '4', 'TimerEnabled' => 'False', 'TimerInterval' => '12000', 'Uuid' => uid()],
    ], gadgets()));

    reset_uid();
    scm("Screen_Admin", "Admin", array_merge([
        card("Header", [
            pad(14),
            label("lblBrand", "Admin dashboard", true, 22, $WHITE, "1"),
            label("lblLive", "New SOS alerts show up here", false, 13, $SOFT, "1"),
            pad(10),
        ], $NAVY_DARK),
        pad(10),
        label("lblEmpty", "No SOS alerts yet.", false, 13, $MUTED, "1"),
        ['$Name' => 'lstAlerts', '$Type' => 'ListView', '$Version' => '11', 'BackgroundColor' => $WHITE, 'Height' => '280', 'TextColor' => $TEXT, 'TextSize' => '14', 'Width' => '-2', 'Uuid' => uid()],
        pad(8),
        label("lblDetail", "Select an alert", false, 14, $TEXT, "1"),
        pad(8),
        btn("btnMap", "Open map", $NAVY, $WHITE, 14),
        pad(6),
        btn("btnResponding", "Mark responding", $AMBER, $WHITE, 14),
        pad(6),
        btn("btnResolved", "Mark resolved", $GREEN, $WHITE, 14),
        pad(6),
        btn("btnRefresh", "Refresh", $SOFT, $NAVY_DARK, 14),
        pad(6),
        btn("btnLogout", "Logout", $WHITE, $NAVY, 14),
        ['$Name' => 'ActivityStarter1', '$Type' => 'ActivityStarter', '$Version' => '6', 'Action' => 'android.intent.action.VIEW', 'Uuid' => uid()],
    ], gadgets()));
}

function refresh_body() {
    return chain(
        sv("lines", EMPTY_()),
        FOREACH_("alertRow", gv("alerts"), ADDITEMS(gv("lines"), JOIN_([
            ITEM_(G("alertRow"), N(1)), T(" | "), ITEM_(G("alertRow"), N(2)), T(" | "), ITEM_(G("alertRow"), N(5)),
        ]))),
        SETP("ListView", "lstAlerts", "Elements", gv("lines")),
        IF_(MCMP("EQ", LENGTH_(gv("alerts")), N(0)), LABEL_("lblEmpty", T("No SOS alerts yet.")), LABEL_("lblEmpty", T("")))
    );
}
function mark_status($status) {
    return IF_(
        MCMP("LT", GETP("ListView", "lstAlerts", "SelectionIndex"), N(1)),
        ALERT_(T("Select an alert first")),
        chain(
            sv("one", ITEM_(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex"))),
            REPLACEITEM(gv("one"), N(5), T($status)),
            REPLACEITEM(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex"), gv("one")),
            FB_STORE(T("alerts"), gv("alerts")),
            CALL_("refreshList")
        )
    );
}
function selected_alert() { return ITEM_(gv("alerts"), GETP("ListView", "lstAlerts", "SelectionIndex")); }
function load_alerts() {
    return chain(
        IF_(IS_LIST(G("value")), sv("alerts", G("value")), sv("alerts", EMPTY_())),
        CALL_("refreshList")
    );
}

function bky_screen1() {
    reset_ids();
    $login = IF_(
        AND_(CMP("EQUAL", gv("phase"), T("pass")), CMP("EQUAL", G("tag"), user_tag("pass_"))),
        IF_(
            EMPTY_TEXT(G("value")),
            ALERT_(T("Register first. That account does not exist.")),
            IF_(
                NOT_(CMP("EQUAL", G("value"), PTXT("txtPassword"))),
                ALERT_(T("Wrong password")),
                chain(sv("phase", T("role")), FB_GET(user_tag("role_"), T("user")))
            )
        ),
        null,
        [
            [
                AND_(CMP("EQUAL", gv("phase"), T("role")), CMP("EQUAL", G("tag"), user_tag("role_"))),
                chain(
                    sv("savedRole", G("value")),
                    IF_(
                        CMP("EQUAL", gv("savedRole"), T("admin")),
                        chain(TINY_STORE("username", gv("pendingUser")), TINY_STORE("role", T("admin")), OPEN_("Screen_Admin")),
                        chain(sv("phase", T("phone")), FB_GET(user_tag("phone_"), T("")))
                    )
                ),
            ],
            [
                AND_(CMP("EQUAL", gv("phase"), T("phone")), CMP("EQUAL", G("tag"), user_tag("phone_"))),
                chain(TINY_STORE("emergencyNumber", G("value")), sv("phase", T("name")), FB_GET(user_tag("name_"), T(""))),
            ],
            [
                AND_(CMP("EQUAL", gv("phase"), T("name")), CMP("EQUAL", G("tag"), user_tag("name_"))),
                chain(
                    TINY_STORE("fullName", G("value")),
                    TINY_STORE("username", gv("pendingUser")),
                    TINY_STORE("role", T("user")),
                    OPEN_("Screen_SOS")
                ),
            ],
        ]
    );
    write_bky("Screen1", [
        GLOBAL_("pendingUser", T("")),
        GLOBAL_("phase", T("")),
        GLOBAL_("savedRole", T("user")),
        EVENT_("Form", "Screen1", "Initialize", chain(
            sv("phase", T("")),
            FB_STORE(T("pass_admin"), T("admin123")),
            FB_STORE(T("role_admin"), T("admin")),
            LABEL_("lblStatus", T("Admin is seeded. Users must register first."))
        )),
        EVENT_("Button", "btnGoRegister", "Click", OPEN_("Screen_Register")),
        EVENT_("Button", "btnLogin", "Click", IF_(
            OR_(EMPTY_TEXT(TXT("txtUsername")), EMPTY_TEXT(PTXT("txtPassword"))),
            ALERT_(T("Enter username and password")),
            chain(
                sv("pendingUser", TXT("txtUsername")),
                sv("phase", T("pass")),
                LABEL_("lblStatus", T("Checking...")),
                FB_GET(user_tag("pass_"), T(""))
            )
        )),
        EVENT_("FirebaseDB", "FirebaseDB1", "GotValue", $login),
    ]);
}

function bky_register() {
    reset_ids();
    $filled = OR_(EMPTY_TEXT(TXT("txtUsername")), OR_(EMPTY_TEXT(TXT("txtFullName")), OR_(EMPTY_TEXT(TXT("txtPhone")), OR_(EMPTY_TEXT(PTXT("txtPassword")), EMPTY_TEXT(PTXT("txtPassword2"))))));
    write_bky("Screen_Register", [
        GLOBAL_("pendingUser", T("")),
        EVENT_("Button", "btnBack", "Click", OPEN_("Screen1")),
        EVENT_("Button", "btnRegister", "Click", IF_(
            $filled,
            ALERT_(T("Fill all fields")),
            chain(
                sv("pendingUser", TXT("txtUsername")),
                LABEL_("lblStatus", T("Checking username...")),
                FB_GET(user_tag("pass_"), T(""))
            ),
            [
                [CMP("EQUAL", DOWNCASE(TXT("txtUsername")), T("admin")), ALERT_(T("Username admin is reserved. The admin account is already seeded."))],
                [NOT_(CMP("EQUAL", PTXT("txtPassword"), PTXT("txtPassword2"))), ALERT_(T("Passwords do not match"))],
                [CONTAINS_(TXT("txtUsername"), T(" ")), ALERT_(T("Username cannot contain spaces"))],
            ]
        )),
        EVENT_("FirebaseDB", "FirebaseDB1", "GotValue", IF_(
            CMP("EQUAL", G("tag"), user_tag("pass_")),
            IF_(
                NOT_(EMPTY_TEXT(G("value"))),
                ALERT_(T("That username is already registered. Please login.")),
                chain(
                    FB_STORE(user_tag("pass_"), PTXT("txtPassword")),
                    FB_STORE(user_tag("role_"), T("user")),
                    FB_STORE(user_tag("name_"), TXT("txtFullName")),
                    FB_STORE(user_tag("phone_"), TXT("txtPhone")),
                    ALERT_(T("Registered. Please login.")),
                    OPEN_("Screen1")
                )
            )
        )),
    ]);
}

function bky_sos() {
    reset_ids();
    $show = chain(
        sv("lat", GETP("LocationSensor", "LocationSensor1", "Latitude")),
        sv("lng", GETP("LocationSensor", "LocationSensor1", "Longitude")),
        sv("haveFix", BOOL(true)),
        LABEL_("lblLocation", JOIN_([T("Last location: "), gv("lat"), T(", "), gv("lng")]))
    );
    $send = chain(
        sv("sending", BOOL(true)),
        sv("waitingSend", BOOL(false)),
        SETP("Texting", "Texting1", "PhoneNumber", TINY("emergencyNumber", "")),
        SETP("Texting", "Texting1", "Message", help_message()),
        METHOD_("Texting", "Texting1", "SendMessageDirect", []),
        sv("newAlert", LIST_([
            TINY("fullName", "User"),
            when_stamp(),
            gv("lat"),
            gv("lng"),
            T("New"),
            TINY("emergencyNumber", ""),
        ])),
        sv("phase", T("append")),
        SETP("Clock", "Clock1", "TimerEnabled", BOOL(true)),
        FB_GET(T("alerts"), EMPTY_()),
        LABEL_("lblStatus", T("Sending help text..."))
    );
    write_bky("Screen_SOS", [
        GLOBAL_("lat", N(0)),
        GLOBAL_("lng", N(0)),
        GLOBAL_("haveFix", BOOL(false)),
        GLOBAL_("waitingSend", BOOL(false)),
        GLOBAL_("sending", BOOL(false)),
        GLOBAL_("phase", T("")),
        GLOBAL_("newAlert", EMPTY_()),
        GLOBAL_("alerts", EMPTY_()),
        GLOBAL_("smsReady", BOOL(false)),
        GLOBAL_("pendingSend", BOOL(false)),
        GLOBAL_("retriedLocation", BOOL(false)),
        GLOBAL_("retriedSms", BOOL(false)),
        PROC_("sendHelp", $send),
        EVENT_("Form", "Screen_SOS", "Initialize", chain(
            sv("sending", BOOL(false)),
            sv("waitingSend", BOOL(false)),
            sv("haveFix", BOOL(false)),
            sv("phase", T("")),
            sv("smsReady", BOOL(false)),
            sv("pendingSend", BOOL(false)),
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(false)),
            IF_(
                EMPTY_TEXT(TINY("username", "")),
                OPEN_("Screen1"),
                chain(
                    LABEL_("lblHello", JOIN_([T("Hello, "), TINY("fullName", "User")])),
                    LABEL_("lblPhone", JOIN_([T("Emergency contact: "), TINY("emergencyNumber", "")])),
                    LABEL_("lblStatus", T("Tap Allow location and SMS."))
                )
            )
        )),
        EVENT_("Button", "btnAllow", "Click", METHOD_("Notifier", "Notifier1", "ShowChooseDialog", [
            T("Allow location and SMS so this app can send your location in a help text?"),
            T("Enable permissions"),
            T("Allow"),
            T("Not now"),
            BOOL(false),
        ])),
        EVENT_("Notifier", "Notifier1", "AfterChoosing", IF_(
            CMP("EQUAL", G("choice"), T("Allow")),
            chain(
                sv("retriedLocation", BOOL(false)),
                sv("retriedSms", BOOL(false)),
                LABEL_("lblStatus", T("Please tap Allow for location.")),
                METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")])
            ),
            LABEL_("lblStatus", T("Permissions were not enabled."))
        )),
        EVENT_("Form", "Screen_SOS", "PermissionGranted", IF_(
            CONTAINS_(G("permissionName"), T("LOCATION")),
            chain(
                SETP("LocationSensor", "LocationSensor1", "Enabled", BOOL(true)),
                IF_(GETP("LocationSensor", "LocationSensor1", "HasLongitude"), $show),
                LABEL_("lblStatus", T("Please tap Allow for SMS.")),
                METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")])
            ),
            IF_(
                CONTAINS_(G("permissionName"), T("SMS")),
                chain(
                    sv("smsReady", BOOL(true)),
                    LABEL_("lblStatus", T("Location and SMS are allowed.")),
                    IF_(
                        gv("pendingSend"),
                        chain(
                            sv("pendingSend", BOOL(false)),
                            IF_(gv("haveFix"), CALL_("sendHelp"), chain(
                                sv("waitingSend", BOOL(true)),
                                LABEL_("lblStatus", T("Getting your last location..."))
                            ))
                        )
                    )
                )
            )
        )),
        EVENT_("Form", "Screen_SOS", "PermissionDenied", IF_(
            CONTAINS_(G("permissionName"), T("LOCATION")),
            IF_(
                gv("retriedLocation"),
                ALERT_(T("Location is needed for SOS. Open the app again and tap Allow.")),
                chain(
                    sv("retriedLocation", BOOL(true)),
                    ALERT_(T("Please tap Allow so the help text can include your location.")),
                    METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")])
                )
            ),
            IF_(
                CONTAINS_(G("permissionName"), T("SMS")),
                IF_(
                    gv("retriedSms"),
                    ALERT_(T("SMS is needed to text your emergency contact. Open the app again and tap Allow.")),
                    chain(
                        sv("retriedSms", BOOL(true)),
                        ALERT_(T("Please tap Allow so the app can send the help text.")),
                        METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")])
                    )
                )
            )
        )),
        EVENT_("LocationSensor", "LocationSensor1", "LocationChanged", chain(
            sv("lat", G("latitude")),
            sv("lng", G("longitude")),
            sv("haveFix", BOOL(true)),
            LABEL_("lblLocation", JOIN_([T("Last location: "), gv("lat"), T(", "), gv("lng")])),
            IF_(gv("waitingSend"), chain(
                sv("waitingSend", BOOL(false)),
                IF_(
                    gv("smsReady"),
                    CALL_("sendHelp"),
                    chain(
                        sv("pendingSend", BOOL(true)),
                        LABEL_("lblStatus", T("Please tap Allow for SMS.")),
                        METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")])
                    )
                )
            ))
        )),
        EVENT_("Button", "btnSOS", "Click", IF_(
            EMPTY_TEXT(TINY("emergencyNumber", "")),
            ALERT_(T("No emergency number. Register first.")),
            CALL_("sendHelp"),
            [
                [gv("sending"), ALERT_(T("Please wait. The help text is still sending."))],
                [NOT_(gv("haveFix")), chain(
                    sv("waitingSend", BOOL(true)),
                    LABEL_("lblStatus", T("Getting your last location...")),
                    METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.ACCESS_FINE_LOCATION")])
                )],
                [NOT_(gv("smsReady")), chain(
                    sv("pendingSend", BOOL(true)),
                    LABEL_("lblStatus", T("Please tap Allow for SMS.")),
                    METHOD_("Form", "Screen_SOS", "AskForPermission", [T("android.permission.SEND_SMS")])
                )],
            ]
        )),
        EVENT_("FirebaseDB", "FirebaseDB1", "GotValue", IF_(
            AND_(CMP("EQUAL", gv("phase"), T("append")), CMP("EQUAL", G("tag"), T("alerts"))),
            chain(
                sv("phase", T("")),
                SETP("Clock", "Clock1", "TimerEnabled", BOOL(false)),
                IF_(IS_LIST(G("value")), sv("alerts", G("value")), sv("alerts", EMPTY_())),
                ADDITEMS(gv("alerts"), gv("newAlert")),
                FB_STORE(T("alerts"), gv("alerts")),
                sv("sending", BOOL(false)),
                LABEL_("lblStatus", T("Help text sent. Admin was notified.")),
                ALERT_(T("Help text sent. Admin was notified."))
            )
        )),
        EVENT_("Clock", "Clock1", "Timer", chain(
            SETP("Clock", "Clock1", "TimerEnabled", BOOL(false)),
            sv("sending", BOOL(false)),
            LABEL_("lblStatus", T("Text sent from this phone. Admin list updates when internet is on."))
        )),
        EVENT_("Button", "btnLogout", "Click", chain(METHOD_("TinyDB", "TinyDB1", "ClearAll", []), OPEN_("Screen1"))),
    ]);
}

function bky_admin() {
    reset_ids();
    write_bky("Screen_Admin", [
        GLOBAL_("alerts", EMPTY_()),
        GLOBAL_("lines", EMPTY_()),
        GLOBAL_("one", EMPTY_()),
        PROC_("refreshList", refresh_body()),
        EVENT_("Form", "Screen_Admin", "Initialize", IF_(
            NOT_(CMP("EQUAL", TINY("role", ""), T("admin"))),
            OPEN_("Screen1"),
            FB_GET(T("alerts"), EMPTY_())
        )),
        EVENT_("FirebaseDB", "FirebaseDB1", "GotValue", IF_(CMP("EQUAL", G("tag"), T("alerts")), load_alerts())),
        EVENT_("FirebaseDB", "FirebaseDB1", "DataChanged", IF_(CMP("EQUAL", G("tag"), T("alerts")), load_alerts())),
        EVENT_("Button", "btnRefresh", "Click", FB_GET(T("alerts"), EMPTY_())),
        EVENT_("ListView", "lstAlerts", "AfterPicking", chain(
            sv("one", selected_alert()),
            LABEL_("lblDetail", JOIN_([
                T("Name: "), ITEM_(gv("one"), N(1)),
                T("\nTime: "), ITEM_(gv("one"), N(2)),
                T("\nLocation: "), maps_link(ITEM_(gv("one"), N(3)), ITEM_(gv("one"), N(4))),
                T("\nTexted: "), ITEM_(gv("one"), N(6)),
                T("\nStatus: "), ITEM_(gv("one"), N(5)),
            ]))
        )),
        EVENT_("Button", "btnMap", "Click", IF_(
            MCMP("LT", GETP("ListView", "lstAlerts", "SelectionIndex"), N(1)),
            ALERT_(T("Select an alert first")),
            chain(
                sv("one", selected_alert()),
                SETP("ActivityStarter", "ActivityStarter1", "DataUri", maps_link(ITEM_(gv("one"), N(3)), ITEM_(gv("one"), N(4)))),
                METHOD_("ActivityStarter", "ActivityStarter1", "StartActivity", [])
            )
        )),
        EVENT_("Button", "btnResponding", "Click", mark_status("Responding")),
        EVENT_("Button", "btnResolved", "Click", mark_status("Resolved")),
        EVENT_("Button", "btnLogout", "Click", chain(METHOD_("TinyDB", "TinyDB1", "ClearAll", []), OPEN_("Screen1"))),
    ]);
}

function component_names($scm) {
    $raw = trim(explode("|#", explode('$JSON', $scm, 2)[1], 2)[0]);
    $doc = json_decode($raw, true);
    $found = [$doc["Properties"]['$Name'] => true];
    $walk = function ($items) use (&$walk, &$found) {
        foreach ($items as $comp) {
            $found[$comp['$Name']] = true;
            if (!empty($comp['$Components'])) $walk($comp['$Components']);
        }
    };
    $walk($doc["Properties"]['$Components']);
    return $found;
}

function validate() {
    global $SRC;
    $expected = ["Screen1", "Screen_Register", "Screen_SOS", "Screen_Admin"];
    foreach ($expected as $stem) {
        $scm = file_get_contents("$SRC/$stem.scm");
        $names = component_names($scm);
        $bky = file_get_contents("$SRC/$stem.bky");
        $doc = new DOMDocument();
        if (!$doc->loadXML($bky)) throw new Exception("$stem XML failed");
        if (preg_match_all('/instance_name="([^"]+)"/', $bky, $m)) {
            foreach ($m[1] as $inst) {
                if (!isset($names[$inst])) throw new Exception("$stem missing component $inst");
            }
        }
        preg_match_all('/<field name="NAME">([^<]+)<\/field>/', $bky, $defs);
        preg_match_all('/<mutation name="([^"]+)"/', $bky, $calls);
        $defset = array_flip($defs[1]);
        foreach ($calls[1] as $call) {
            if (!isset($defset[$call])) throw new Exception("$stem missing procedure $call");
        }
        if (preg_match_all('/id="([^"]+)"/', $bky, $ids)) {
            $counts = array_count_values($ids[1]);
            foreach ($counts as $id => $count) {
                if ($count > 1) throw new Exception("$stem duplicate id $id");
            }
        }
        if (preg_match_all('/controls_openAnotherScreen[\s\S]*?<field name="TEXT">([^<]+)<\/field>/', $bky, $screens)) {
            foreach ($screens[1] as $screen) {
                if (!in_array($screen, $expected, true)) throw new Exception("$stem opens unknown $screen");
            }
        }
    }
}

function package_aia() {
    global $ROOT, $ASSETS, $YAP, $OUT;
    if (!is_dir($ASSETS)) mkdir($ASSETS, 0777, true);
    file_put_contents($ASSETS . "/.gitkeep", "");
    if (!is_dir($YAP)) mkdir($YAP, 0777, true);
    file_put_contents($YAP . "/project.properties", implode("\n", [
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
    ]));
    return 0;
}

if (!is_dir($SRC)) mkdir($SRC, 0777, true);
build_screens();
bky_screen1();
bky_register();
bky_sos();
bky_admin();
validate();
$size = package_aia();
echo "Created $OUT ($size bytes)\n";
