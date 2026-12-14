# AGENTS.md - notes for AI agents and contributors

## What this is
Linux driver (one Python script) that shows a live temperature on the Gamepower Heatsync V2
GPU holder screen (USB HID 5131:2007). Protocol and design: ARCHITECTURE.md.

## Layout
- `heatsync-display` - the whole program (Python 3.8+, stdlib only). `frame()` = protocol,
  `CpuSensor`/`GpuSensor` = sensors, `Smoother` = averaging/deadband, `run()` = loop.
- `systemd/heatsync-display.service` - user unit (installed to ~/.config/systemd/user).
- `udev/70-heatsync-v2.rules` - uaccess rule for the hidraw node.
- `install.sh` / `uninstall.sh` - per-user install (sudo only for the udev rule).
- `tests/test_frame.py` - unit tests for the frame builder and smoother.

## Commands
- Tests: `python3 -m unittest discover -s tests -v` (6 tests, no hardware needed).
- Dry check on hardware: `./heatsync-display --list`.
- Run in the foreground: stop the service, then `./heatsync-display -v`.

## Conventions
- Keep it dependency-free and a single file; no pip installs.
- Protocol facts go in ARCHITECTURE.md with how they were verified (what the panel showed).
- Every byte written is clamped to 0..255.

## Never do
- Never slow the send rate below ~5 frames/s: the panel goes dark between frames (blinking).
- Never put changing data (seconds, load) into the frame between temperature changes. It was fixed
  at 0 / snapshotted on purpose, so identical readings produce identical frames.
- Never claim support for other 5131:2007 devices without a hardware report: the ID is shared by
  incompatible firmware (0x40 dialect, 1STPLAYER TM1721, relays).
- Never run it as root or widen the udev rule to MODE 0666.

## Gotchas
- `lsusb` names the device "MSR MSR-101U Mini HID magnetic card reader"; that is the generic ID.
- The panel only shows value byte 0 (labelled CPU). `--show gpu` puts the GPU temperature there.
- hidraw writes need the leading 00 report-id byte (65 bytes total).
- Two programs writing to the panel at once make it flicker between their values; stop the
  service before probing.
