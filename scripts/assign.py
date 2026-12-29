#!/usr/bin/env python3
"""Add stick bindings to the live Custom.4.2.binds without touching anything else.

assign.py [--file F] [--dry-run] ACTION=STICK:KEY ...

STICK is L or R (left/right VKB EVO) or K (keyboard), KEY a game key name such as Joy_27,
Joy_POV1Up, Joy_RXAxis or Key_F2. Buttons go in the first empty Primary/Secondary
slot; axes go in <Binding>. An action whose slots are all used is refused,
unless written ACTION=STICK:KEY!secondary, which replaces the Secondary slot.

Edits the file as bytes so the game's CRLF line endings and layout are kept.
Close the game first: it rewrites this file when it exits.
"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import binds  # noqa: E402

STICKS = {"L": "231D0201", "R": "231D0200", "K": "Keyboard"}
EMPTY = re.compile(rb'<(Primary|Secondary|Binding) Device="\{NoDevice\}" Key="" />')


def assign(text, action, device, key, replace_secondary=False):
    m = re.search(rb"(\t<%s>\r\n)(.*?)(\t</%s>)" % (action.encode(), action.encode()), text, re.S)
    if not m:
        raise SystemExit(f"{action}: not in the file")
    body = m.group(2)
    new = f'Device="{device}" Key="{key}" />'.encode()
    if replace_secondary:
        body2, n = re.subn(rb'<Secondary Device="[^"]*" Key="[^"]*" />', b"<Secondary " + new, body, count=1)
    else:
        e = EMPTY.search(body)
        if not e:
            raise SystemExit(f"{action}: every slot is in use (add !secondary to replace the Secondary slot)")
        body2 = body[:e.start()] + b"<" + e.group(1) + b" " + new + body[e.end():]
        n = 1
    if n != 1:
        raise SystemExit(f"{action}: no slot found")
    return text[:m.start(2)] + body2 + text[m.end(2):]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=str(binds.LIVE / "Custom.4.2.binds"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("pairs", nargs="+", metavar="ACTION=STICK:KEY")
    a = ap.parse_args(argv)
    path = pathlib.Path(a.file)
    text = path.read_bytes()
    for pair in a.pairs:
        action, target = pair.split("=", 1)
        target, _, flag = target.partition("!")
        stick, key = target.split(":", 1)
        text = assign(text, action, STICKS[stick], key, flag == "secondary")
        print(f"{action:24} -> {stick}:{key}{'  (replaced Secondary)' if flag else ''}")
    if not a.dry_run:
        path.write_bytes(text)
        print(f"wrote {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
