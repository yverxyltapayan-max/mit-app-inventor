# -*- coding: utf-8 -*-
"""Generate StockSense AI and package StockSense.aia."""

import json
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from data import self_check
from ops import build_ops
from screens import build_all
from ui import ASSETS, OUT_AIA, ROOT, SRC, YAP

ICON_SRC = Path(r"C:\Users\JY-PC\.cursor\projects\c-Users-JY-PC-Desktop-MIT\assets\stocksense_icon.png")
LOGO_SRC = Path(r"C:\Users\JY-PC\.cursor\projects\c-Users-JY-PC-Desktop-MIT\assets\stocksense_logo.png")


def copy_assets():
    ASSETS.mkdir(parents=True, exist_ok=True)
    if not ICON_SRC.exists() or not LOGO_SRC.exists():
        raise SystemExit("Icon or logo PNG is missing")
    shutil.copyfile(ICON_SRC, ASSETS / "stocksense_icon.png")
    shutil.copyfile(LOGO_SRC, ASSETS / "stocksense_logo.png")


def write_properties():
    YAP.mkdir(parents=True, exist_ok=True)
    (YAP / "project.properties").write_text(
        "\n".join([
            "main=appinventor.ai_stocksense.StockSenseAI.Screen1",
            "name=StockSenseAI",
            "assets=../assets",
            "source=../src",
            "build=../build",
            "versioncode=1",
            "versionname=1.0",
            "useslocation=False",
            "aname=StockSense AI",
            "sizing=Responsive",
            "showlistsasjson=True",
            "actionbar=True",
            "theme=AppTheme.Light.DarkActionBar",
            "color.primary=#0B6E4F",
            "color.primary.dark=#084C38",
            "color.accent=#C2410C",
            "",
        ]),
        encoding="utf-8",
    )


def _names(components, found):
    for comp in components:
        found.add(comp["$Name"])
        _names(comp.get("$Components", []), found)


EXPECTED = {
    "Screen1", "Screen_Register", "Screen_Dashboard", "Screen_POS", "Screen_Receipt",
    "Screen_Inventory", "Screen_AddProduct", "Screen_Expiry", "Screen_Chat",
    "Screen_Restock", "Screen_Reports",
}


def clean_sources():
    if not SRC.exists():
        return
    for path in SRC.glob("*"):
        if path.suffix in {".scm", ".bky"} and path.stem not in EXPECTED:
            path.unlink()


def validate():
    screens = sorted(p.stem for p in SRC.glob("*.scm"))
    expected = EXPECTED
    missing = expected - set(screens)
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
        bky_path = SRC / ("%s.bky" % stem)
        bky = bky_path.read_text(encoding="utf-8")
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
            if screen not in expected:
                raise SystemExit("%s opens unknown screen %s" % (stem, screen))
        _check_lengths(stem, props["$Components"])
        _check_methods(stem, bky)


METHOD_ARGS = {
    ("Clock", "Now"): 0,
    ("Clock", "FormatDate"): 2,
    ("Clock", "AddDays"): 2,
    ("Clock", "FormatTime"): 1,
    ("TinyDB", "GetValue"): 2,
    ("TinyDB", "StoreValue"): 2,
    ("Notifier", "ShowAlert"): 1,
    ("Notifier", "ShowChooseDialog"): 5,
    ("Web", "PostText"): 1,
    ("Web", "JsonTextDecodeWithDictionaries"): 1,
    ("Sharing", "ShareMessage"): 1,
}


def _check_lengths(stem, components):
    for comp in components:
        for key in ("Width", "Height"):
            if key in comp and not re.fullmatch(r"-?\d+", str(comp[key])):
                raise SystemExit("%s %s %s is not a number: %s" % (stem, comp["$Name"], key, comp[key]))
        _check_lengths(stem, comp.get("$Components", []))


def _local(tag):
    return tag.rsplit("}", 1)[-1]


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
    self_check()
    print("Sample store math checks passed")
    SRC.mkdir(parents=True, exist_ok=True)
    copy_assets()
    write_properties()
    build_all()
    build_ops()
    clean_sources()
    validate()
    size = package_aia()
    print("Created %s (%s bytes)" % (OUT_AIA, size))


if __name__ == "__main__":
    main()
