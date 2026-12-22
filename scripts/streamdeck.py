#!/usr/bin/env python3
"""Install the Elite page and icons into StreamController (flatpak).

Refuses to replace an existing Elite page unless given --force.
"""
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = pathlib.Path.home() / ".var/app/com.core447.StreamController/data"
ICONS = DATA / "icons/elite"
PAGE = DATA / "pages/Elite.json"

# position (column x row): (label, icon, Linux key code, key bound in Elite)
KEYS = {
    "0x0": ("Galaxy", "MODE_GAL_off", 60, "F2"),
    "1x0": ("System", "MODE_SYS_off", 61, "F3"),
    "2x0": ("Next route", "TARGET_ROUTE", 62, "F4"),
    "3x0": ("HUD mode", "ANALYSIS", 50, "M"),
    "0x1": ("Gear", "GEAR", 110, "Insert"),
    "1x1": ("Scoop", "CARGO_SCOOP", 102, "Home"),
    "2x1": ("Lights", "LIGHT", 38, "L"),
    "3x1": ("Night vis", "NIGHT_VISION", 63, "F5"),
    "0x2": ("Flt assist", "FLIGHT", 44, "Z"),
    "1x2": ("Silent", "SILENT", 111, "Delete"),
    "2x2": ("Orbits", "MODE_SYS_orrery", 13, "Equals"),
    "3x2": ("Heat sink", "HEAT_SINK", 47, "V"),
}
NAV = {"4x0": "PageUp", "4x1": "PageHome", "4x2": "PageDown"}


def key(action, settings, image_control, **extra):
    return {"states": {"0": {
        "actions": [{"id": action, "settings": settings}],
        "image-control-action": image_control,
        "label-control-actions": [0, 0, 0],
        "background-control-action": 0,
        **extra,
    }}}


def page():
    keys = {}
    for pos, (_, icon, code, _) in KEYS.items():
        keys[pos] = key(
            "com_core447_OSPlugin::Hotkey",
            {"keys": [[code, 1], [code, 0]], "delay": 0.08,
             "repeat": False, "hold_until_release": False},
            None,  # show our icon instead of the action's
            media={"path": str(ICONS / f"{icon}.png"), "size": 1.0},
        )
    for pos, name in NAV.items():
        keys[pos] = key(f"com_siliconjesus_ClaudeTokens::{name}", {}, 0)
    return {"brightness": {"value": 75}, "keys": keys}


if PAGE.exists() and "--force" not in sys.argv:
    sys.exit(f"{PAGE} exists; use --force to replace it")
ICONS.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "streamdeck/icons").iterdir():
    shutil.copy2(f, ICONS)
PAGE.write_text(json.dumps(page(), indent=4))
print(PAGE)
