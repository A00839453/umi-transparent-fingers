# System overview: computers, network and start-up

## Architecture

```
 GoPro HERO9 (on WSG-50) --HDMI--> Elgato 4K S --USB--> Workstation
                                                       |  eval_real.py, policy, WSG driver,
                                                       |  FrankaInterpolationController (client)
 WSG-50 (192.168.1.20) <--USB-Ethernet (192.168.1.11)--+
                                                       |
                                     zerorpc, port 4242 (lab network)
                                                       |
                                                       v
 NUC pc116102 (150.18.115.246 lab / 192.168.1.10 robot)
   Polymetis (launch_robot.py) + launch_franka_interface_server.py
                                                       |
                                    Dell 2.5GbE USB-C adapter (FCI)
                                                       v
                              Franka FR3 controller (192.168.1.100)
```

- **Workstation** (`robot-X11DAi-N`, conda env `umi`, repo `~/universal_manipulation_interface`): runs `eval_real.py`, the policy, the cameras, the WSG-50 driver and the `FrankaInterpolationController` client.
  - GPU: 1x NVIDIA RTX A6000 (48 GB), driver 580.178.04, CUDA 13.0, 32 CPU threads, 45 GB RAM.
- **NUC** (`pc116102`, user `robot`, env `polymetis-local`, RT kernel 6.8.0-rt8): runs Polymetis and the unmodified `scripts_real/launch_franka_interface_server.py` (zerorpc, port 4242).
  - The server is only a bridge to `RobotInterface('localhost')`.
  - The client's `get_ee_pose()` already applies `tx_flange_tip`; the raw flange pose is `r.server.get_ee_pose()`.

## Network

| Device | Interface | Address | Notes |
|---|---|---|---|
| Franka controller | | `192.168.1.100` | Desk at `https://192.168.1.100/desk` |
| NUC (robot side) | `wwx0c3796c5f2ed` (Dell 2.5GbE USB-C, driver `cdc_ncm`) | `192.168.1.10/24` | Not managed by NetworkManager. **Address is lost on every reboot.** |
| NUC (lab side) | `enp90s0` | `150.18.115.246` (static, profile "Profile 2") | This is the `robot_ip` in the UMI config |
| WSG-50 | | `192.168.1.20` | |
| Workstation (WSG side) | `enx9c69d37c0f8e` (USB-Ethernet) | `192.168.1.11/24` (nmcli profile `wsg`) | Port `enp97s0f1np1` (i40e) only does 1000BASE-T and will not link with the WSG-50 (10/100) |
| Workstation (lab) | `eno0np0` | `10.16.91.132` | Do not use for the WSG |

- `cdc_ncm` timer: the default 400 us `tx_timer_usecs` added latency. Setting it to 5 gives an RTT of about 0.15 ms average, 0.4 ms max, 0% loss.
- The lab network seems to register MAC addresses per port: the Dell adapter cannot reach the lab gateway. Swapping cables did not help; do not retry.

## Start-up sequence (every session; redo everything after a NUC reboot)

Each new NUC terminal opens in `(base)`: run `conda activate polymetis-local` in each one.

1. **Network** (lost on reboot): run `scripts/nuc/network_setup.sh`, which does:
   ```bash
   sudo ip link set wwx0c3796c5f2ed up
   sudo ip addr add 192.168.1.10/24 dev wwx0c3796c5f2ed
   echo 5 | sudo tee /sys/class/net/wwx0c3796c5f2ed/cdc_ncm/tx_timer_usecs   # after the link is up
   ping -c 10 -i 0.2 192.168.1.100   # expect ~0.3 ms, 0% loss
   ```
2. **USB interrupt thread priority** (tried 22 Oct, effect not evaluated, lost on reboot):
   `for p in $(pgrep xhci); do sudo chrt -f -p 90 $p; done`
3. **Desk** (`https://192.168.1.100/desk`):
   - payload 1.8 kg, centre of mass (0.064, -0.06, 0.03) m;
   - unlock the joints, then **Activate FCI** (steady green LED);
   - if the light is red or yellow: run the self-test and unlock the joints.
4. **Terminal 1** (Polymetis):
   ```bash
   echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
   sudo pkill -9 run_server; sudo pkill -9 franka_panda_client
   launch_robot.py robot_client=franka_hardware 2>&1 | tee ~/polymetis_$(date +%m%d_%H%M).log
   ```
   Wait for `Connected.` and about 30 s without `violation` messages.
5. **Terminal 2** (in `~/umi_franka_project/universal_manipulation_interface`):
   `python scripts_real/launch_franka_interface_server.py`
6. **Terminal 3:** `python ~/hold.py` (`scripts/nuc/hold.py`). Keep a hand on the E-stop and the path clear. It moves to the start pose in 12 s and holds it.

## Franka Desk: what each state looks like

Desk runs at `https://192.168.1.100/desk` (Firefox warns "Not Secure", which is normal). Check the **Robot Status** panel on the right before starting Polymetis.

| State | What you see | What to do |
|---|---|---|
| Joints unlocked, FCI off | Robot drawing **blue**, System `Ready`, Safety Scenario `Work`, no FCI line | Open the menu at the top right and **Activate FCI** |
| **Ready for Polymetis** | Robot drawing **green**, **FCI ON**, System `Ready`, Safety Scenario `Work`, Operations on `Execution` | Start `launch_robot.py` |
| Joint error | Robot drawing **red** with yellow joints, System `Recovery`, dialog "One or multiple joint errors were recognized" (`Generic joint error`) | Remove anything held in the gripper, keep clear of the arm, press **ACKNOWLEDGE & EXECUTE**. The self-test powers the arm off and on. Then unlock the joints and activate FCI again. |

**Ready: joints unlocked, FCI off (blue)**

![Desk ready, FCI off](../images/desk/desk_ready_fci_off.png)

**Ready for Polymetis: FCI on (green)**

![Desk ready, FCI on](../images/desk/desk_ready_fci_on.png)

**Joint error: self-test required (red)**

![Desk joint error](../images/desk/desk_joint_error_recovery.png)

## NUC packages: do not upgrade

On 22 Oct an `apt upgrade` moved `robotpkg-pinocchio` from 3.9.0 to 4.1.0, and `franka_panda_client` failed with `libpinocchio_parsers.so.3.9.0: cannot open shared object`. Fix applied:

```bash
sudo apt-get install robotpkg-pinocchio=3.9.0 robotpkg-coal=3.0.2 \
  robotpkg-jrl-cmakemodules=1.1.2 robotpkg-example-robot-data=4.4.0
sudo apt-mark hold robotpkg-pinocchio robotpkg-coal robotpkg-jrl-cmakemodules robotpkg-example-robot-data
echo /opt/openrobots/lib | sudo tee /etc/ld.so.conf.d/openrobots.conf && sudo ldconfig
```

`ldconfig` is needed because `sudo` drops `LD_LIBRARY_PATH` and `launch_robot` starts the client with sudo. Check with `sudo ldd <path>/build/franka_panda_client | grep "not found"` (must print nothing). **Do not run `apt upgrade` or `apt autoremove` on the NUC.**

## Communication drops (unsolved)

- `communication_constraints_violation` happens about once every 1 to 2 hours, sometimes in bursts of retries every ~14 s.
- One drop matched a 56 ms gap in a continuous ping, with nothing in `dmesg` or `journalctl`: a latency spike without a kernel error. The arm recovers in about 1 s, but a running policy is lost.
- Ruled out:
  - USB autosuspend on the Dell adapter;
  - link drops in `dmesg`;
  - journal entries in those windows.
- `RX dropped` on the Dell adapter was 5330 of 207 M packets; whether it jumps at each drop was never checked.
- Accepted workaround: **retry the run** when a drop happens mid-episode.
- If `launch_robot` shows `violation` every ~14 s: wait more than 1 min without violations, or restart (Ctrl-C terminal 1, Deactivate/Activate FCI in Desk, repeat from step 4). If it persists, reboot the NUC.
- Do not leave the hold running unattended for hours.
- Moving the arm by hand with FCI active triggers reflexes. To guide it by hand: deactivate FCI, move it, reactivate and restart terminals 1 and 2.
