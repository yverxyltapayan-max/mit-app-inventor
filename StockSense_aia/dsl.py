# -*- coding: utf-8 -*-
"""Small Blockly XML builder for MIT App Inventor YaVersion 208."""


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
    s = str(s)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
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


def SET(var, value):
    return (
        '<block type="lexical_variable_set" id="%s"><mutation></mutation>'
        '<field name="VAR">%s</field><value name="VALUE">%s</value></block>' % (xid(), var, value)
    )


def sv(name, value):
    return SET("global " + name, value)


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


def ROUND(a):
    return '<block type="math_round" id="%s"><field name="OP">ROUND</field><value name="NUM">%s</value></block>' % (
        xid(), a
    )


def SPLIT(text, at):
    return (
        '<block type="text_split" id="%s"><mutation mode="SPLIT"></mutation><field name="OP">SPLIT</field>'
        '<value name="TEXT">%s</value><value name="AT">%s</value></block>' % (xid(), text, at)
    )


def CONTAINS(text, piece):
    return (
        '<block type="text_contains" id="%s"><mutation mode="CONTAINS"></mutation><field name="OP">CONTAINS</field>'
        '<value name="TEXT">%s</value><value name="PIECE">%s</value></block>' % (xid(), text, piece)
    )


def REPLACE(text, seg, rep):
    return (
        '<block type="text_replace_all" id="%s"><value name="TEXT">%s</value>'
        '<value name="SEGMENT">%s</value><value name="REPLACEMENT">%s</value></block>'
        % (xid(), text, seg, rep)
    )


def STARTS(text, piece):
    return '<block type="text_starts_at" id="%s"><value name="TEXT">%s</value><value name="PIECE">%s</value></block>' % (
        xid(), text, piece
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


def NOW():
    return METHOD("Clock", "Clock1", "Now", [])


def FORMAT_DATE(instant, pattern):
    return METHOD("Clock", "Clock1", "FormatDate", [instant, T(pattern)])


def ADD_DAYS(instant, days):
    return METHOD("Clock", "Clock1", "AddDays", [instant, days])


def FORMAT_TIME(instant):
    # FormatTime takes only the instant. A second pattern socket makes the blocks editor refuse to load.
    return METHOD("Clock", "Clock1", "FormatTime", [instant])


def FB_GET(tag, default):
    return METHOD("FirebaseDB", "FirebaseDB1", "GetValue", [tag, default])


def FB_STORE(tag, value):
    return METHOD("FirebaseDB", "FirebaseDB1", "StoreValue", [tag, value])


def TINY(key, default=""):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), T(default)])


def TINY_LIST(key):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), EMPTY()])


def TINY_NUM(key, default):
    return METHOD("TinyDB", "TinyDB1", "GetValue", [T(key), N(default)])


def TINY_STORE(key, value):
    return METHOD("TinyDB", "TinyDB1", "StoreValue", [T(key), value])


def ALERT(msg_xml):
    return METHOD("Notifier", "Notifier1", "ShowAlert", [msg_xml])


def LABEL(inst, value):
    return SETP("Label", inst, "Text", value)


def TXT(inst):
    return GETP("TextBox", inst, "Text")


def PTXT(inst):
    return GETP("PasswordTextBox", inst, "Text")
