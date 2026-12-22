#!/usr/bin/env python3
"""Build binds/DualVKB.4.2.binds from binds/original/Custom.4.2.binds."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "binds/original/Custom.4.2.binds"
OUT = ROOT / "binds/DualVKB.4.2.binds"
R, L = "231D0200", "231D0201"

# action: (device, axis, inverted, deadzone)
AXES = {
    "PitchAxisRaw": (R, "Joy_YAxis", 1, 0),
    "RollAxisRaw": (R, "Joy_XAxis", 0, 0),
    "YawAxisRaw": (R, "Joy_RZAxis", 0, 0.05),
    "ThrottleAxis": (L, "Joy_YAxis", 1, 0),
    "LateralThrustRaw": (L, "Joy_RZAxis", 0, 0.05),
    "RadarRangeAxis": (L, "Joy_ZAxis", 0, 0),
    "ExplorationFSSCameraYaw": (R, "Joy_XAxis", 0, 0),
    "ExplorationFSSCameraPitch": (R, "Joy_YAxis", 0, 0),
    "SAAThirdPersonYawAxisRaw": (R, "Joy_XAxis", 0, 0),
    "SAAThirdPersonPitchAxisRaw": (R, "Joy_YAxis", 0, 0),
    "MultiCrewThirdPersonYawAxisRaw": (R, "Joy_XAxis", 0, 0),
    "MultiCrewThirdPersonPitchAxisRaw": (R, "Joy_YAxis", 0, 0),
}
# Left-stick button bindings to drop; keyboard bindings stay.
CLEAR_LEFT = ["ForwardThrustButton", "BackwardThrustButton",
              "LeftThrustButton", "RightThrustButton"]
NONE = '<Secondary Device="{NoDevice}" Key="" />'


def edit(text, tag, fn):
    pat = re.compile(rf"(<{tag}>)(.*?)(</{tag}>)", re.S)
    text, n = pat.subn(lambda m: m[1] + fn(m[2]) + m[3], text)
    assert n == 1, (tag, n)
    return text


def sub1(pat, new, body):
    body, n = re.subn(pat, new, body, flags=re.S)
    assert n == 1, (pat, body)
    return body


text = SRC.read_bytes().decode()
text = text.replace('PresetName="Custom"', 'PresetName="DualVKB"', 1)
for tag, (dev, key, inv, dead) in AXES.items():
    def axis(b):
        b = sub1(r"<Binding [^>]*/>", f'<Binding Device="{dev}" Key="{key}" />', b)
        b = sub1(r'<Inverted Value="\d"', f'<Inverted Value="{inv}"', b)
        return sub1(r'<Deadzone Value="[^"]*"', f'<Deadzone Value="{dead:.8f}"', b)
    text = edit(text, tag, axis)
for tag in CLEAR_LEFT:
    pat = rf'<Secondary Device="{L}"[^>]*?(?:/>|(?<!/)>.*?</Secondary>)'
    text = edit(text, tag, lambda b: sub1(pat, NONE, b))
OUT.write_bytes(text.encode())
print(OUT)
