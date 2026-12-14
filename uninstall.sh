#!/bin/sh
set -u
systemctl --user disable --now heatsync-display.service 2>/dev/null
rm -f "$HOME/.local/bin/heatsync-display" "$HOME/.config/systemd/user/heatsync-display.service"
systemctl --user daemon-reload
sudo rm -f /etc/udev/rules.d/70-heatsync-v2.rules && sudo udevadm control --reload
echo "Removed."
