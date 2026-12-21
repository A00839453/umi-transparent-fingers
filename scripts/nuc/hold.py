#!/usr/bin/env python3
"""Move the Franka to the UMI start pose in 12 s and HOLD it (run on the NUC).

Why: Polymetis `move_to_joint_positions` leaves a gap between the move and the
eval_real controller, and the arm sags. This script ramps a joint-impedance target
smoothly and keeps holding the pose until eval_real.py takes over.

Run in the `polymetis-local` env, after `launch_robot.py` and the UMI interface
server are up. Keep a hand on the E-stop and the path clear.

Reconstructed from the lab notebook. The copy actually used is ~/hold.py on the NUC;
if they differ, trust that one.

Start pose: TCP at about (0.62 to 0.65, 0.00, 0.175 to 0.22) m, gripper tilted
about 33 degrees. Never start a policy with the fingers resting on the table.
"""
import time

import torch
from polymetis import RobotInterface

Q_TARGET = torch.Tensor([-0.033, -0.102, -0.035, -2.265, -0.037, 1.64, 0.731])
DURATION_S = 12.0
DT = 0.02
RETRIES = 3


def ramp(robot, q0):
    n = int(DURATION_S / DT)
    for i in range(1, n + 1):
        a = i / n
        a = a * a * (3 - 2 * a)  # smoothstep
        robot.update_desired_joint_positions(q0 + a * (Q_TARGET - q0))
        time.sleep(DT)


def main():
    robot = RobotInterface(ip_address='localhost')
    q0 = robot.get_joint_positions()
    print('current joints:', q0)
    print('target joints :', Q_TARGET)
    if input('type yes to move (12 s): ').strip() != 'yes':
        return
    for attempt in range(1, RETRIES + 1):
        try:
            robot.start_joint_impedance()
            ramp(robot, robot.get_joint_positions())
            break
        except Exception as e:  # a communication drop can kill the controller mid-move
            print(f'attempt {attempt} interrupted: {e}')
            time.sleep(2)
    print('final joints:', robot.get_joint_positions())
    pos, quat = robot.get_ee_pose()
    print('flange pose :', pos, quat)
    print('HOLD active. Leave this running and start eval_real.py on the workstation.')
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
