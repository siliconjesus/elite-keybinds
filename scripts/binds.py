#!/usr/bin/env python3
"""Read Elite Dangerous bindings from the Steam/Proton install.

binds.py show [FILE]      what each physical control does
binds.py unbound [FILE]   actions with nothing bound
binds.py pull DIR         copy the live bindings into DIR (never overwrites)

FILE defaults to the live Custom.4.2.binds. Nothing here writes to the game.
"""
import collections
import pathlib
import shutil
import sys
import xml.etree.ElementTree as ET

LIVE = pathlib.Path(
    "/mnt/games/SteamLibrary/steamapps/compatdata/359320/pfx/drive_c/users/"
    "steamuser/AppData/Local/Frontier Developments/Elite Dangerous/Options/Bindings"
)
DEVICES = {"231D0200": "VKB-R", "231D0201": "VKB-L"}


def control(el):
    dev = el.get("Device")
    return f"{DEVICES.get(dev, dev)}:{el.get('Key')}"


def load(path):
    """Return ({control: [actions]}, [unbound actions])."""
    used, unbound = collections.defaultdict(list), []
    for action in ET.parse(path).getroot():
        slots = [s for s in action if s.tag in ("Primary", "Secondary", "Binding")]
        if not slots:
            continue
        bound = [s for s in slots if s.get("Device") not in (None, "", "{NoDevice}")]
        if not bound:
            unbound.append(action.tag)
        for s in bound:
            keys = [control(s)] + [control(m) for m in s.findall("Modifier")]
            used[" + ".join(keys)].append(action.tag)
    return used, unbound


def main(argv):
    if len(argv) < 2 or argv[1] not in ("show", "unbound", "pull"):
        sys.exit(__doc__)
    if argv[1] == "pull":
        if len(argv) != 3:
            sys.exit(__doc__)
        dest = pathlib.Path(argv[2])
        dest.mkdir(parents=True, exist_ok=True)
        for src in sorted(LIVE.iterdir()):
            if (dest / src.name).exists():
                sys.exit(f"{dest / src.name} exists; pull into a new directory")
            shutil.copy2(src, dest)
            print(dest / src.name)
        return
    used, unbound = load(argv[2] if len(argv) > 2 else LIVE / "Custom.4.2.binds")
    if argv[1] == "unbound":
        print("\n".join(unbound))
    else:
        for key, actions in sorted(used.items()):
            print(f"{key:28} {', '.join(actions)}")


if __name__ == "__main__":
    main(sys.argv)
