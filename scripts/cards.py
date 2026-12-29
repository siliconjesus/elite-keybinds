#!/usr/bin/env python3
"""Fill the VKB Gladiator EVO templates with the current bindings.

cards.py [FILE] [--out DIR]

FILE defaults to the live Custom.4.2.binds. Writes evo-left.png and evo-right.png
and two-page PDFs (cards-letter.pdf, cards-a4.pdf; landscape, 300 dpi, 1/4 inch
margin) to DIR, default cards/. The templates are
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


def nice(action):
    if action in NAMES:
        return NAMES[action]
    a = re.sub(r"(_Buggy|_Humanoid|Button|_Raw|Raw)$", "", action)
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", a).capitalize()


def lines_for(actions):
    """[(text, colour)] for one control: ship line, then FSS / DSS lines."""
    ship, fss, dss, other = [], [], [], []
    for a in actions:
        if a.startswith("ExplorationFSS"):
            fss.append(nice(a))
        elif a.startswith(("ExplorationSAA", "SAA")):
            dss.append(nice(a))
        elif a.startswith(("MultiCrew", "Humanoid", "Buggy")) or a.endswith("_Buggy"):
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


def render(side, used, layout, title):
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
        for text, colour in lines_for(actions):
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
    rows.append([("Black: ship   Blue: FSS / DSS scanners", "#666666")])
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
    pages = []
    for side in SIDES:
        title = f"{side.capitalize()} stick: {pathlib.Path(a.file).stem.split('.')[0]} preset, {when:%Y-%m-%d}"
        img = render(side, used, layout, title)
        img.save(out / f"evo-{side}.png", optimize=True)
        pages.append(img)
        print(out / f"evo-{side}.png")
    for name, size in PAPER.items():
        sheets = [on_paper(p, size) for p in pages]
        path = out / f"cards-{name}.pdf"
        sheets[0].save(path, save_all=True, append_images=sheets[1:], resolution=DPI)
        print(path)


if __name__ == "__main__":
    main(sys.argv[1:])
