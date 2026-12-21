#!/usr/bin/env bash
# Bring up the NUC <-> Franka link. Needed after EVERY NUC reboot (the settings are not persistent).
# Run on the NUC (pc116102): bash network_setup.sh
set -e
IF=wwx0c3796c5f2ed          # Dell 2.5GbE USB-C adapter (cdc_ncm), cable to the Franka controller

sudo ip link set "$IF" up
sudo ip addr add 192.168.1.10/24 dev "$IF" 2>/dev/null || echo "address already set"
# Default cdc_ncm TX timer (400 us) adds latency; 5 us gives ~0.15 ms RTT. Must be set after the link is up.
echo 5 | sudo tee /sys/class/net/"$IF"/cdc_ncm/tx_timer_usecs > /dev/null

# Optional (tried 22 Oct 2026, effect not evaluated): real-time priority for USB interrupt threads
for p in $(pgrep xhci); do sudo chrt -f -p 90 "$p"; done

# CPU governor for Polymetis
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor > /dev/null

ping -c 10 -i 0.2 192.168.1.100   # expect ~0.3 ms average, 0% loss
echo "Next: open https://192.168.1.100/desk, unlock joints, Activate FCI, then launch_robot.py"
