#!/bin/sh
# Install for the current desktop user: script to ~/.local/bin, user systemd unit, udev rule (needs sudo).
set -eu
cd "$(dirname "$0")"
[ "$(id -u)" -eq 0 ] && { echo "Run as your normal user (it calls sudo only for the udev rule)." >&2; exit 1; }

install -Dm755 heatsync-display "$HOME/.local/bin/heatsync-display"
install -Dm644 systemd/heatsync-display.service "$HOME/.config/systemd/user/heatsync-display.service"

echo "Installing udev rule (sudo)..."
sudo install -Dm644 udev/70-heatsync-v2.rules /etc/udev/rules.d/70-heatsync-v2.rules
sudo udevadm control --reload
sudo udevadm trigger --subsystem-match=hidraw

systemctl --user daemon-reload
systemctl --user enable --now heatsync-display.service
sleep 2
"$HOME/.local/bin/heatsync-display" --list || true
echo "Done. Logs: journalctl --user -u heatsync-display -f"
