# Architecture

One process, one loop: read sensors → smooth → build a 64-byte HID report → write it to
`/dev/hidrawN` every 0.2 s.

```
hwmon (k10temp/coretemp, amdgpu) ─┐
nvidia-smi (if no amdgpu) ────────┼─> Smoother (3 s avg, 0.8 °C deadband, ≤1 change / 2 s)
/proc/stat, /proc/meminfo ────────┘          │
                                             v
                     frame(): 00 | 00 01 02 | 33 value bytes | 28 zero bytes
                                             │  (same bytes re-sent until a shown value changes)
                                             v
                                /dev/hidrawN  (USB HID 5131:2007, interrupt OUT, 64 bytes)
```

## Device

- USB `5131:2007`, `usbhid`, vendor-defined usage page `0xff00`, 64-byte input and output
  reports, **no report IDs**. Report descriptor (34 bytes):
  `06 00 ff 09 01 a1 01 09 02 15 00 26 00 ff 75 08 95 40 81 06 09 02 15 00 26 00 ff 75 08 95 40 91 06 c0`
- A Linux hidraw write is 65 bytes: a leading `00` (report-id placeholder, stripped by the kernel)
  + the 64-byte payload.
- The device never answers; there is no handshake.

## Protocol (HT / Vevor dialect)

Payload: `00 01 02` then 33 value bytes (index → field). Each value is split into single bytes:

| idx | field | idx | field |
|---|---|---|---|
| 0 | **shown temperature** (integer °C) | 10 | GPU temp |
| 1 | its fraction ×100 | 11 | GPU temp fraction ×100 |
| 2 | unit 0=°C | 12 | GPU unit |
| 3 | CPU load % | 13 | GPU load % |
| 6/7 | CPU MHz /100, %100 | 14/15/32 | GPU W %100, fraction, /100 |
| 18/19 | fan RPM /100, %100 | 16/17 | GPU MHz /100, %100 |
| 22..29 | year hi/lo, month, day, hour, minute, second, weekday | 30 | RAM % |

The full table is in [coldwelderx/cooler-lcd-linux PROTOCOL.md](https://github.com/coldwelderx/cooler-lcd-linux/blob/main/PROTOCOL.md).

### What was verified on the Heatsync V2 (2026-12-14, by watching the panel)

| Test | Result |
|---|---|
| `0x40` dialect (byte 2 = CPU, byte 10 = GPU; used by many 5131:2007 coolers) | nothing shown |
| 1STPLAYER page-2 TM1721 segment frame | nothing shown |
| GameMax plain frame (byte 2 = temp) | nothing shown |
| **HT/Vevor `00 01 02` frame, value 0 = 11** | **"CPU 11 °C" shown** |
| Sub-opcode 0, 1, 3, 4 instead of 2; GPU field 61..65 | still only the CPU slot, GPU never shown |
| Frame interval 0.2 s / 1 s / 3 s / single frame | steady / blinks / long blinks / short flash |

The last row is why the loop never stops sending: the panel lights up for only a fraction of a
second per frame. The seconds byte is fixed at 0 and the frame is only rebuilt when a shown
temperature changes, so the bytes stay identical between changes.

## Design decisions

- **No dependencies** (no hidapi, psutil, pynvml): sysfs + `os.write` on hidraw are enough and
  install anywhere Python 3.8+ runs.
- **User service + udev `uaccess`** instead of a root daemon: only the logged-in user gets write
  access to that one hidraw node.
- **Smoothing**: Ryzen `Tctl` moves by 10–20 °C within milliseconds when a core wakes up; the panel
  shows a 3 s average and only moves after a ≥0.8 °C change, at most every 2 s.
- **GPU choice**: among amdgpu hwmons the card with the most VRAM wins (skips APU iGPUs); NVIDIA is
  polled with `nvidia-smi` at most once per second because each call takes ~50–100 ms.

## Threat model

Local-only tool. No network sockets, no listening ports, no secrets.
- Input: sysfs/procfs files and `nvidia-smi` output, all parsed as numbers and clamped to 0..255.
- Privilege: runs unprivileged; the udev rule grants the active seat user rw on the matching hidraw
  node only. The rule matches a generic chip ID (`5131:2007`), so it would also grant access to
  other gadgets with that ID (relay boards, other screens). The tool only writes to the first match;
  use `--device` if you have more than one.
- Writing the wrong dialect to a different 5131:2007 device is the main risk: worst case it shows
  garbage or toggles a relay. Check `lsusb` before installing.
