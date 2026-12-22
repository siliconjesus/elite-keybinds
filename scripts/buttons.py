#!/usr/bin/env python3
"""Print Joy_N for each button pressed on the right VKB (Ctrl+C to stop)."""
import struct

DEV = ("/dev/input/by-id/usb-VKB-Sim__C__Alex_Oz_2023_"
       "VKBsim_Gladiator_EVO_R-joystick")
with open(DEV, "rb", buffering=0) as js:
    try:
        while event := js.read(8):
            _, value, kind, number = struct.unpack("IhBB", event)
            if kind == 1 and value:
                print(f"Joy_{number + 1}", flush=True)
            elif kind == 2 and number in (8, 9) and value:
                print(f"POV {'X' if number == 8 else 'Y'} {value:+d}", flush=True)
    except KeyboardInterrupt:
        pass
