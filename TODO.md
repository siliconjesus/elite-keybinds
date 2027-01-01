# elite-keybinds TODO

Status keys: `[ ]` to do, `[~]` in progress, `[!]` blocked, `[?]` idea, `[x]` done, `[-]` dropped.

## Next
- [x] Decide the ship layout: right stick flies; left push/pull is throttle, twist is left/right thrust, hat is up/down thrust, base lever is radar range
- [~] Test the DualVKB axes in the game (direction of throttle, pitch, twist)
- [ ] Record the right stick's button numbers with scripts/buttons.py, then bind weapons, targeting and countermeasures
- [~] Test the Stream Deck Elite page in the game
- [x] Invert the right stick twist for ship yaw (YawAxisRaw): done in the game 2026-12-29
- [x] Invert the SRV airborne roll on the right twist too (BuggyRollAxisRaw, R:Joy_RZAxis): `<Inverted Value="1" />`, with the game closed
- [x] Swap boost and FSD on the left stick: HyperSuperCombination L:Joy_3 (A2 red) <-> UseBoostJuice L:Joy_4 (B1); leave the FSS/DSS actions on those buttons where they are; with the game closed
- [x] Flip primary and secondary fire between the sticks (PrimaryFire to R:Joy_1, SecondaryFire to L:Joy_1, and the SRV pair); keep FSS zoom on L:Joy_1; with the game closed unless done in-game

## Later
- [x] Printable reference card (scripts/cards.py)

## Log
- 2026-12-21: Project created; live bindings saved to binds/original.
- 2026-12-21: DualVKB preset built (axes only) and installed beside Custom; not selected in the game yet.
- 2026-12-21: Live bindings saved to binds/snapshots/2026-12-21-1942 before binding more keys.
- 2026-12-21: Bound F2-F5 in Custom (galaxy map, system map, next route system, night vision) and added the Stream Deck page.
- 2026-12-29: Live bindings saved to binds/snapshots/2026-12-29-1409: left-stick buttons now targeting, right stick fire groups and secondary fire, throttle moved to left Y axis.
- 2026-12-29: Added scripts/cards.py: labelled VKB EVO cards (PNG, Letter and A4 PDF) from the bindings.
- 2026-12-29: Swapped yaw and roll on the right stick (left/right = roll, twist = yaw); snapshot binds/snapshots/2026-12-29-1805, cards redrawn.
- 2026-12-29: Added 23 stick bindings (right base gear/scoop/lights, right C1 UI nav, right A4 panels, heat sink, subsystems; left speed presets, flight assist, FSS, radar range) with scripts/assign.py; snapshot binds/snapshots/2026-12-29-1813. Right thumb controls send no analog axis, so thrust is still keyboard-only.
- 2026-12-29: Thrusters on the right 8-way hat (up/down vertical, left/right lateral); snapshot binds/snapshots/2026-12-29-1813-b.
- 2026-12-29: SRV bindings mirror the ship layout (steer/turret on right X/Y, drive speed on left Y, jump thrusters on the right hat up, recall ship/scoop/headlights on the right base, panels, pips, handbrake, drive assist); SRV cards added; snapshot binds/snapshots/2026-12-29-1815.
- 2026-12-29: Ship PDFs get a third page: on-foot keyboard and mouse bindings on a 104-key keyboard plus a grouped list.
- 2026-12-29: Ship yaw (right twist) inverted in the game; snapshot binds/snapshots/2026-12-29-1913.
- 2026-12-29: Boost/FSD swapped on the left stick (boost L3, FSD L4), primary fire to the right trigger and secondary to the left (ship and SRV), SRV roll inverted; snapshot binds/snapshots/2026-12-29-1955, cards redrawn.
- 2027-01-01: FSS and DSS (surface scanner) camera moved from the left stick axes to the right stick (FSS pitch inverted); Slash also exits the DSS third-person view; snapshot binds/snapshots/2027-01-01-1406, cards redrawn.
- 2027-01-01: Multicrew third-person camera moved to the right stick (yaw on X, pitch added on Y); the left stick has no left/right axis; snapshot binds/snapshots/2027-01-01-1407.
