#!/usr/bin/env python3
"""Fill the VKB Gladiator EVO templates with the current bindings.

cards.py [FILE] [--out DIR]

FILE defaults to the live Custom.4.2.binds. Writes evo-left.png and evo-right.png
and two-page PDFs (cards-letter.pdf, cards-a4.pdf; landscape, 300 dpi, 1/4 inch
margin; the ship PDFs get a third page with the on-foot keyboard and mouse
bindings) to DIR, plus the same set for the SRV (evo-left-srv.png, cards-srv-letter.pdf, ...), default cards/. The templates are
cards/src/evo-left.jpg and cards/src/evo-right.jpg; cards/layout.json gives each
button's box on them in pixels.

Black: ship flight. Blue: FSS / DSS scanner modes. Grey: other modes.
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import binds  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS = ROOT / "cards"
FONT = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-{}.ttf"
SIDES = {"left": "VKB-L", "right": "VKB-R"}
# Free white space on each template for the axes legend (x, y, w, h).
LEGEND = {"left": (2480, 1060, 760, 380), "right": (60, 850, 840, 330)}
AXES = {"Joy_XAxis": "Stick left/right", "Joy_YAxis": "Stick push/pull",
        "Joy_RZAxis": "Stick twist"}

NAMES = {
    "PrimaryFire": "Primary fire", "SecondaryFire": "Secondary fire",
    "HyperSuperCombination": "Jump", "Supercruise": "Supercruise",
    "Hyperspace": "Hyperspace jump", "UseBoostJuice": "Boost",
    "SelectTarget": "Target ahead", "CycleNextTarget": "Next target",
    "CyclePreviousTarget": "Previous target", "SelectHighestThreat": "Highest threat",
    "CycleNextHostileTarget": "Next hostile", "CyclePreviousHostileTarget": "Previous hostile",
    "SelectTargetsTarget": "Target's target", "CycleNextSubsystem": "Next subsystem",
    "CycleFireGroupNext": "Next fire group", "CycleFireGroupPrevious": "Prev fire group",
    "DeployHardpointToggle": "Hardpoints", "ResetPowerDistribution": "Reset pips",
    "IncreaseSystemsPower": "Pip to SYS", "IncreaseEnginesPower": "Pip to ENG",
    "IncreaseWeaponsPower": "Pip to WEP", "ThrottleAxis": "Throttle",
    "PitchAxisRaw": "Pitch", "YawAxisRaw": "Yaw", "RollAxisRaw": "Roll",
    "UIFocus": "UI focus", "ExplorationFSSDiscoveryScan": "Honk",
    "ExplorationFSSEnter": "Enter FSS", "ExplorationFSSQuit": "leave",
    "ExplorationFSSZoomIn": "zoom in", "ExplorationFSSZoomOut": "zoom out",
    "ExplorationFSSMiniZoomIn": "fine zoom in", "ExplorationFSSMiniZoomOut": "fine zoom out",
    "ExplorationFSSTarget": "target", "ExplorationFSSShowHelp": "help",
    "ExplorationFSSCameraYaw": "look left/right", "ExplorationFSSCameraPitch": "look up/down",
    "ExplorationFSSRadioTuningX_Raw": "tuning",
    "ExplorationSAANextGenus": "next genus", "ExplorationSAAPreviousGenus": "prev genus",
    "ExplorationSAAChangeScannedAreaViewToggle": "area",
    "ExplorationSAAExitThirdPerson": "exit",
    "SAAThirdPersonYawAxisRaw": "look left/right", "SAAThirdPersonPitchAxisRaw": "look up/down",
}


NAMES.update({
    "SteeringAxis": "Steer", "BuggyPitchAxis": "Pitch (airborne)", "BuggyRollAxisRaw": "Roll (airborne)",
    "BuggyTurretYawAxisRaw": "Turret yaw", "BuggyTurretPitchAxisRaw": "Turret pitch",
    "DriveSpeedAxis": "Drive speed", "BuggyPrimaryFireButton": "Primary fire",
    "BuggySecondaryFireButton": "Secondary fire", "BuggyCycleFireGroupNext": "Next fire group",
    "BuggyCycleFireGroupPrevious": "Prev fire group", "VerticalThrustersButton": "Jump thrusters",
    "RecallDismissShip": "Recall/dismiss ship", "ToggleCargoScoop_Buggy": "Cargo scoop",
    "HeadlightsBuggyButton": "Headlights", "ToggleBuggyTurretButton": "Turret mode",
    "SelectTarget_Buggy": "Target ahead", "AutoBreakBuggyButton": "Handbrake",
    "ToggleDriveAssist": "Drive assist", "HeadLookToggle": "Head look",
    "IncreaseEnginesPower_Buggy": "Pip to ENG", "IncreaseSystemsPower_Buggy": "Pip to SYS",
    "IncreaseWeaponsPower_Buggy": "Pip to WEP", "ResetPowerDistribution_Buggy": "Reset pips",
    "FocusLeftPanel": "Left panel", "FocusRightPanel": "Right panel",
    "FocusCommsPanel": "Comms panel", "FocusRadarPanel": "Role panel",
    "UI_Up": "UI up", "UI_Down": "UI down", "UI_Left": "UI left", "UI_Right": "UI right",
    "UI_Select": "UI select", "UI_Back": "UI back", "SetSpeedZero": "Speed 0%",
    "SetSpeed50": "Speed 50%", "SetSpeed75": "Speed 75%",
    "LandingGearToggle": "Landing gear", "ToggleCargoScoop": "Cargo scoop",
    "ShipSpotLightToggle": "Lights", "DeployHeatSink": "Heat sink",
    "CyclePreviousSubsystem": "Prev subsystem", "ToggleFlightAssist": "Flight assist",
    "RadarIncreaseRange": "Radar range +", "RadarDecreaseRange": "Radar range -",
    "UpThrustButton": "Thrust up", "DownThrustButton": "Thrust down",
    "LeftThrustButton": "Thrust left", "RightThrustButton": "Thrust right",
})
SRV_ONLY = {"SteeringAxis", "SteerLeftButton", "SteerRightButton", "DriveSpeedAxis",
            "VerticalThrustersButton", "RecallDismissShip", "ToggleDriveAssist",
            "AutoBreakBuggyButton", "HeadlightsBuggyButton", "ToggleBuggyTurretButton"}
SHARED = ("UI_",)  # work in the ship and in the SRV


def is_srv(a):
    return a in SRV_ONLY or a.startswith("Buggy") or a.endswith("_Buggy")


def nice(action):
    for a in (action, action.removesuffix("_Buggy")):
        if a in NAMES:
            return NAMES[a]
    a = re.sub(r"(_Buggy|_Humanoid|Button|_Raw|Raw)$", "", action)
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", a).capitalize()


def lines_for(actions, mode="ship"):
    """[(text, colour)] for one control. Ship cards: ship line, then FSS / DSS line.
    SRV cards: the SRV actions (and the shared UI ones)."""
    if mode == "srv":
        srv = [nice(a) for a in actions if is_srv(a) or a.startswith(SHARED)]
        return [(" / ".join(srv), "black")] if srv else []
    ship, fss, dss, other = [], [], [], []
    for a in actions:
        if is_srv(a):
            continue
        if a.startswith("ExplorationFSS"):
            fss.append(nice(a))
        elif a.startswith(("ExplorationSAA", "SAA")):
            dss.append(nice(a))
        elif a.startswith(("MultiCrew", "Humanoid")):
            other.append(nice(a))
        else:
            ship.append(nice(a))
    out = []
    if ship:
        out.append((" / ".join(ship), "black"))
    scan = (["FSS: " + ", ".join(fss)] if fss else []) + (["DSS: " + ", ".join(dss)] if dss else [])
    if scan:
        out.append(("; ".join(scan), "#1a56c4"))
    if other and not out:
        out.append((" / ".join(other), "#666666"))
    return out


def fit(draw, text, width, size, bold):
    while size > 12:
        f = ImageFont.truetype(FONT.format("Bold" if bold else "Regular"), size)
        if draw.textlength(text, font=f) <= width:
            return f
        size -= 1
    return f


def draw_box(draw, box, lines, digits):
    x, y, w, h = box
    left = x + {0: 10, 1: 52, 2: 82}[digits]
    width = x + w - 8 - left
    if not lines:
        return
    lines = lines[:2]
    sizes = {1: [34], 2: [30, 26]}[len(lines)]
    fonts = [fit(draw, t, width, s, i == 0 and c == "black")
             for i, ((t, c), s) in enumerate(zip(lines, sizes))]
    heights = [f.getbbox("Ag")[3] for f in fonts]
    top = y + (h - sum(heights) - 4 * (len(lines) - 1)) / 2
    for (t, c), f, hh in zip(lines, fonts, heights):
        draw.text((left, top), t, font=f, fill=c)
        top += hh + 4


def render(side, used, layout, title, mode="ship"):
    img = Image.open(CARDS / "src" / f"evo-{side}.jpg").convert("RGB")
    draw = ImageDraw.Draw(img)
    dev = SIDES[side]
    per_key = {}
    for ctl, actions in used.items():
        keys = ctl.split(" + ")
        if not keys[0].startswith(dev + ":"):
            continue
        key = keys[0].split(":", 1)[1]
        mods = [k.split(":", 1)[1].replace("Joy_", "B") for k in keys[1:]]
        prefix = ("with " + "+".join(mods) + ": ") if mods else ""
        for text, colour in lines_for(actions, mode):
            per_key.setdefault(key, []).append((prefix + text, colour))
    for key, box in layout[side].items():
        lookup = key.replace("POV_", "Joy_POV1")
        digits = len(key[4:]) if key.startswith("Joy_") else 0
        draw_box(draw, box, per_key.pop(lookup, []), digits)
    # Axes (no boxes for them on the template) and anything left over go in the legend:
    # one line per control, ship action in black, scanner actions in blue.
    x, y, w, h = LEGEND[side]
    rows = [[(title, "black")]]
    for key in sorted(per_key):
        segs = [(AXES.get(key, key.replace("Joy_", "")) + ": ", "#444444")]
        for i, (text, colour) in enumerate(per_key[key]):
            segs.append((("; " if i else "") + text, colour))
        rows.append(segs)
    rows.append([("Black: ship   Blue: FSS / DSS scanners" if mode == "ship"
                  else "SRV controls (UI navigation works everywhere)", "#666666")])
    for i, segs in enumerate(rows):
        f = fit(draw, "".join(t for t, _ in segs), w, 34 if i == 0 else 30, i == 0)
        cx = x
        for text, colour in segs:
            draw.text((cx, y), text, font=f, fill=colour)
            cx += draw.textlength(text, font=f)
        y += f.getbbox("Ag")[3] + 12
    return img


DPI = 300
# Landscape page sizes in pixels at 300 dpi.
PAPER = {"letter": (3300, 2550), "a4": (3508, 2480)}


def on_paper(img, size, margin=DPI // 4):
    """Scale img to fit inside the margins of a white page of size, centred."""
    pw, ph = size
    scale = min((pw - 2 * margin) / img.width, (ph - 2 * margin) / img.height)
    fitted = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    page = Image.new("RGB", size, "white")
    page.paste(fitted, ((pw - fitted.width) // 2, (ph - fitted.height) // 2))
    return page


ONFOOT = [  # (group, action, label); actions not listed go under "Other"
    ("Move", "HumanoidForwardButton", "Forward"), ("Move", "HumanoidBackwardButton", "Back"),
    ("Move", "HumanoidStrafeLeftButton", "Strafe left"), ("Move", "HumanoidStrafeRightButton", "Strafe right"),
    ("Move", "HumanoidSprintButton", "Sprint"), ("Move", "HumanoidWalkButton", "Walk"),
    ("Move", "HumanoidCrouchButton", "Crouch"), ("Move", "HumanoidJumpButton", "Jump / jetpack"),
    ("Combat", "HumanoidPrimaryFireButton", "Fire"), ("Combat", "HumanoidZoomButton", "Aim / zoom"),
    ("Combat", "HumanoidReloadButton", "Reload"), ("Combat", "HumanoidMeleeButton", "Melee"),
    ("Combat", "HumanoidThrowGrenadeButton", "Throw grenade"),
    ("Combat", "HumanoidSelectNextGrenadeTypeButton", "Next grenade type"),
    ("Combat", "HumanoidSelectFragGrenade", "Frag grenade"), ("Combat", "HumanoidSelectEMPGrenade", "EMP grenade"),
    ("Combat", "HumanoidSelectShieldGrenade", "Shield projector"),
    ("Combat", "HumanoidToggleShieldsButton", "Suit shields"),
    ("Weapons & tools", "HumanoidSelectPrimaryWeaponButton", "Primary weapon"),
    ("Weapons & tools", "HumanoidSelectSecondaryWeaponButton", "Secondary weapon"),
    ("Weapons & tools", "HumanoidSwitchToRechargeTool", "Energylink"),
    ("Weapons & tools", "HumanoidSwitchToCompAnalyser", "Profile analyser"),
    ("Weapons & tools", "HumanoidSwitchToSuitTool", "Suit tool (cutter, sampler, scanner)"),
    ("Weapons & tools", "HumanoidSelectNextWeaponButton", "Next weapon"),
    ("Weapons & tools", "HumanoidSelectPreviousWeaponButton", "Previous weapon"),
    ("Weapons & tools", "HumanoidHideWeaponButton", "Holster"),
    ("Weapons & tools", "HumanoidToggleToolModeButton", "Tool mode"),
    ("Weapons & tools", "HumanoidUtilityWheelCycleMode", "Utility wheel mode"),
    ("Items", "HumanoidHealthPack", "Medkit"), ("Items", "HumanoidBattery", "Energy cell"),
    ("Items", "HumanoidItemWheelButton", "Item wheel"),
    ("Items", "HumanoidToggleFlashlightButton", "Flashlight"),
    ("Items", "HumanoidToggleNightVisionButton", "Night vision"),
    ("Interact", "HumanoidPrimaryInteractButton", "Interact"),
    ("Interact", "HumanoidSecondaryInteractButton", "Interact (secondary)"),
    ("Interact", "HumanoidOpenAccessPanelButton", "Access panel"),
    ("Interact", "HumanoidConflictContextualUIButton", "Conflict zone menu"),
    ("Interact", "HumanoidToggleMissionHelpPanelButton", "Mission help"),
    ("Interact", "HumanoidClearAuthorityLevel", "Clear authority level"),
    ("Interact", "HumanoidEmoteWheelButton", "Emote wheel"), ("Interact", "HumanoidEmoteSlot1", "Emote 1"),
]
# Shorter names for the keycaps, where the list name is too long for a key.
KEYCAP = {"HumanoidSwitchToSuitTool": "Suit tool", "HumanoidConflictContextualUIButton": "CZ menu",
          "HumanoidToggleMissionHelpPanelButton": "Mission help",
          "HumanoidSecondaryInteractButton": "Interact 2", "HumanoidEmoteWheelButton": "Emotes",
          "HumanoidSelectNextGrenadeTypeButton": "Next grenade", "HumanoidClearAuthorityLevel": "Clear authority",
          "HumanoidToggleToolModeButton": "Tool mode"}
KEYNAMES = {"LeftControl": "L Ctrl", "LeftShift": "L Shift", "LeftAlt": "L Alt", "Slash": "/",
            "Minus": "-", "Space": "Space", "Tab": "Tab", "Mouse_1": "Left click",
            "Mouse_2": "Right click", "Mouse_3": "Middle click",
            "Pos_Mouse_ZAxis": "Wheel up", "Neg_Mouse_ZAxis": "Wheel down"}


def keyname(ctl):
    k = ctl.split(":", 1)[1]
    k = k.removeprefix("Key_")
    return KEYNAMES.get(k, k)


def _kb104():
    """Generic ANSI 104-key layout: [(ed_key, caption, x, y, w, h)] in key units."""
    keys = []

    def row(y, x, items):
        for it in items:
            if it is None:
                x += 0.5
                continue
            ed, cap, w = (it + (1,))[:3] if len(it) == 2 else it
            keys.append((ed, cap, x, y, w, 1))
            x += w

    row(0, 0, [("Escape", "Esc")] + [None, None] + [(f"F{i}", f"F{i}") for i in range(1, 5)] + [None]
        + [(f"F{i}", f"F{i}") for i in range(5, 9)] + [None]
        + [(f"F{i}", f"F{i}") for i in range(9, 13)])
    row(0, 15.25, [("PrintScreen", "PrtSc"), ("ScrollLock", "ScrLk"), ("Pause", "Pause")])
    row(1.5, 0, [("Grave", "`")] + [(str(i % 10), str(i % 10)) for i in range(1, 11)]
        + [("Minus", "-"), ("Equals", "="), ("Backspace", "Backspace", 2)])
    row(2.5, 0, [("Tab", "Tab", 1.5)] + [(c, c) for c in "QWERTYUIOP"]
        + [("LeftBracket", "["), ("RightBracket", "]"), ("BackSlash", "\\", 1.5)])
    row(3.5, 0, [("CapsLock", "Caps", 1.75)] + [(c, c) for c in "ASDFGHJKL"]
        + [("SemiColon", ";"), ("Apostrophe", "'"), ("Enter", "Enter", 2.25)])
    row(4.5, 0, [("LeftShift", "Shift", 2.25)] + [(c, c) for c in "ZXCVBNM"]
        + [("Comma", ","), ("Period", "."), ("Slash", "/"), ("RightShift", "Shift", 2.75)])
    row(5.5, 0, [("LeftControl", "Ctrl", 1.25), ("LeftWin", "Win", 1.25), ("LeftAlt", "Alt", 1.25),
                 ("Space", "Space", 6.25), ("RightAlt", "Alt", 1.25), ("RightWin", "Win", 1.25),
                 ("Apps", "Menu", 1.25), ("RightControl", "Ctrl", 1.25)])
    row(1.5, 15.25, [("Insert", "Ins"), ("Home", "Home"), ("PageUp", "PgUp")])
    row(2.5, 15.25, [("Delete", "Del"), ("End", "End"), ("PageDown", "PgDn")])
    row(4.5, 16.25, [("UpArrow", "Up")])
    row(5.5, 15.25, [("LeftArrow", "Left"), ("DownArrow", "Down"), ("RightArrow", "Right")])
    row(1.5, 18.5, [("NumLock", "Num"), ("Numpad_Divide", "/"), ("Numpad_Multiply", "*"),
                    ("Numpad_Subtract", "-")])
    row(2.5, 18.5, [("Numpad_7", "7"), ("Numpad_8", "8"), ("Numpad_9", "9")])
    row(3.5, 18.5, [("Numpad_4", "4"), ("Numpad_5", "5"), ("Numpad_6", "6")])
    row(4.5, 18.5, [("Numpad_1", "1"), ("Numpad_2", "2"), ("Numpad_3", "3")])
    row(5.5, 18.5, [("Numpad_0", "0", 2), ("Numpad_Decimal", ".")])
    keys.append(("Numpad_Add", "+", 21.5, 2.5, 1, 2))
    keys.append(("Numpad_Enter", "Enter", 21.5, 4.5, 1, 2))
    return keys


def _wrap(draw, text, width, size, maxlines):
    """Largest font (down to 14) at which text wraps into maxlines lines of width."""
    while size >= 14:
        f = ImageFont.truetype(FONT.format("Bold"), size)
        lines, cur = [], ""
        for word in text.split():
            t = (cur + " " + word).strip()
            if draw.textlength(t, font=f) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
        if len(lines) <= maxlines and all(draw.textlength(l, font=f) <= width for l in lines):
            return f, lines
        size -= 1
    return f, lines


def onfoot_page(used, size, title):
    """On-foot (Humanoid) bindings: a 104-key keyboard with the bound keys labelled,
    and below it the full list in groups, mouse buttons included."""
    by_action, by_key = {}, {}
    labels = {a: l for _, a, l in ONFOOT}
    for ctl, actions in used.items():
        dev = ctl.split(":")[0]
        if dev not in ("Keyboard", "Mouse"):
            continue
        for a in actions:
            if a.startswith("Humanoid"):
                by_action.setdefault(a, []).append(keyname(ctl))
                if dev == "Keyboard":
                    label = KEYCAP.get(a) or labels.get(a, nice(a).removeprefix("Humanoid "))
                    by_key.setdefault(ctl.split(":", 1)[1].removeprefix("Key_"), []).append(label)
    page = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(page)
    pw, ph = size
    m = DPI // 2
    draw.text((m, m - 60), title, font=ImageFont.truetype(FONT.format("Bold"), 60), fill="black")

    # Keyboard.
    unit = (pw - 2 * m) / 22.5
    kx0, ky0 = m, m + 50
    cap_f = ImageFont.truetype(FONT.format("Regular"), 22)
    for ed, cap, x, y, w, h in _kb104():
        x0, y0 = kx0 + x * unit + 3, ky0 + y * unit + 3
        x1, y1 = x0 + w * unit - 6, y0 + h * unit - 6
        bound = by_key.get(ed)
        draw.rounded_rectangle((x0, y0, x1, y1), 10, fill="#d6e4fb" if bound else "white",
                               outline="black" if bound else "#999999", width=3 if bound else 2)
        draw.text((x0 + 8, y0 + 4), cap, font=cap_f, fill="#555555")
        if bound:
            f, lines = _wrap(draw, " / ".join(dict.fromkeys(bound)), x1 - x0 - 12, 24, 3)
            lh = f.getbbox("Ag")[3] + 2
            ty = y0 + 30 + (y1 - y0 - 30 - lh * len(lines)) / 2
            for l in lines:
                draw.text((x0 + (x1 - x0 - draw.textlength(l, font=f)) / 2, ty), l, font=f, fill="black")
                ty += lh

    # Grouped list below the keyboard.
    known = set(labels)
    rows = [(g, l, by_action[a]) for g, a, l in ONFOOT if a in by_action]
    rows += [("Other", nice(a).removeprefix("Humanoid "), k) for a, k in sorted(by_action.items())
             if a not in known]
    groups = []
    for g, l, k in rows:
        if not groups or groups[-1][0] != g:
            groups.append((g, []))
        groups[-1][1].append((l, k))
    top = ky0 + 6.5 * unit + 50
    group_f = ImageFont.truetype(FONT.format("Bold"), 38)
    label_f = ImageFont.truetype(FONT.format("Regular"), 34)
    key_f = ImageFont.truetype(FONT.format("Bold"), 28)
    cols, line = 3, 52
    colw = (pw - 2 * m) // cols
    col, y = 0, top
    for g, items in groups:
        need = line * (len(items) + 1)
        if y + need > ph - m and y > top:
            col, y = col + 1, top
        x = m + col * colw
        draw.text((x, y), g, font=group_f, fill="#1a56c4")
        y += line
        for label, keys in items:
            kx = x
            for k in keys:
                w = draw.textlength(k, font=key_f) + 18
                draw.rounded_rectangle((kx, y - 2, kx + w, y + 40), 6, outline="black", width=2)
                draw.text((kx + 9, y + 2), k, font=key_f, fill="black")
                kx += w + 8
            draw.text((max(kx + 8, x + 300), y), label, font=label_f, fill="black")
            y += line
        y += 14
    return page

def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default=str(binds.LIVE / "Custom.4.2.binds"))
    ap.add_argument("--out", default=str(CARDS))
    a = ap.parse_args(argv)
    used, _ = binds.load(a.file)
    layout = json.loads((CARDS / "layout.json").read_text())
    when = datetime.datetime.fromtimestamp(pathlib.Path(a.file).stat().st_mtime)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for mode, suffix in (("ship", ""), ("srv", "-srv")):
        pages = []
        for side in SIDES:
            what = "SRV" if mode == "srv" else "Ship"
            title = (f"{side.capitalize()} stick, {what}: "
                     f"{pathlib.Path(a.file).stem.split('.')[0]} preset, {when:%Y-%m-%d}")
            img = render(side, used, layout, title, mode)
            img.save(out / f"evo-{side}{suffix}.png", optimize=True)
            pages.append(img)
            print(out / f"evo-{side}{suffix}.png")
        for name, size in PAPER.items():
            sheets = [on_paper(p, size) for p in pages]
            if mode == "ship":
                sheets.append(onfoot_page(used, size, f"On foot: keyboard and mouse ({when:%Y-%m-%d})"))
            path = out / f"cards{suffix}-{name}.pdf"
            sheets[0].save(path, save_all=True, append_images=sheets[1:], resolution=DPI)
            print(path)

if __name__ == "__main__":
    main(sys.argv[1:])
