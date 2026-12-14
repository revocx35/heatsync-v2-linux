# heatsync-v2-linux

Live GPU (or CPU) temperature on the **Gamepower Heatsync V2** ARGB GPU holder screen, on Linux.
Gamepower only ships Windows software; without it the little screen stays dark or shows nothing useful.

- No dependencies: one Python 3 script, reads sensors from sysfs (`hwmon`) or `nvidia-smi`.
- AMD GPUs (amdgpu, auto-picks the discrete card), NVIDIA GPUs (`nvidia-smi`), AMD and Intel CPUs.
- Runs as a systemd **user** service; reconnects if the screen is unplugged.
- Steady display: sends 5 frames/s (the panel goes dark between slower frames) and smooths the
  reading over 3 s with a 0.8 °C deadband, so the number doesn't chase millisecond spikes.

## Is this my device?

Connect the holder's **9-pin USB 2.0** cable to a motherboard USB 2.0 header, then:

```sh
lsusb | grep 5131:2007
# Bus 006 Device 004: ID 5131:2007 MSR MSR-101U Mini HID magnetic card reader
```

The "magnetic card reader" name is wrong: `5131:2007` is a generic HID chip used by many
temperature screens. Other screens with this ID may use a different protocol; see
[ARCHITECTURE.md](ARCHITECTURE.md).

The 3-pin ARGB cable is separate: plug it into a **5V 3-pin ARGB** header (never a 12V 4-pin
RGB header). Lighting is controlled by your motherboard (BIOS / OpenRGB), not by this tool.

## Install

```sh
git clone https://github.com/revocx35/heatsync-v2-linux
cd heatsync-v2-linux
./install.sh          # asks for sudo once, for the udev rule
```

Check it: `heatsync-display --list` prints the detected screen and sensor readings.
Logs: `journalctl --user -u heatsync-display -f`. Remove: `./uninstall.sh`.

## Options

Edit `ExecStart=` in `~/.config/systemd/user/heatsync-display.service`, then
`systemctl --user daemon-reload && systemctl --user restart heatsync-display`.

| Option | Meaning |
|---|---|
| `--show gpu` / `--show cpu` | which temperature to show (default `gpu`) |
| `--gpu-sensor edge\|junction\|mem` | amdgpu sensor (default `edge`; `junction` = hotspot) |
| `--gpu-pci 0000:03:00.0` | pick a specific AMD GPU (default: the one with the most VRAM) |
| `--fahrenheit` | show °F |
| `--device /dev/hidrawN` | skip auto-detection |

## Known limitations

- The Heatsync V2 panel only ever displays the **"CPU" slot** of the protocol. Its "GPU" label
  stays unlit, so with `--show gpu` the GPU temperature appears under the CPU label.
  If you find the byte that switches the panel to its GPU label, please open an issue.
- Tested on one unit: Heatsync V2, ASUS PRIME B850M-K, Ryzen 7 9800X3D, RX 9070 XT, CachyOS (KDE).

## Credits

Protocol dialect documented by [coldwelderx/cooler-lcd-linux](https://github.com/coldwelderx/cooler-lcd-linux)
(HT / Vevor cooler LCDs). Not affiliated with Gamepower.

## License

MIT
