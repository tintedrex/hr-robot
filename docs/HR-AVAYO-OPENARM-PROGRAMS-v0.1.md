# AVAYO OpenArm 2.0: Programs, Commands and Source Code

This document shows how to start every program of the OpenArm 2.0 simulation. For each program it says what to type in Terminal 1, Terminal 2 and, if needed, Terminal 3. The complete source code is in Part 4.

Date: 29 December 2026

**Simulation only.** None of these programs has been tested on the real robot arms. Do not use them on real arms.

> **In this repository:** all programs are in [`snippets/openarm/`](../snippets/openarm/). Run `bash ~/hr-robot/setup.sh` once. It installs what the programs need, builds `~/openarm2_ws` with `avayo_pick_place`, and puts the dashboard in `~/avayo_dashboard`.

## Part 1. All programs

Click a name to go to its commands. Click “code” to go to its source code.

| **No.** | **Program** | **Status** | **Code** |
| --- | --- | --- | --- |
| 1 | [Pick and place, one run](#1-pick-and-place-one-run) | Ran on the laptop | not included |
| 2 | [Pick loop](#2-pick-loop) | Ran on the laptop: 3 picks in a row | [code](#avayo_pick_looppy) |
| 3 | [Camera pick](#3-camera-pick) | Camera window opened on the laptop; a full pick was not reported | [code](#avayo_camera_pickpy) |
| 4 | [Mimic pick, one object](#4-mimic-pick-one-object) | Ran on the laptop | [code](#avayo_mimic_pickpy) |
| 5 | [Multi pick, up to 4 objects](#5-multi-pick-up-to-4-objects) | Ran on the laptop | [code](#avayo_multi_pickpy) |
| 6 | [Dual pick, both arms](#6-dual-pick-both-arms) | Tested in simulation; laptop result not reported | [code](#avayo_dual_pickpy) |
| 7 | [Handover with several objects (first version)](#7-handover-with-several-objects-first-version) | Not stable on the laptop | [code](#avayo_handover_pickpy) |
| 8 | [Bottle handover (one bottle, simple version)](#8-bottle-handover-one-bottle-simple-version) | Tested in simulation; laptop result not reported | [code](#avayo_bottle_handoverpy) |
| 9 | [Bicep pose, both arms](#9-bicep-pose-both-arms) | Tested on the simulated robot | [code](#bicep_pose_both_armspy) |
| 10 | [Both arms at once (wave)](#10-both-arms-at-once-wave) | Tested on the simulated robot | [code](#both_arms_at_oncepy) |
| 11 | [OpenArm dashboard](#11-openarm-dashboard) | Tested on the simulated robot | [code](#openarm_dashboardpy) |
| 12 | [OpenArm MoveIt 2 dashboard](#12-openarm-moveit-2-dashboard) | Tested on the simulated robot | [code](#openarm_moveit2_dashboardpy) |
| 13 | [Both arms mimic (webcam)](#13-both-arms-mimic-webcam) | Keyboard mode tested on the simulated robot | [code](#moveit2_both_arms_mimicpy) |
| 14 | [Hand direction control with the 7-DOF dashboard](#14-hand-direction-control-with-the-7-dof-dashboard) | Keyboard mode tested on the simulated robot | [code](#hand_direction_mimic_7dofpy) |
| 15 | [Arm simulator, without RViz](#15-arm-simulator-without-rviz) | Tested with the MoveIt 2 dashboard and the bicep pose | [code](#openarm_arm_simpy) |
| 16 | [AVAYO dashboard v3 (camera and voice)](#16-avayo-dashboard-v3-camera-and-voice) | See the project handover file | not included |

## Part 2. Before you start

### Get the files

All commands in this document expect this repository in ~/hr-robot. If you do not have it yet, follow the quick start in the [README](../README.md). Then check the files with this command:

**TERMINAL 1**   Check the files

```bash
ls ~/hr-robot/snippets/openarm/*.py
```

You should see these 15 files and moveit2_pose_bridge.py. Keep them together in this folder, because some programs use the others.

- avayo_pick_loop.py
- avayo_camera_pick.py
- avayo_mimic_pick.py
- avayo_multi_pick.py
- avayo_dual_pick.py
- avayo_handover_pick.py
- avayo_bottle_handover.py
- bicep_pose_both_arms.py
- both_arms_at_once.py
- openarm_dashboard.py
- openarm_moveit2_dashboard.py
- moveit2_both_arms_mimic.py
- hand_direction_mimic_7dof.py
- avayo_direction_dashboard_7dof.py
- openarm_arm_sim.py

### Install the extra packages (once)

The dashboards need Tkinter or PyQt5, and the camera programs need OpenCV. It is safe to run this command again if they are already installed.

**TERMINAL 1**   Install

```bash
sudo apt install -y python3-tk python3-pyqt5 python3-opencv
```

Programs 4 to 8 also need MediaPipe. They use the copy that the AVAYO dashboard installed in ~/.avayo_dashboard_venv. On their first start they need internet to download the camera models.

### Rules for every program

- Open a terminal with **Ctrl+Alt+T**. Paste with **Ctrl+Shift+V**.
- Always start **Terminal 1 first**. Wait until the robot appears in RViz, then wait 20 more seconds.
- Then start Terminal 2. Keep Terminal 1 open all the time.
- Run **only one** arm program at a time. Close the old one before you start the next. Two programs would move the same arm, and only one can use the camera.
- You do not need to restart Terminal 1 when you change to another program in Terminal 2.
- To close everything: quit the program in Terminal 2, then press **Ctrl+C** in Terminal 1.

## Part 3. Commands for each program

### Group A: Pick and place

#### 1. Pick and place, one run

The right arm picks an object, places it at a second position and goes home. It runs once and then stops.

**File:** avayo_pick_place (ROS 2 package)

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
ros2 run avayo_pick_place pick_place
```

**You should see:** The terminal shows steps 0 to 10 and then DONE: pick and place finished. It takes about 20 seconds.

#### 2. Pick loop

Type pick and the right arm moves the glass from A to B. Type it again and the arm brings the glass back. The robot remembers where the glass is.

**File:** avayo_pick_loop.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_pick_loop.py
```

**You should see:** command&gt; appears. Type pick and wait for DONE.

**Keys and stop:** Type pick, reset (glass back to A) or exit. **Ctrl+C** stops the arm.

#### 3. Camera pick

The webcam finds a coloured object on a white A4 sheet. The arm picks the glass at the same place in the simulation.

**File:** avayo_camera_pick.py

**Must be in the same folder:** avayo_pick_loop.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_camera_pick.py
```

**You should see:** When Ready. appears, the camera window opens. Click the 4 corners of the sheet, then click the object. Press **P**.

**Keys and stop:** **P** pick, **Space** stop, **R** new corners, **Q** quit.

#### 4. Mimic pick, one object

The webcam follows your hand and a bottle. The right arm copies you when you pick up the bottle, move it and put it down.

**File:** avayo_mimic_pick.py

**Must be in the same folder:** avayo_pick_loop.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_mimic_pick.py
```

**You should see:** When Ready. appears, the camera window opens. Press **Space** and wait for Copying you. Then pick up the bottle slowly.

**Keys and stop:** **Space** start or stop copying, **H** home, **Q** quit. Click the camera window once before you press a key.

#### 5. Multi pick, up to 4 objects

Bottle, cup, mobile and bag can be on the table together. The right arm picks the same object that you pick.

**File:** avayo_multi_pick.py

**Must be in the same folder:** avayo_pick_loop.py, avayo_mimic_pick.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_multi_pick.py
```

**You should see:** When Ready. appears, the camera window opens. Drag the mouse around your bag to teach it. Press **Space**, then pick up one object.

**Keys and stop:** **Space** start or stop copying, **H** home, **Q** quit. Click the camera window once before you press a key. Click an object to ignore it, and click again to use it.

#### 6. Dual pick, both arms

Your right hand moves the right arm and your left hand moves the left arm, at the same time. Example: mobile in the right hand and bottle in the left hand.

**File:** avayo_dual_pick.py

**Must be in the same folder:** avayo_pick_loop.py, avayo_mimic_pick.py, avayo_multi_pick.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_dual_pick.py
```

**You should see:** When Ready. appears, the camera window opens. Press **Space** and wait for Copying you.

**Keys and stop:** **Space** start or stop copying, **H** home, **Q** quit. Click the camera window once before you press a key.

#### 7. Handover with several objects (first version)

Like dual pick, and the robot can also give the bottle from one arm to the other in the air.

**File:** avayo_handover_pick.py

**Must be in the same folder:** avayo_pick_loop.py, avayo_mimic_pick.py, avayo_multi_pick.py, avayo_dual_pick.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_handover_pick.py
```

**You should see:** When Ready. appears, the camera window opens. Press **Space**, then **T** for a handover without your hands.

**Keys and stop:** **Space** start or stop copying, **H** home, **Q** quit. Click the camera window once before you press a key. **T** handover.

**Note:** On the laptop this version kept switching between the hands. Use the one-bottle version (program 8) instead.

#### 8. Bottle handover (one bottle, simple version)

The camera follows only one bottle. When the bottle crosses both yellow lines in the middle, the robot gives it from one arm to the other, once.

**File:** avayo_bottle_handover.py

**Must be in the same folder:** avayo_pick_loop.py, avayo_mimic_pick.py, avayo_multi_pick.py, avayo_dual_pick.py, avayo_handover_pick.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_bottle_handover.py
```

**You should see:** When Ready. appears, the camera window opens. Put the bottle on one side of the yellow lines and press **Space**. Press **T** first to test it.

**Keys and stop:** **Space** start or stop copying, **H** home, **Q** quit. Click the camera window once before you press a key. **T** the robot does the handover alone.

### Group B: Arm poses, dashboards and direction control

#### 9. Bicep pose, both arms

Both arms bend the elbow (about 86°), hold for 2 seconds and go back to zero.

**File:** bicep_pose_both_arms.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/bicep_pose_both_arms.py
```

**You should see:** left finished (error_code=0) and right finished (error_code=0). The program closes by itself after about 8 seconds.

#### 10. Both arms at once (wave)

Both arms move together, wave with the wrist and go back to zero.

**File:** both_arms_at_once.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/both_arms_at_once.py
```

**You should see:** left finished (error_code=0) and right finished (error_code=0). The program closes by itself after about 6 seconds.

**Note:** This program bends the elbow (joint 4) to about -40°. The OpenArm 2.0 elbow works only from 0° to 140°, so it bends the wrong way in RViz. Never send this to a real robot.

#### 11. OpenArm dashboard

A window with the live angle of all 14 joints, a slider for each joint, and buttons for ready poses.

**File:** openarm_dashboard.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/openarm_dashboard.py
```

**You should see:** The status line says Live. Press **Wave Both** or **Zero Both**, or set the sliders and press **Move LEFT ARM** or **Move RIGHT ARM**.

**Keys and stop:** Close the window to stop.

**Note:** **Wave Both** bends the elbow (joint 4) to -45°. The OpenArm 2.0 elbow works only from 0° to 140°. The sliders also do not check the joint limits. Never use this on a real robot.

#### 12. OpenArm MoveIt 2 dashboard

Like the OpenArm dashboard, with a **Bicep Pose** button and a line that shows if MoveIt, RViz and the controllers are running.

**File:** openarm_moveit2_dashboard.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/openarm_moveit2_dashboard.py
```

**You should see:** The second line says move_group=OK \| rviz=OK \| L_ctrl=OK \| R_ctrl=OK.

**Keys and stop:** Close the window to stop.

**Note:** **Wave Both** bends the elbow (joint 4) to -45°. The OpenArm 2.0 elbow works only from 0° to 140°. The sliders also do not check the joint limits. Never use this on a real robot.

#### 13. Both arms mimic (webcam)

The webcam follows your shoulders, elbows and wrists, and both arms copy the movement.

**File:** moveit2_both_arms_mimic.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/moveit2_both_arms_mimic.py
```

**You should see:** The terminal shows Pose detector mode: solutions (camera tracking works) or Pose detector mode: fallback (keyboard only).

**Keys and stop:** In keyboard mode: **W** wave, **Z** zero. **Q** quit. Click the camera window first.

**Note:** Camera tracking here needs an old MediaPipe version that still has mp.solutions. With a new version (1.5 was tested), only the keyboard works. Some poses also bend the elbow below 0°, which the real robot cannot do.

#### 14. Hand direction control with the 7-DOF dashboard

Two programs that work together. The first reads your hand direction (up, down, left, right, forward, backward) from the webcam and moves both arms. The second shows the direction and all 7 joints of each arm.

**File:** avayo_direction_dashboard_7dof.py and hand_direction_mimic_7dof.py

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The dashboard

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/avayo_direction_dashboard_7dof.py
```

**TERMINAL 3**   The camera program

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/hand_direction_mimic_7dof.py
```

**You should see:** The dashboard says ROS: joints OK \| cam OK. The active direction turns green.

**Keys and stop:** If the camera cannot track you, use the keys: **1** up, **2** left, **3** forward, **4** backward, **0** back to zero, **Q** quit. Click the camera window first.

**Note:** Camera tracking here needs an old MediaPipe version that still has mp.solutions. With a new version (1.5 was tested), only the keyboard works. Some poses also bend the elbow below 0°, which the real robot cannot do.

#### 15. Arm simulator, without RViz

This program takes the place of the robot. It is useful for testing a dashboard on a computer without RViz or MoveIt.

**File:** openarm_arm_sim.py

**TERMINAL 1**   The simulator. Close RViz first.

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/openarm_arm_sim.py
```

**TERMINAL 2**   A dashboard

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/openarm_moveit2_dashboard.py
```

**You should see:** Terminal 1 shows OpenArm 2.0 arm simulator started. The dashboard says Live, and its buttons move the joints. move_group=OFF is normal here, because MoveIt is not running.

**Keys and stop:** **Ctrl+C** in Terminal 1 to stop. To make the arms move all the time, add --demo at the end of the Terminal 1 command.

**Note:** **Do not run this together with the RViz command of the other programs.** Two robots would then answer at the same time. For the same reason, you will not see a robot in RViz with this program.

### Group C: AVAYO dashboard

#### 16. AVAYO dashboard v3 (camera and voice)

The main AVAYO dashboard. It copies all 7 joints and the gripper of both arms from the webcam, and shows the direction of a voice.

**File:** ~/avayo_dashboard (folder)

**TERMINAL 1**   Robot and RViz. Keep it open.

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

**TERMINAL 2**   The dashboard

```bash
source ~/openarm2_ws/install/setup.bash
cd ~/avayo_dashboard
bash run.sh
```

**You should see:** STATUS says ROS: joints OK \| controllers OK. Press **Demo J1–J7** first, then **Mimic me (camera)**.

**Keys and stop:** **STOP**, **Esc** or **Space** stops the motion.

**Note:** To test it without RViz, use only Terminal 2 and replace the last line with bash run.sh --sim.

### If something goes wrong

| **What you see** | **What to do** |
| --- | --- |
| The robot is not running | RViz is closed. Start Terminal 1 again, wait for the robot, then start Terminal 2. |
| No such file or directory | The repository is not in ~/hr-robot. Run ls ~/hr-robot/snippets/openarm/\*.py. |
| Package ... not found or ros2: command not found | Run the source line again in that terminal. |
| Camera 0 did not open | Close other camera programs. For programs 3 to 8, you can also add --camera 2 at the end of the command. |
| Waiting for ... action servers | The robot is not ready. Check Terminal 1. |
| Address already in use (direction dashboard) | The dashboard is already open. Close the old one first. |
| Camera window opens but the arms do not move | Click the camera window and press **Space**. This is for programs 4 to 8. |
| PROBLEM: ... in the camera window | Press **H**, then **Space**. |
| An old program is still running | Run pkill -f "avayo_.\*pick.py" or, for program 8, pkill -f avayo_bottle_handover.py. |
| INFO or Overrun detected lines | These are normal in simulation. |

## Part 4. Source code

This part has the complete code of the 15 Python files. To run a program, use the original file. Copying long code from a document can break the spaces at the start of a line, and Python needs them.

Two programs are not printed here, because they are not single files: avayo_pick_place (program 1) is in ~/openarm2_ws/src, and the AVAYO dashboard v3 (program 16) is in ~/avayo_dashboard.

### avayo_pick_loop.py

Program 2, 486 lines. [Go to the commands](#2-pick-loop)

```python
#!/usr/bin/env python3
"""AVAYO pick loop for the simulated OpenArm 2.0 (ROS 2 + MoveIt 2).

Type "pick": the right arm picks the glass from where it is now, places it at
the other spot and goes back to its starting position. The next "pick" brings
the glass back, so it goes A -> B, B -> A, A -> B ...

Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_pick_loop.py

SIMULATION ONLY. RViz has no physics: the glass is attached to the hand by
software. This program has never been tested on real arms.
"""

import math
import random
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.signals import SignalHandlerOptions
from control_msgs.action import FollowJointTrajectory
from geometry_msgs.msg import Pose
from moveit_msgs.action import ExecuteTrajectory, MoveGroup
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, Constraints, JointConstraint,
    PlanningScene, PlanningSceneComponents, RobotState)
from moveit_msgs.srv import (
    ApplyPlanningScene, GetCartesianPath, GetPlanningScene, GetPositionIK)
from sensor_msgs.msg import JointState
from shape_msgs.msg import SolidPrimitive
from trajectory_msgs.msg import JointTrajectoryPoint

# ---------------- Settings you can change (metres) ----------------
# x = forward from the robot, y = left (+) or right (-), z = up
SPOT_A = (0.36, -0.10)        # starting place of the glass
SPOT_B = (0.36, -0.30)        # second place
TABLE_TOP = 0.38              # height of the table surface
TABLE_SIZE = (0.40, 0.80, 0.03)
TABLE_CENTRE = (0.44, -0.15)
GLASS_RADIUS = 0.025
GLASS_HEIGHT = 0.12
SPEED = 0.10                  # 0.05 = slow, 0.10 = normal, 0.30 = fast
# ------------------------------------------------------------------

GRIPPER_OPEN = -0.7854        # radians, right hand; 0 is fully closed
GRIPPER_HOLD = -0.15          # fingers just touch a glass of radius 0.025
FINGER_LENGTH = 0.138         # hand frame to the point between the fingertips
GAP = 0.08                    # stop this far in front of the glass
LIFT = 0.10                   # lift this much before carrying
AIR = 0.003                   # tiny gap so the glass does not "hit" the table

ARM = "right_arm"
HAND = "openarm_right_ee_base_link"
FINGERS = [HAND, "openarm_right_ee_link1", "openarm_right_ee_link2"]
JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
FINGER_JOINT = "openarm_right_finger_joint1"
HOME = [0.0] * 7
TABLE, GLASS = "avayo_table", "avayo_glass"
GLASS_Z = TABLE_TOP + AIR + GLASS_HEIGHT / 2
SUCCESS = 1


class Failed(Exception):
    """A step could not be done. The message is shown to the user."""


def hand_pose(x, y, z, angle):
    """Hand pose that puts the fingertips at (x, y, z), pointing forward.

    hand position = target - finger length x pointing direction
    """
    pose = Pose()
    pose.position.x = x - FINGER_LENGTH * math.cos(angle)
    pose.position.y = y - FINGER_LENGTH * math.sin(angle)
    pose.position.z = z
    # Turn the hand from pointing down to pointing forward, then by "angle".
    s = math.sqrt(0.5)
    pose.orientation.x = s * math.sin(angle / 2)
    pose.orientation.y = -s * math.cos(angle / 2)
    pose.orientation.z = s * math.sin(angle / 2)
    pose.orientation.w = s * math.cos(angle / 2)
    return pose


def shifted(pose, dx=0.0, dy=0.0, dz=0.0):
    new = Pose()
    new.position.x = pose.position.x + dx
    new.position.y = pose.position.y + dy
    new.position.z = pose.position.z + dz
    new.orientation = pose.orientation
    return new


class PickLoop:
    def __init__(self):
        self.node = rclpy.create_node("avayo_pick_loop")
        self.joints = {}
        self.goal = None          # the motion running now, so Ctrl+C can stop it
        self.angle = 0.0          # direction of the hand while it holds the glass
        self.target = None        # where the glass in the hand should go
        n = self.node
        n.create_subscription(JointState, "/joint_states", self.on_joints, 10)
        self.ik = n.create_client(GetPositionIK, "/compute_ik")
        self.line = n.create_client(GetCartesianPath, "/compute_cartesian_path")
        self.set_scene = n.create_client(ApplyPlanningScene, "/apply_planning_scene")
        self.get_scene = n.create_client(GetPlanningScene, "/get_planning_scene")
        self.move = ActionClient(n, MoveGroup, "/move_action")
        self.follow = ActionClient(n, ExecuteTrajectory, "/execute_trajectory")
        self.gripper_action = ActionClient(
            n, FollowJointTrajectory,
            "/right_gripper_controller/follow_joint_trajectory")

    # ---------- talking to ROS 2 ----------
    def on_joints(self, msg):
        self.joints.update(zip(msg.name, msg.position))

    def connect(self):
        print("Connecting to the robot ...")
        parts = [(c, c.wait_for_service) for c in
                 (self.ik, self.line, self.set_scene, self.get_scene)]
        parts += [(a, a.wait_for_server) for a in
                  (self.move, self.follow, self.gripper_action)]
        for _, wait in parts:
            if not wait(timeout_sec=20.0):
                raise Failed("The robot is not running. Start RViz in Terminal 1, "
                             "wait until the robot appears, then try again.")
        for _ in range(100):
            if all(j in self.joints for j in JOINTS):
                return
            rclpy.spin_once(self.node, timeout_sec=0.1)
        raise Failed("No joint positions from the robot. Restart Terminal 1.")

    def wait(self, future, seconds):
        rclpy.spin_until_future_complete(self.node, future, timeout_sec=seconds)
        if not future.done():
            raise Failed("MoveIt did not answer in time. Restart Terminal 1.")
        return future.result()

    def call(self, client, request):
        return self.wait(client.call_async(request), 30.0)

    def run(self, client, goal):
        handle = self.wait(client.send_goal_async(goal), 30.0)
        if not handle.accepted:
            raise Failed("The robot refused the motion.")
        self.goal = handle
        result = self.wait(handle.get_result_async(), 90.0).result
        self.goal = None
        return result

    def stop(self):
        if self.goal is not None:
            self.wait(self.goal.cancel_goal_async(), 5.0)
            self.goal = None

    def positions(self):
        for _ in range(5):        # read the newest values
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return [self.joints[j] for j in JOINTS]

    # ---------- table and glass ----------
    def apply(self, scene):
        scene.is_diff = True
        scene.robot_state.is_diff = True
        request = ApplyPlanningScene.Request(scene=scene)
        if not self.call(self.set_scene, request).success:
            raise Failed("MoveIt did not accept the table and glass.")

    def read_scene(self):
        request = GetPlanningScene.Request()
        request.components.components = (
            PlanningSceneComponents.WORLD_OBJECT_GEOMETRY
            | PlanningSceneComponents.ROBOT_STATE_ATTACHED_OBJECTS)
        scene = self.call(self.get_scene, request).scene
        world = {o.id: o for o in scene.world.collision_objects}
        held = {a.object.id: a
                for a in scene.robot_state.attached_collision_objects}
        return world, held

    def solid(self, name, kind, size, x, y, z):
        obj = CollisionObject(id=name, operation=CollisionObject.ADD)
        obj.header.frame_id = "world"
        obj.pose.position.x, obj.pose.position.y, obj.pose.position.z = x, y, z
        obj.pose.orientation.w = 1.0
        obj.primitives = [SolidPrimitive(type=kind, dimensions=list(size))]
        part = Pose()
        part.orientation.w = 1.0
        obj.primitive_poses = [part]
        return obj

    def prepare(self, reset=False):
        """Add the table and glass. Keep the glass where it is if it exists."""
        world, held = self.read_scene()
        if GLASS in held and not reset:
            return
        scene = PlanningScene()
        for name, item in held.items():
            drop = AttachedCollisionObject(link_name=item.link_name)
            drop.object.id = name
            drop.object.operation = CollisionObject.REMOVE
            scene.robot_state.attached_collision_objects.append(drop)
        if held:
            self.apply(scene)
            world, _ = self.read_scene()
        scene = PlanningScene()
        for name in world:        # clear objects of the older program
            if name != GLASS or reset:
                scene.world.collision_objects.append(
                    CollisionObject(id=name, operation=CollisionObject.REMOVE))
        if scene.world.collision_objects:
            self.apply(scene)
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            TABLE, SolidPrimitive.BOX, TABLE_SIZE,
            *TABLE_CENTRE, TABLE_TOP - TABLE_SIZE[2] / 2))
        if GLASS not in world or reset:
            scene.world.collision_objects.append(self.solid(
                GLASS, SolidPrimitive.CYLINDER, (GLASS_HEIGHT, GLASS_RADIUS),
                *SPOT_A, GLASS_Z))
        self.apply(scene)

    def glass_place(self):
        """Ask MoveIt where the glass is. This is the robot's memory."""
        world, _ = self.read_scene()
        if GLASS not in world:
            raise Failed("The glass is missing. Type  reset")
        p = world[GLASS].pose.position
        return p.x, p.y, p.z

    def attach(self):
        item = AttachedCollisionObject(link_name=HAND, touch_links=FINGERS)
        item.object.id = GLASS
        item.object.operation = CollisionObject.ADD
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.apply(scene)

    def detach(self):
        item = AttachedCollisionObject(link_name=HAND)
        item.object.id = GLASS
        item.object.operation = CollisionObject.REMOVE
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.apply(scene)

    # ---------- motion ----------
    def gripper(self, value):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [FINGER_JOINT]
        point = JointTrajectoryPoint(positions=[value])
        point.time_from_start.sec = 1
        goal.trajectory.points = [point]
        if self.run(self.gripper_action, goal).error_code != 0:
            raise Failed("The gripper did not move.")

    def state(self, joints):
        state = RobotState(is_diff=True)
        state.joint_state.name = list(JOINTS)
        state.joint_state.position = [float(v) for v in joints]
        return state

    def solve_ik(self, pose, seed):
        """Inverse kinematics: turn a hand pose into 7 joint angles."""
        request = GetPositionIK.Request()
        q = request.ik_request
        q.group_name = ARM
        q.ik_link_name = HAND
        q.avoid_collisions = True
        q.timeout.nanosec = 200_000_000
        q.robot_state = self.state(seed)
        q.pose_stamped.header.frame_id = "world"
        q.pose_stamped.pose = pose
        answer = self.call(self.ik, request)
        if answer.error_code.val != SUCCESS:
            return None
        found = dict(zip(answer.solution.joint_state.name,
                         answer.solution.joint_state.position))
        return [found[j] for j in JOINTS]

    def straight(self, start, poses):
        """Plan a straight-line hand path. Returns None if it is not possible."""
        request = GetCartesianPath.Request()
        request.header.frame_id = "world"
        request.start_state = self.state(start)
        request.group_name = ARM
        request.link_name = HAND
        request.waypoints = poses
        request.max_step = 0.005
        request.avoid_collisions = True
        request.max_velocity_scaling_factor = SPEED
        request.max_acceleration_scaling_factor = SPEED
        answer = self.call(self.line, request)
        if answer.error_code.val != SUCCESS or answer.fraction < 0.999:
            return None
        points = answer.solution.joint_trajectory.points
        for a, b in zip(points, points[1:]):      # no sudden arm flips
            if max(abs(u - v) for u, v in zip(a.positions, b.positions)) > 0.3:
                return None
        return answer.solution

    def end_of(self, path):
        traj = path.joint_trajectory
        last = dict(zip(traj.joint_names, traj.points[-1].positions))
        return [last[j] for j in JOINTS]

    def execute(self, path, name):
        goal = ExecuteTrajectory.Goal(trajectory=path)
        if self.run(self.follow, goal).error_code.val != SUCCESS:
            raise Failed(f"{name}: the motion stopped early.")

    def go_joints(self, joints, name):
        """Let MoveIt find a safe path to these joint angles."""
        goal = MoveGroup.Goal()
        r = goal.request
        r.group_name = ARM
        r.num_planning_attempts = 5
        r.allowed_planning_time = 5.0
        r.max_velocity_scaling_factor = SPEED
        r.max_acceleration_scaling_factor = SPEED
        r.start_state.is_diff = True
        r.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=j, position=float(v), weight=1.0,
                            tolerance_above=0.001, tolerance_below=0.001)
            for j, v in zip(JOINTS, joints)])]
        for _ in range(10):       # the planner is random, so try again
            if self.run(self.move, goal).error_code.val == SUCCESS:
                return
        raise Failed(f"{name}: no safe path found.")

    def find_entry(self, first, second):
        """Find joint angles for pose "first" that allow a straight line to
        "second". Uses the solution that needs the least arm movement."""
        now = self.positions()
        found = []
        for i in range(12):
            seed = now if i == 0 else [
                v + random.uniform(-0.8, 0.8) for v in now]
            answer = self.solve_ik(first, seed)
            if answer:
                found.append(answer)
        found.sort(key=lambda q: sum(abs(a - b) for a, b in zip(q, now)))
        for q in found:
            if self.straight(q, [second]):
                return q
        return None

    # ---------- the task ----------
    def take(self, x, y, z):
        print("  1. Open the gripper")
        self.gripper(GRIPPER_OPEN)
        print("  2. Move in front of the glass")
        for degrees in (0, 15, -15, 30, -30, 45, -45):
            angle = math.radians(degrees)
            grasp = hand_pose(x, y, z, angle)
            front = shifted(grasp, -GAP * math.cos(angle), -GAP * math.sin(angle))
            entry = self.find_entry(front, grasp)
            if entry:
                break
        else:
            raise Failed("The glass is too far away or something is in the way.")
        self.go_joints(entry, "Move in front of the glass")
        print("  3. Go forward in a straight line")
        path = self.straight(self.positions(), [grasp])
        if not path:
            raise Failed("No straight path to the glass.")
        self.execute(path, "Go forward")
        print("  4. Close the gripper and hold the glass")
        self.attach()
        self.angle = angle
        self.gripper(GRIPPER_HOLD)

    def put(self, x, y):
        above = hand_pose(x, y, GLASS_Z + LIFT, self.angle)
        down = hand_pose(x, y, GLASS_Z, self.angle)
        print("  5. Lift the glass")
        path = self.straight(self.positions(), [self.lifted()])
        if path:
            self.execute(path, "Lift")
        print("  6. Carry it to the other place")
        path = self.straight(self.positions(), [above])
        if path and self.straight(self.end_of(path), [down]):
            self.execute(path, "Carry")            # keeps the glass upright
        else:
            entry = self.find_entry(above, down)
            if not entry:
                raise Failed("The new place cannot be reached.")
            self.go_joints(entry, "Carry")
        print("  7. Put it down")
        path = self.straight(self.positions(), [down])
        if not path:
            raise Failed("No straight path down to the table.")
        self.execute(path, "Put down")
        print("  8. Open the gripper and let go")
        self.gripper(GRIPPER_OPEN)
        self.detach()
        print("  9. Move back")
        back = shifted(down, -GAP * math.cos(self.angle),
                       -GAP * math.sin(self.angle))
        path = self.straight(self.positions(), [back])
        if path:
            self.execute(path, "Move back")

    def lifted(self):
        """The hand pose straight above the place where the glass was."""
        x, y = self.source
        return hand_pose(x, y, GLASS_Z + LIFT, self.angle)

    def go_home(self):
        print(" 10. Go back to the starting position")
        self.go_joints(HOME, "Go home")
        self.gripper(0.0)

    def pick(self):
        self.prepare()
        _, held = self.read_scene()
        if GLASS in held:
            if self.target is None:
                raise Failed("The glass is still in the hand from an earlier run. "
                             "Type  reset")
            print("The glass is still in the hand, so I will finish placing it.")
        else:
            x, y, z = self.glass_place()
            to_b = math.dist((x, y), SPOT_A) <= math.dist((x, y), SPOT_B)
            self.source = (x, y)
            self.target = SPOT_B if to_b else SPOT_A
            print("Moving the glass from " + ("A to B" if to_b else "B to A"))
            try:
                self.take(x, y, z)
            except Failed:
                if GLASS not in self.read_scene()[1]:
                    self.go_home()
                raise
        self.put(*self.target)
        self.go_home()
        x, y, _ = self.glass_place()
        name = "B" if self.target == SPOT_B else "A"
        print(f"DONE. The glass is now at {name} (x={x:.2f}, y={y:.2f}). "
              "The arm is at its starting position.\n")

    def reset(self):
        self.prepare(reset=True)
        self.target = None
        self.go_home()
        print("The glass is back at A.\n")


def main():
    # We handle Ctrl+C ourselves, so that the arm can be stopped first.
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    loop = PickLoop()
    try:
        loop.connect()
        loop.prepare()
    except Failed as problem:
        print(f"PROBLEM: {problem}")
        return 1
    except KeyboardInterrupt:
        return 1
    print("\nReady.  pick = move the glass   reset = glass back to A   "
          "exit = close   Ctrl+C = stop the arm\n")
    while True:
        try:
            word = input("command> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        try:
            if word == "pick":
                loop.pick()
            elif word == "reset":
                loop.reset()
            elif word in ("exit", "quit"):
                return 0
            elif word:
                print("Please type  pick,  reset  or  exit")
        except Failed as problem:
            print(f"PROBLEM: {problem}\n")
        except KeyboardInterrupt:
            loop.stop()
            print("\nSTOPPED. Type  pick  to continue or  reset  to start again.\n")


if __name__ == "__main__":
    sys.exit(main())
```

### avayo_camera_pick.py

Program 3, 451 lines. [Go to the commands](#3-camera-pick)

```python
#!/usr/bin/env python3
"""AVAYO camera pick: the webcam finds a real object, the simulated arm picks it.

Put a white A4 sheet in front of the webcam, long side left to right, and a
small bright flat object on it (a bottle cap is good). The sheet is the robot's
table. Where the object lies on the sheet is where the robot picks.

Keep this file in the same folder as avayo_pick_loop.py.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_camera_pick.py              (add  --camera 2  for another camera)

SIMULATION ONLY. The real object does not move. Never tested on real arms.
"""

import argparse
import math
import sys
import threading
import time
from collections import deque

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit("OpenCV is missing. Run:  sudo apt install -y python3-opencv")
try:
    import avayo_pick_loop as base
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "1. Is avayo_pick_loop.py in the same folder as this file?\n"
             "2. Did you run:  source ~/openarm2_ws/install/setup.bash")
import rclpy
from moveit_msgs.msg import ObjectColor, PlanningScene
from rclpy.signals import SignalHandlerOptions
from shape_msgs.msg import SolidPrimitive

# ---------------- Settings (metres, in the robot's world) ----------------
# The A4 sheet on the robot's table. x = forward, y = left (+) or right (-)
SHEET_NEAR, SHEET_FAR = 0.24, 0.45        # 0.21 m deep
SHEET_LEFT, SHEET_RIGHT = -0.02, -0.317   # 0.297 m wide
DROP = (0.30, -0.40)                      # place beside the sheet
base.TABLE_SIZE = (0.46, 0.75, 0.03)
base.TABLE_CENTRE = (0.43, -0.17)
# Colour search: raise these if the object is lost, lower if it finds too much
HUE_RANGE = 12
# -------------------------------------------------------------------------

SHEET = "avayo_sheet"
WINDOW = "AVAYO camera pick"
WINDOW_WIDTH = 900            # pixels; small enough to see RViz beside it


# ======================= 1. Camera: find the object =======================
def order_corners(points):
    """Sort 4 clicks: near-left, near-right, far-right, far-left.
    Near = low in the picture = close to the camera = close to the robot."""
    by_height = sorted(points, key=lambda p: -p[1])
    near = sorted(by_height[:2])
    far = sorted(by_height[2:])
    return np.array([near[0], near[1], far[1], far[0]], np.float32)


def sheet_map(corners):
    """Homography: a 3x3 matrix H that turns a picture point (u, v) into a
    robot point:  [X, Y, W] = H * [u, v, 1],   x = X / W,   y = Y / W"""
    robot = np.array([[SHEET_NEAR, SHEET_LEFT], [SHEET_NEAR, SHEET_RIGHT],
                      [SHEET_FAR, SHEET_RIGHT], [SHEET_FAR, SHEET_LEFT]],
                     np.float32)
    return cv2.getPerspectiveTransform(corners, robot)


def to_robot(matrix, u, v):
    x, y = cv2.perspectiveTransform(np.array([[[u, v]]], np.float32), matrix)[0][0]
    return float(x), float(y)


def corners_ok(corners, shape):
    area = cv2.contourArea(corners)
    return cv2.isContourConvex(corners.astype(np.int32)) and \
        area > 0.03 * shape[0] * shape[1]


def learn_colour(frame, u, v):
    """Read the colour at the click. None = not bright enough."""
    patch = frame[max(0, v - 4):v + 5, max(0, u - 4):u + 5]
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(int)
    first = hsv[len(hsv) // 2][0]
    # Hue is a circle (0 = 180 = red), so average the differences.
    hue = (first + np.median((hsv[:, 0] - first + 90) % 180 - 90)) % 180
    sat, val = np.median(hsv[:, 1]), np.median(hsv[:, 2])
    if sat < 80 or val < 50:
        return None
    bgr = np.median(patch.reshape(-1, 3), axis=0) / 255.0
    return int(hue), int(sat), int(val), tuple(float(c) for c in bgr)


def find_object(frame, colour, corners):
    """Return the middle (u, v) and outline of the object, or None."""
    hue, sat, val, _ = colour
    hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (5, 5), 0), cv2.COLOR_BGR2HSV)
    h, s, v = [c.astype(np.int16) for c in cv2.split(hsv)]
    near_hue = np.abs((h - hue + 90) % 180 - 90) <= HUE_RANGE
    mask = (near_hue & (s > max(60, sat * 0.5)) & (v > max(40, val * 0.35)))
    mask = mask.astype(np.uint8) * 255
    sheet = np.zeros_like(mask)
    cv2.fillConvexPoly(sheet, corners.astype(np.int32), 255)
    mask &= sheet                                  # look only on the paper
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    outlines = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                cv2.CHAIN_APPROX_SIMPLE)[-2]
    if not outlines:
        return None
    biggest = max(outlines, key=cv2.contourArea)
    if cv2.contourArea(biggest) < 0.002 * cv2.contourArea(corners):
        return None
    m = cv2.moments(biggest)
    return m["m10"] / m["m00"], m["m01"] / m["m00"], biggest


# ========================= 2. Robot: move the arm =========================
class Stopped(Exception):
    pass


class CameraArm(base.PickLoop):
    """The arm from avayo_pick_loop.py, with a stop button and a glass that
    can be put at any place."""

    def __init__(self):
        super().__init__()
        self.stop_now = threading.Event()
        self.colour = (0.1, 0.8, 0.1)

    def wait(self, future, seconds, can_stop=True):
        end = time.monotonic() + seconds
        while not future.done():
            if can_stop and self.stop_now.is_set():
                raise Stopped
            if time.monotonic() > end:
                raise base.Failed("MoveIt did not answer. Restart Terminal 1.")
            rclpy.spin_until_future_complete(self.node, future, timeout_sec=0.05)
        return future.result()

    def run(self, client, goal):
        handle = self.wait(client.send_goal_async(goal), 30.0, can_stop=False)
        if not handle.accepted:
            raise base.Failed("The robot refused the motion.")
        self.goal = handle
        result = self.wait(handle.get_result_async(), 90.0).result
        self.goal = None
        return result

    def paint(self, scene, name, rgb):
        item = ObjectColor(id=name)
        item.color.r, item.color.g, item.color.b = rgb
        item.color.a = 1.0
        scene.object_colors.append(item)

    def build_table(self):
        base.SPOT_A = DROP
        self.prepare(reset=True)
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            SHEET, SolidPrimitive.BOX,
            (SHEET_FAR - SHEET_NEAR, SHEET_LEFT - SHEET_RIGHT, 0.001),
            (SHEET_NEAR + SHEET_FAR) / 2, (SHEET_LEFT + SHEET_RIGHT) / 2,
            base.TABLE_TOP + 0.0005))
        self.paint(scene, SHEET, (1.0, 1.0, 1.0))
        self.paint(scene, base.TABLE, (0.45, 0.32, 0.2))
        self.apply(scene)

    def show_glass(self, x, y):
        """Move the simulated glass to the place the camera sees."""
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            base.GLASS, SolidPrimitive.CYLINDER,
            (base.GLASS_HEIGHT, base.GLASS_RADIUS), x, y, base.GLASS_Z))
        self.paint(scene, base.GLASS, self.colour)
        self.apply(scene)

    def holding(self):
        return base.GLASS in self.read_scene()[1]

    def pick_at(self, place):
        if self.holding():
            print("The glass is still in the hand, so I will finish placing it.")
        elif place is None:
            raise base.Failed("I cannot see a still object yet.")
        else:
            x, y = place
            print(f"Camera sees the object at x={x:.3f}, y={y:.3f}")
            self.show_glass(x, y)
            self.source = place
            try:
                self.take(x, y, base.GLASS_Z)
            except base.Failed:
                if not self.holding():
                    self.go_home()
                raise
        self.put(*DROP)
        self.go_home()
        print("DONE. The arm is at its starting position.\n")


class Worker(threading.Thread):
    """Moves the arm in the background, so the camera picture never freezes."""

    def __init__(self, arm):
        super().__init__(daemon=True)
        self.arm = arm
        self.seen = None          # newest (x, y) from the camera
        self.wanted = False       # True when P is pressed
        self.job = None           # place to pick
        self.in_hand = False      # the arm was stopped while holding the glass
        self.busy = False
        self.quit = False
        self.message = "Ready"

    def pick(self, place):
        if not self.busy and not self.wanted:
            self.arm.stop_now.clear()
            self.job = place
            self.wanted = True

    def stop_arm(self):
        self.arm.stop_now.set()

    def run(self):
        shown = None              # where the simulated glass stands now
        waiting = False           # after a pick, until the object is moved
        while not self.quit:
            try:
                if self.wanted:
                    self.busy, place = True, self.job or shown
                    self.message = "Arm is moving"
                    self.arm.pick_at(self.job)
                    self.in_hand = False
                    shown, waiting = place, True
                    self.message = "DONE. Move the object, then press P"
                elif self.seen is not None and not self.in_hand:
                    limit = 0.02 if waiting else 0.004
                    if shown is None or math.dist(self.seen, shown) > limit:
                        place = self.seen
                        self.arm.show_glass(*place)
                        shown, waiting = place, False
                        self.message = "Ready"
            except Stopped:
                self.arm.stop_now.clear()
                shown, waiting = place, True
                try:
                    self.arm.stop()
                    self.in_hand = self.arm.holding()
                except base.Failed:
                    pass
                self.message = "STOPPED. Press P to continue"
                print("STOPPED. Press P to continue.\n")
            except base.Failed as problem:
                shown, waiting = place, True
                self.message = f"PROBLEM: {problem}"
                print(self.message + "\n")
                try:
                    self.in_hand = self.arm.holding()
                except base.Failed:
                    pass             # MoveIt is gone; the message says so
                time.sleep(1.0)
            finally:
                if self.busy:
                    self.busy, self.wanted, self.job = False, False, None
            time.sleep(0.05)


# ======================== 3. Window: show and click ========================
class Screen:
    def __init__(self, worker):
        self.worker = worker
        self.restart()

    def restart(self):
        self.clicks = []
        self.corners = self.matrix = self.colour = None
        self.places = deque(maxlen=12)
        self.note = ""
        self.worker.seen = None

    def on_mouse(self, event, u, v, *_):
        if event != cv2.EVENT_LBUTTONDOWN or self.frame is None:
            return
        shrink = min(1.0, WINDOW_WIDTH / self.frame.shape[1])
        u, v = int(u / shrink), int(v / shrink)     # window -> camera pixels
        self.note = ""
        if self.corners is None:
            self.clicks.append((u, v))
            if len(self.clicks) == 4:
                corners = order_corners(self.clicks)
                if corners_ok(corners, self.frame.shape):
                    self.corners, self.matrix = corners, sheet_map(corners)
                else:
                    self.note = "Those 4 points are not a sheet. Click again."
                self.clicks = []
        else:
            colour = learn_colour(self.frame, u, v)
            if colour is None:
                self.note = "Colour too weak. Use a brighter object or more light."
            else:
                self.colour = colour
                self.places.clear()
                self.worker.arm.colour = tuple(reversed(colour[3]))

    def steady(self):
        """The middle of the last places, if the object is lying still."""
        if len(self.places) < self.places.maxlen:
            return None
        pts = np.array(self.places)
        if np.ptp(pts, axis=0).max() > 0.01:
            return None
        return tuple(float(c) for c in np.median(pts, axis=0))

    def update(self, frame):
        self.frame = frame
        view = frame.copy()
        place = None
        for p in self.clicks:
            cv2.circle(view, p, 6, (0, 200, 255), -1)
        if self.corners is None:
            top = f"STEP 1: click the 4 corners of the A4 sheet ({len(self.clicks)} of 4)"
        else:
            cv2.polylines(view, [self.corners.astype(np.int32)], True, (0, 200, 255), 2)
            if self.colour is None:
                top = "STEP 2: click on the object"
            else:
                found = find_object(frame, self.colour, self.corners)
                if found:
                    u, v, outline = found
                    self.places.append(to_robot(self.matrix, u, v))
                    place = self.steady()
                    x, y = self.places[-1]
                    cv2.drawContours(view, [outline], -1, (0, 255, 0), 2)
                    cv2.drawMarker(view, (int(u), int(v)), (0, 0, 255),
                                   cv2.MARKER_CROSS, 24, 2)
                    self.text(view, f"x={x:.3f} y={y:.3f} m",
                              (int(u) + 50, int(v) - 34), 0.8)
                    top = "P = pick" if place else "Hold still ..."
                else:
                    self.places.clear()
                    top = "Object not seen. Put it on the paper, or click on it again"
        self.worker.seen = place
        self.text(view, top, (14, 38), 1.0)
        self.text(view, self.note or self.worker.message, (14, 82), 0.85)
        self.text(view, "P pick   SPACE stop   R new corners   Q quit",
                  (14, view.shape[0] - 18), 0.8)
        return view

    @staticmethod
    def text(view, words, where, size):
        font = cv2.FONT_HERSHEY_SIMPLEX
        (w, h), _ = cv2.getTextSize(words, font, size, 1)
        x, y = where
        cv2.rectangle(view, (x - 5, y - h - 6), (x + w + 5, y + 7), (40, 40, 40), -1)
        cv2.putText(view, words, where, font, size, (255, 255, 255), 1, cv2.LINE_AA)

    def on_key(self, key):
        """Returns False when the program should close."""
        if key in (ord("q"), 27):
            return False
        if key == ord(" "):
            if self.worker.busy:
                self.worker.stop_arm()
        elif key == ord("r"):
            self.restart()
        elif key == ord("p"):
            place = self.worker.seen
            if self.worker.busy:
                self.note = ""
            elif place or self.worker.in_hand:
                self.note = ""
                self.worker.pick(place)
            else:
                self.note = "I cannot see a still object yet."
        return True


def open_camera(number):
    camera = cv2.VideoCapture(number)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    for _ in range(20):
        good, _ = camera.read()
        if good:
            return camera
        time.sleep(0.1)
    raise base.Failed(f"Camera {number} did not open. Close other camera programs "
                      "(also the AVAYO dashboard), or try  --camera 2")


def main():
    parser = argparse.ArgumentParser(description="Webcam pick and place (simulation)")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        camera = open_camera(options.camera)
        arm = CameraArm()
        arm.connect()
        arm.build_table()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Follow the steps in the camera window.\n")
    worker = Worker(arm)
    screen = Screen(worker)
    screen.frame = None
    worker.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    cv2.setMouseCallback(WINDOW, screen.on_mouse)
    try:
        missed = 0
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                view = screen.update(frame)
                shrink = min(1.0, WINDOW_WIDTH / view.shape[1])
                cv2.imshow(WINDOW, cv2.resize(view, None, fx=shrink, fy=shrink,
                                              interpolation=cv2.INTER_AREA))
            key = cv2.waitKey(15) & 0xFF
            if key != 255 and not screen.on_key(ord(chr(key).lower())):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    worker.quit = True
    worker.stop_arm()
    worker.join(timeout=5.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### avayo_mimic_pick.py

Program 4, 789 lines. [Go to the commands](#4-mimic-pick-one-object)

```python
#!/usr/bin/env python3
"""AVAYO mimic pick: pick up a real bottle or cup, and the simulated arm copies.

The webcam follows your hand and the object. The right arm of the simulated
OpenArm 2.0 follows your hand left/right and up/down, closes its gripper when
you grip the object, carries the glass with you and lets go when you let go.

Keep this file in the same folder as avayo_pick_loop.py.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_mimic_pick.py               (add  --camera 2  for another camera)

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
One camera cannot measure depth, so moving the object towards or away from the
camera is not copied. The robot also has its own way of holding the glass.
"""

import argparse
import math
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

VENV = Path.home() / ".avayo_dashboard_venv/bin/python"
try:
    import mediapipe as mp
except ImportError:
    # The AVAYO dashboard already installed MediaPipe in its own environment.
    if VENV.exists() and os.environ.get("AVAYO_RESTARTED") != "1":
        os.environ["AVAYO_RESTARTED"] = "1"
        os.execv(str(VENV), [str(VENV)] + sys.argv)
    sys.exit("MediaPipe is missing. Start the AVAYO dashboard once, because it "
             "installs it:\n  cd ~/avayo_dashboard && bash run.sh --sim")
import cv2
import numpy as np
try:
    import avayo_pick_loop as base
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "1. Is avayo_pick_loop.py in the same folder as this file?\n"
             "2. Did you run:  source ~/openarm2_ws/install/setup.bash")
import rclpy
from mediapipe.tasks.python import BaseOptions, vision
from moveit_msgs.msg import ObjectColor, PlanningScene
from moveit_msgs.srv import GetStateValidity
from rclpy.signals import SignalHandlerOptions
from shape_msgs.msg import SolidPrimitive
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

# ---------------- Settings (metres, in the robot's world) ----------------
DEPTH = 0.36                       # how far in front of the robot the glass is
Y_LEFT, Y_RIGHT = -0.02, -0.34     # the robot's sideways range
Z_TOP = 0.62                       # highest place of the hand
PICTURE_PART = 0.8                 # this much of the picture width = the range
HAND_SPEED = 0.45                  # fastest robot hand speed, metres per second
# Things the detector may use, with their numbers in the COCO list of 80 objects
OBJECTS = {32: "ball", 39: "bottle", 40: "glass", 41: "cup", 45: "bowl",
           46: "banana", 47: "apple", 49: "orange", 64: "mouse", 65: "remote",
           67: "phone", 75: "vase", 77: "teddy bear"}
MIN_SCORE = 0.30                   # lower = finds more, but more mistakes
# -------------------------------------------------------------------------
base.TABLE_SIZE = (0.46, 0.75, 0.03)
base.TABLE_CENTRE = (0.43, -0.17)
base.SPOT_A = (DEPTH, (Y_LEFT + Y_RIGHT) / 2)

WINDOW = "AVAYO mimic pick"
WINDOW_WIDTH = 900
MODELS = Path.home() / ".cache/avayo_dashboard"
SITE = "https://storage.googleapis.com/mediapipe-models"
HAND_MODEL = ("hand_landmarker.task",
              f"{SITE}/hand_landmarker/hand_landmarker/float16/latest/")
OBJECT_MODEL = ("object_detection_yolox_2022nov.onnx",
                "https://media.githubusercontent.com/media/opencv/opencv_zoo/"
                "main/models/object_detection_yolox/")


# ================== 1. Eyes: find the hand and the object ==================
def model_file(name, folder):
    path = MODELS / name
    if not path.exists():
        print(f"Downloading {name} (only the first time) ...")
        MODELS.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        try:
            urllib.request.urlretrieve(folder + name, part)
        except OSError as problem:
            raise base.Failed(f"Could not download {name}: {problem}. "
                              "Check the internet and try again.")
        part.rename(path)
    return str(path)


class Hand:
    """One hand in the picture."""

    def __init__(self, points, world, width, height):
        self.dots = np.array([[p.x * width, p.y * height] for p in points])
        self.palm = self.dots[[0, 5, 9, 13, 17]].mean(axis=0)
        self.size = np.linalg.norm(self.dots[9] - self.dots[0])
        joints = np.array([[p.x, p.y, p.z] for p in world])
        bends = []
        for first in (5, 9, 13, 17):         # the four fingers
            a = joints[first + 1] - joints[first]
            b = joints[first + 3] - joints[first + 1]
            cos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
            bends.append(math.degrees(math.acos(np.clip(cos, -1, 1))))
        self.bend = float(np.mean(bends))    # 0 = straight, 90+ = fist


class ObjectFinder(threading.Thread):
    """Finds objects with YOLOX. It has its own thread, because it is slow."""

    SIZE = 640

    def __init__(self):
        super().__init__(daemon=True)
        self.net = cv2.dnn.readNetFromONNX(model_file(*OBJECT_MODEL))
        cells, steps = [], []
        for step in (8, 16, 32):             # YOLOX looks at three grid sizes
            n = self.SIZE // step
            y, x = np.mgrid[:n, :n]
            cells.append(np.stack([x, y], -1).reshape(-1, 2))
            steps.append(np.full((n * n, 1), step))
        self.cells, self.steps = np.vstack(cells), np.vstack(steps)
        self.picture = None
        self.results = []        # [(name, score, box)], box = x1, y1, x2, y2
        self.taken = 0.0         # when that picture was taken
        self.count = 0
        self.quit = False

    def find(self, frame):
        size = self.SIZE
        scale = min(size / frame.shape[0], size / frame.shape[1])
        w, h = int(frame.shape[1] * scale), int(frame.shape[0] * scale)
        square = np.full((size, size, 3), 114, np.uint8)
        square[:h, :w] = cv2.resize(frame, (w, h))
        self.net.setInput(cv2.dnn.blobFromImage(square.astype(np.float32)))
        out = self.net.forward().reshape(-1, 85)
        kinds = np.array(list(OBJECTS))
        scores = out[:, 4:5] * out[:, 5:][:, kinds]
        best, kind = scores.max(axis=1), scores.argmax(axis=1)
        good = best > MIN_SCORE
        if not good.any():
            return []
        centre = (out[good, :2] + self.cells[good]) * self.steps[good] / scale
        extent = np.exp(out[good, 2:4]) * self.steps[good] / scale
        best, kind = best[good], kind[good]
        corner = centre - extent / 2
        keep = cv2.dnn.NMSBoxes(np.hstack([corner, extent]).tolist(),
                                best.tolist(), MIN_SCORE, 0.5)
        return [(OBJECTS[int(kinds[kind[i]])], float(best[i]),
                 np.concatenate([corner[i], corner[i] + extent[i]]))
                for i in np.array(keep).flatten()]

    def run(self):
        while not self.quit:
            picture, self.picture = self.picture, None
            if picture is None:
                time.sleep(0.005)
                continue
            frame, taken = picture
            self.results, self.taken = self.find(frame), taken
            self.count += 1


def outside(point, box):
    """Distance from a point to a box; 0 if the point is inside."""
    dx = max(box[0] - point[0], 0, point[0] - box[2])
    dy = max(box[1] - point[1], 0, point[1] - box[3])
    return math.hypot(dx, dy)


def middle(box):
    return np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])


class Watcher:
    """Understands what the person is doing: near, gripping, letting go.

    Gripping: the hand is at the object and closed, or the object moves.
              (A bottle does not move by itself, so this also works while the
              camera cannot see the hand.)
    Letting go: the hand goes away, or the object stands still on the table
              and no hand is seen."""

    def __init__(self):
        self.box = None            # where the object is
        self.name = ""
        self.box_time = -9.0
        self.rest = None           # middle of the object when it last lay still
        self.hand = None
        self.hand_time = -9.0
        self.held = False
        self.grip = None           # from the palm to the middle of the object
        self.size = 60.0           # smoothed hand size in pixels
        self.since_grip = self.since_away = None
        self.path = []             # (time, place) of the object, last second
        self.palms = []            # (time, place) of the hand, last second
        self.palm_then = None      # the hand when the object picture was taken
        self.gap = None            # distance hand - object at that moment
        self.table = None          # height of the table in the picture

    def choose(self, point):
        """The person clicked: follow the object there."""
        self.wish = np.array(point, float)
        self.gap = None
        self.box, self.held, self.rest, self.path = None, False, None, []

    wish = None
    far_count = 0

    def see_objects(self, results, taken, now):
        if not results:
            return
        aim = self.wish
        if self.held and self.guided(now):
            aim = self.hand.palm + self.grip
        elif self.box is not None:
            aim = middle(self.box)
        if aim is None:            # nothing chosen yet: take the clearest one
            name, _, box = max(results, key=lambda r: r[1] * math.sqrt(
                (r[2][2] - r[2][0]) * (r[2][3] - r[2][1])))
        else:
            name, _, box = min(results, key=lambda r: outside(aim, r[2])
                               + 0.3 * np.linalg.norm(middle(r[2]) - aim))
            # A box far from the last place is probably another thing.
            reach = 2.5 * max(box[2] - box[0], box[3] - box[1])
            if np.linalg.norm(middle(box) - aim) > reach and now - self.box_time < 2:
                return
        fresh = self.box is None or now - self.box_time > 1.0
        # Smooth small shaking, but follow a real movement at once.
        if not fresh and np.linalg.norm(middle(box) - middle(self.box)) < 0.15 * self.size:
            box = 0.5 * self.box + 0.5 * box
        self.box = box
        self.name, self.box_time, self.wish = name, now, None
        self.path = [p for p in self.path if now - p[0] < 0.8] + [(now, middle(box))]
        # The object result is a little old. Compare it with the hand at the
        # same moment, or they look far apart when both move fast.
        self.palm_then = None
        if self.palms:
            when, palm = min(self.palms, key=lambda p: abs(p[0] - taken))
            if abs(when - taken) < 0.12:
                self.palm_then = palm
        self.gap = None if self.palm_then is None else outside(self.palm_then, box)
        self.far_count = self.far_count + 1 \
            if self.gap is not None and self.gap > self.size else 0

    def see_hands(self, hands, now):
        if not hands:
            return
        if self.held and self.hand is not None:
            goal = self.hand.palm
        elif self.box is not None:
            goal = middle(self.box)
        elif self.hand is not None:
            goal = self.hand.palm
        else:
            goal = hands[0].palm
        hand = min(hands, key=lambda h: np.linalg.norm(h.palm - goal))
        if self.hand is not None and now - self.hand_time < 0.3 and \
                np.linalg.norm(hand.palm - self.hand.palm) < 2 * self.size:
            hand.palm = 0.4 * self.hand.palm + 0.6 * hand.palm       # less shaking
        self.size = 0.8 * self.size + 0.2 * hand.size
        self.hand, self.hand_time = hand, now
        self.palms = [p for p in self.palms if now - p[0] < 1.0] + [(now, hand.palm)]

    def guided(self, now):
        """True if the hand that holds the object is visible."""
        return self.grip is not None and now - self.hand_time < 0.25

    def lies_still(self, now):
        if len(self.path) < 3 or now - self.path[0][0] < 0.6:
            return False
        return np.ptp(np.array([p[1] for p in self.path]), axis=0).max() \
            < 0.25 * self.size

    def think(self, now):
        """Decide if the object is held. Returns "grip", "let go" or None."""
        seen = self.box is not None and now - self.box_time < 0.6
        hand = self.hand if now - self.hand_time < 0.25 else None
        near = hand is not None and seen and self.gap is not None \
            and self.gap < 0.7 * self.size
        far = hand is not None and seen and self.far_count >= 2
        place = middle(self.box) if seen else None

        if not self.held:
            if not seen:
                self.since_grip = None
                return None
            if self.rest is None:
                self.rest = place
            moved = np.linalg.norm(place - self.rest) > 0.5 * self.size
            if (near and hand.bend > 45) or (moved and not far):
                self.since_grip = self.since_grip or now
                if now - self.since_grip >= 0.15:
                    self.held, self.since_away = True, None
                    self.table = self.rest[1]
                    self.grip = place - self.palm_then if near else None
                    return "grip"
            else:
                self.since_grip = None
                if self.lies_still(now) or far:
                    self.rest = place
            return None

        # The object is held.
        if hand is None:
            self.grip = None                 # measure it again when it is back
        elif self.grip is None and near:
            self.grip = place - self.palm_then
        on_table = seen and self.table - place[1] < 0.6 * self.size
        if far:
            leaving, patience = True, 0.1
        elif hand is None and seen:
            leaving, patience = on_table and self.lies_still(now), 0.3
        else:                                # nothing is visible any more
            leaving, patience = hand is None and not seen, 2.0
        if not leaving:
            self.since_away = None
            return None
        self.since_away = self.since_away or now
        if now - self.since_away < patience:
            return None
        self.held, self.since_grip, self.grip = False, None, None
        if seen:
            self.rest = place
        return "let go"

    def object_place(self, now):
        """Middle of the object in the picture. While it is held, the hand
        covers part of it, so a visible hand is the better measurement."""
        if self.held and self.guided(now):
            return self.hand.palm + self.grip
        return None if self.box is None else middle(self.box)


class PictureMap:
    """Picture pixels -> robot metres. The same scale is used for sideways and
    up, so the path keeps its shape."""

    def __init__(self, width):
        self.width = width
        self.metres = (Y_LEFT - Y_RIGHT) / (PICTURE_PART * width)

    def y(self, u):
        # Mirror picture: right in the picture = left (+y) of the robot, which
        # is also right on the screen when RViz shows the robot from the front.
        y = (Y_LEFT + Y_RIGHT) / 2 + (u - self.width / 2) * self.metres
        return float(np.clip(y, Y_RIGHT, Y_LEFT))

    def z(self, v, table_v):
        z = base.GLASS_Z + (table_v - v) * self.metres
        return float(np.clip(z, base.GLASS_Z, Z_TOP))


# ================== 2. Arm maths: hand position -> 7 joints ==================
# From the official OpenArm 2.0 model (right arm): joint places and axes.
LINKS = np.array([[0, -.0925, .697], [0, -.06, 0], [0, 0, -.06625],
                  [0, 0, -.15375], [0, 0, -.0955], [0, 0, -.1205], [0, 0, 0]])
AXES = np.array([[0, -1, 0], [-1, 0, 0], [0, 0, -1], [0, -1, 0],
                 [0, 0, -1], [0, 1, 0], [1, 0, 0]], float)
LOW = np.array([-1.39, -.17, -1.56, 0.02, -1.56, -.78, -1.56])
HIGH = np.array([3.48, 3.30, 1.56, 2.43, 1.56, .78, 1.56])
FORWARD = np.array([[0., 0, -1], [0, 1, 0], [1, 0, 0]])     # hand points forward


def turn(axis, angle):
    x, y, z = axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(angle) * k + (1 - math.cos(angle)) * k @ k


def forward(q):
    """Forward kinematics: joint angles -> hand place, direction and Jacobian."""
    rotation, place = np.eye(3), np.zeros(3)
    origins, axes = [], []
    for link, axis, angle in zip(LINKS, AXES, q):
        place = place + rotation @ link
        origins.append(place)
        axes.append(rotation @ axis)
        rotation = rotation @ turn(axis, angle)
    axes = np.array(axes)
    lever = np.cross(axes, place - np.array(origins))
    return place, rotation, np.vstack([lever.T, axes.T])


def inverse(goal, start, rest):
    """Inverse kinematics in small steps (damped least squares):
        dq = J^T (J J^T + d I)^-1 * error
    The free 7th direction is used to stay near a comfortable pose."""
    q = np.array(start, float)
    for _ in range(12):
        place, rotation, jac = forward(q)
        twist = 0.5 * sum(np.cross(rotation[:, i], FORWARD[:, i]) for i in range(3))
        error = np.concatenate([goal - place, twist])
        if np.linalg.norm(error[:3]) < 5e-4 and np.linalg.norm(twist) < 2e-3:
            break
        pseudo = jac.T @ np.linalg.inv(jac @ jac.T + 1e-4 * np.eye(6))
        step = pseudo @ error + (np.eye(7) - pseudo @ jac) @ (0.05 * (rest - q))
        q = np.clip(q + np.clip(step, -0.2, 0.2), LOW, HIGH)
    return q


# ====================== 3. Robot: copy the person live ======================
class MimicArm(base.PickLoop):
    STEP = 0.05                    # seconds between commands (20 per second)

    def __init__(self):
        super().__init__()
        self.check = self.node.create_client(GetStateValidity, "/check_state_validity")
        self.arm_topic = self.node.create_publisher(
            JointTrajectory, "/right_joint_trajectory_controller/joint_trajectory", 1)
        self.finger_topic = self.node.create_publisher(
            JointTrajectory, "/right_gripper_controller/joint_trajectory", 1)
        self.q = None              # the joint angles we command
        self.rest_pose = None

    def show_glass(self, y, colour=(0.1, 0.8, 0.1)):
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            base.GLASS, SolidPrimitive.CYLINDER,
            (base.GLASS_HEIGHT, base.GLASS_RADIUS), DEPTH, y, base.GLASS_Z))
        item = ObjectColor(id=base.GLASS)
        item.color.r, item.color.g, item.color.b = colour
        item.color.a = 1.0
        scene.object_colors.append(item)
        self.apply(scene)

    def build(self):
        if not self.check.wait_for_service(timeout_sec=20.0):
            raise base.Failed("MoveIt is not ready. Restart Terminal 1.")
        self.prepare(reset=True)
        self.show_glass(base.SPOT_A[1])

    def get_ready(self):
        """Move safely from any pose to the place where copying starts."""
        self.gripper(base.GRIPPER_OPEN)
        y = (Y_LEFT + Y_RIGHT) / 2
        above = base.hand_pose(DEPTH - base.GAP, y, base.GLASS_Z + 0.05, 0.0)
        for i in range(20):
            seed = np.array([0.1, 0.1, 0, 1.3, 0, 0, 0]) + \
                (0 if i == 0 else np.random.uniform(-0.4, 0.4, 7))
            pose = self.solve_ik(above, seed.tolist())
            if pose:
                break
        else:
            raise base.Failed("The arm cannot reach its start place.")
        self.go_joints(pose, "Get ready")
        self.q = np.array(self.positions())
        self.rest_pose = self.q.copy()

    def tip(self):
        """Where the fingertips are now (from the commanded joints)."""
        place, rotation, _ = forward(self.q)
        return place - rotation[:, 2] * base.FINGER_LENGTH

    def is_safe(self, q):
        request = GetStateValidity.Request(robot_state=self.state(q), group_name=base.ARM)
        return self.call(self.check, request).valid

    def send(self, topic, names, values, seconds):
        msg = JointTrajectory(joint_names=names)
        point = JointTrajectoryPoint(positions=[float(v) for v in values])
        point.time_from_start.sec = int(seconds)
        point.time_from_start.nanosec = int((seconds % 1) * 1e9)
        msg.points = [point]
        topic.publish(msg)

    def fingers(self, value, seconds=0.35):
        self.send(self.finger_topic, [base.FINGER_JOINT], [value], seconds)

    def step_to(self, goal):
        """One small step of the fingertips towards the goal.
        Returns the distance left, or None if a collision is in the way."""
        now = self.tip()
        way = np.asarray(goal) - now
        distance = np.linalg.norm(way)
        # Fast when far away, softer when close.
        speed = min(HAND_SPEED, 6.0 * distance)
        if distance > 1e-4:
            now = now + way * min(1.0, speed * self.STEP / distance)
        q = inverse(now - np.array([base.FINGER_LENGTH, 0, 0]), self.q, self.rest_pose)
        change = np.abs(q - self.q).max()
        if change > 0.12:                          # joint speed limit
            q = self.q + (q - self.q) * 0.12 / change
        if not self.is_safe(q):
            return None
        self.q = q
        self.send(self.arm_topic, list(base.JOINTS), q, 2 * self.STEP)
        return distance


class Robot(threading.Thread):
    """Runs beside the camera. Stages:
    FOLLOW -> REACH -> CARRY -> LOWER -> BACK -> FOLLOW ..."""

    def __init__(self, arm):
        super().__init__(daemon=True)
        self.arm = arm
        self.quit = False
        self.wish = ""             # "start", "stop" or "home", from the keys
        self.active = False
        self.stage = "FOLLOW"
        self.message = "Press SPACE to start copying"
        # Written by the camera thread:
        self.hand = None           # (y, z) of the person's hand
        self.thing = None          # (y, z) of the object
        self.held = False
        self.alive = 0.0           # time of the last camera picture
        self.log = None            # used by the tests

    def go(self, stage):
        self.stage, self.since, self.blocked = stage, time.monotonic(), 0

    def begin(self):
        self.message = "Getting ready ..."
        if base.GLASS not in self.arm.read_scene()[1]:
            self.arm.get_ready()
            self.go("BACK")
        self.goal = self.arm.tip()
        self.active = True
        self.message = "Copying you"

    def let_go(self):
        self.arm.fingers(base.GRIPPER_OPEN)
        self.arm.detach()
        self.go("BACK")

    def home(self):
        self.active = False
        self.message = "Going home ..."
        if base.GLASS in self.arm.read_scene()[1]:
            y = self.arm.tip()[1]
            for _ in range(200):
                left = self.arm.step_to((DEPTH, y, base.GLASS_Z))
                if left is None or left < 0.004:
                    break
                time.sleep(self.arm.STEP)
            self.let_go()
            for _ in range(40):
                self.arm.step_to((DEPTH - base.GAP, y, base.GLASS_Z))
                time.sleep(self.arm.STEP)
            self.arm.gripper(base.GRIPPER_OPEN)
        self.arm.go_home()
        self.go("FOLLOW")
        self.message = "Press SPACE to start copying"

    def follow_glass(self):
        """While nobody holds it, the simulated glass stands where yours is."""
        if self.thing and not self.held:
            y = self.thing[0]
            if self.shown is None or abs(y - self.shown) > 0.006:
                self.arm.show_glass(y)
                self.shown = y

    def tick(self):
        """One step, 20 times per second."""
        arm, stage = self.arm, self.stage
        front = DEPTH - base.GAP
        if stage == "FOLLOW":
            self.follow_glass()
            if self.held and self.shown is not None:
                self.go("REACH")
            elif self.hand:
                self.goal = (front, self.hand[0], self.hand[1])
        elif stage == "REACH":
            # First in front of the glass, then straight forward.
            tip = arm.tip()
            lined_up = abs(tip[1] - self.shown) < 0.006 and \
                abs(tip[2] - base.GLASS_Z) < 0.006
            self.goal = (DEPTH if lined_up or tip[0] > front + 0.01 else front,
                         self.shown, base.GLASS_Z)
        elif stage == "CARRY":
            if self.held and self.thing:
                self.goal = (DEPTH, *self.thing)
            elif not self.held:
                y = self.thing[0] if self.thing else arm.tip()[1]
                self.drop = y
                self.go("LOWER")
        elif stage == "LOWER":
            if self.thing and not self.held:
                self.drop = self.thing[0]
            self.goal = (DEPTH, self.drop, base.GLASS_Z)
        elif stage == "BACK":
            self.goal = (front, arm.tip()[1], base.GLASS_Z)

        left = arm.step_to(self.goal)
        self.blocked = self.blocked + 1 if left is None else 0
        if self.blocked > 60 and self.stage in ("REACH", "LOWER", "BACK"):
            raise base.Failed("Something is in the way of the arm.")
        if left is None:
            return
        now = time.monotonic()
        if self.stage == "REACH" and left < 0.006 and self.goal[0] == DEPTH:
            arm.attach()
            arm.fingers(base.GRIPPER_HOLD)
            self.go("CARRY")
        elif self.stage == "LOWER" and left < 0.004:
            self.let_go()
            self.shown = arm.tip()[1]
        elif self.stage == "BACK" and (left < 0.01 or now - self.since > 2.0):
            self.go("FOLLOW")

    def run(self):
        self.shown = base.SPOT_A[1]
        self.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish == "start":
                    self.begin()
                elif wish == "stop":
                    self.active = False
                    self.message = "STOPPED. SPACE = continue, H = home"
                elif wish == "home":
                    self.home()
                elif self.active and start - self.alive < 0.5:
                    self.tick()     # no new picture for 0.5 s = the arm waits
                elif not self.active and self.stage == "FOLLOW":
                    self.follow_glass()
                if self.log is not None and self.arm.q is not None:
                    self.log.append((start, self.stage, *self.arm.tip()))
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            time.sleep(max(0.0, self.arm.STEP - (time.monotonic() - start)))


# ========================= 4. Window and main loop =========================
BONES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9),
         (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16),
         (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]
STAGES = {"FOLLOW": "following your hand", "REACH": "reaching for the glass",
          "CARRY": "carrying the glass", "LOWER": "putting it down",
          "BACK": "moving back"}


def write(view, words, x, y, size=0.8, colour=(255, 255, 255)):
    font = cv2.FONT_HERSHEY_SIMPLEX
    (w, h), _ = cv2.getTextSize(words, font, size, 1)
    cv2.rectangle(view, (x - 5, y - h - 6), (x + w + 5, y + 7), (40, 40, 40), -1)
    cv2.putText(view, words, (x, y), font, size, colour, 1, cv2.LINE_AA)


def draw(view, watcher, robot, now):
    hand_ok = now - watcher.hand_time < 0.3
    box_ok = watcher.box is not None and now - watcher.box_time < 0.7
    colour = (0, 200, 0) if watcher.held else (0, 200, 255)
    if box_ok:
        shift = watcher.object_place(now) - middle(watcher.box)
        x1, y1, x2, y2 = (watcher.box + np.tile(shift, 2)).astype(int)
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 3)
        write(view, watcher.name + (" - HELD" if watcher.held else ""),
              max(x1, 8), max(y1 - 10, 130), 0.7, colour)
    if hand_ok:
        dots = watcher.hand.dots.astype(int)
        for a, b in BONES:
            cv2.line(view, tuple(map(int, dots[a])), tuple(map(int, dots[b])),
                     colour, 2, cv2.LINE_AA)
    write(view, robot.message, 14, 38, 0.9)
    write(view, f"Object: {watcher.name if box_ok else 'NOT SEEN'}    "
                f"Hand: {'seen' if hand_ok else 'NOT SEEN'}    "
                f"Robot: {STAGES[robot.stage] if robot.active else 'waiting'}",
          14, 80, 0.7)
    write(view, "SPACE start/stop   H home   Q quit   click = choose object",
          14, view.shape[0] - 18, 0.7)


def open_camera(number):
    camera = cv2.VideoCapture(number)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    for _ in range(20):
        if camera.read()[0]:
            return camera
        time.sleep(0.1)
    raise base.Failed(f"Camera {number} did not open. Close other camera programs "
                      "(also the AVAYO dashboard), or try  --camera 2")


def share(watcher, robot, area, now):
    """Give the robot thread the newest positions, in robot metres."""
    table = watcher.table if watcher.held else \
        watcher.rest[1] if watcher.rest is not None else None
    place = watcher.object_place(now)
    if place is not None and table is not None:
        robot.thing = (area.y(place[0]), area.z(place[1], table))
    if now - watcher.hand_time < 0.3:
        level = table if table is not None else watcher.hand.palm[1]
        robot.hand = (area.y(watcher.hand.palm[0]),
                      area.z(watcher.hand.palm[1], level))
    else:
        robot.hand = None
    robot.held = watcher.held
    robot.alive = time.monotonic()


def main():
    parser = argparse.ArgumentParser(description="Copy a person's pick and place")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = ObjectFinder()
        hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=model_file(*HAND_MODEL)),
                running_mode=vision.RunningMode.VIDEO, num_hands=2,
                min_hand_detection_confidence=0.5, min_tracking_confidence=0.5))
        camera = open_camera(options.camera)
        arm = MimicArm()
        arm.connect()
        arm.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    watcher, robot = Watcher(), Robot(arm)
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    shrink = 1.0

    def on_mouse(event, u, v, *_):
        if event == cv2.EVENT_LBUTTONDOWN and not watcher.held:
            watcher.choose((u / shrink, v / shrink))

    cv2.setMouseCallback(WINDOW, on_mouse)
    begin, last, missed, counted = time.monotonic(), -1, 0, 0
    try:
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                frame = cv2.flip(frame, 1)             # like a mirror
                height, width = frame.shape[:2]
                shrink = min(1.0, WINDOW_WIDTH / width)
                picture = mp.Image(image_format=mp.ImageFormat.SRGB,
                                   data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                now = time.monotonic()
                finder.picture = (frame.copy(), now)
                stamp = max(last + 1, int((now - begin) * 1000))
                last = stamp
                seen = hands.detect_for_video(picture, stamp)
                if finder.count != counted:
                    counted = finder.count
                    watcher.see_objects(finder.results, finder.taken, now)
                watcher.see_hands([Hand(a, b, width, height) for a, b in zip(
                    seen.hand_landmarks, seen.hand_world_landmarks)], now)
                watcher.think(now)
                share(watcher, robot, PictureMap(width), now)
                draw(frame, watcher, robot, now)
                cv2.imshow(WINDOW, cv2.resize(frame, None, fx=shrink, fy=shrink,
                                              interpolation=cv2.INTER_AREA))
            key = cv2.waitKey(1) & 0xFF
            key = ord(chr(key).lower())
            if key == ord(" "):
                robot.wish = "stop" if robot.active else "start"
            elif key == ord("h"):
                robot.wish = "home"
            elif key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    robot.quit = finder.quit = True
    robot.join(timeout=5.0)
    finder.join(timeout=2.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
```

### avayo_multi_pick.py

Program 5, 876 lines. [Go to the commands](#5-multi-pick-up-to-4-objects)

```python
#!/usr/bin/env python3
"""AVAYO multi pick: several objects on the table, and the simulated arm copies you.

Bottle, cup/glass, phone and bag can lie on your desk at the same time. Pick up
any one of them: the right arm of the simulated OpenArm 2.0 picks the same one.

Keep this file in the same folder as avayo_pick_loop.py and avayo_mimic_pick.py.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_multi_pick.py               (add  --camera 2  for another camera)

In the camera window:
    SPACE = start/stop copying    H = home    Q = quit
    drag the mouse around your bag  = teach the program how your bag looks
    click on an object              = ignore it, click again = use it

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import math
import os
import sys
import time

try:
    import avayo_mimic_pick as mimic      # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_mimic_pick.py in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from geometry_msgs.msg import Pose
from mediapipe.tasks.python import BaseOptions, vision
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, ObjectColor, PlanningScene)
from rclpy.signals import SignalHandlerOptions
from shape_msgs.msg import SolidPrimitive

base = mimic.base
BOX, CYLINDER = SolidPrimitive.BOX, SolidPrimitive.CYLINDER


# ---------------- The objects. You can change these ----------------
class Kind:
    def __init__(self, numbers, colour, parts, height, half, grasp, hold):
        self.numbers = numbers  # what YOLOX may call it (COCO object numbers)
        self.colour = colour    # red, green, blue: same in RViz and the window
        self.parts = parts      # shapes: (type, sizes, height of its middle)
        self.height = height    # metres
        self.half = half        # half of its width
        self.grasp = grasp      # the fingers hold it this high above the table
        self.hold = hold        # finger angle when it is held (measured)


KINDS = {
    "bottle": Kind((39,), (0.10, 0.75, 0.15),
                   [(CYLINDER, (0.12, 0.025), 0.06)], 0.12, 0.025, 0.060, -0.14),
    "cup": Kind((40, 41), (1.00, 0.60, 0.05),
                [(CYLINDER, (0.10, 0.030), 0.05)], 0.10, 0.030, 0.060, -0.23),
    "phone": Kind((67,), (0.15, 0.45, 1.00),
                  [(BOX, (0.012, 0.036, 0.12), 0.06)], 0.12, 0.018, 0.060, -0.05),
    "bag": Kind((24, 26, 28), (0.90, 0.15, 0.35),
                [(BOX, (0.05, 0.08, 0.065), 0.0325),       # the body
                 (BOX, (0.012, 0.016, 0.055), 0.0925)],    # the handle
                0.12, 0.040, 0.100, -0.02),
}
MIN_SCORE = {"bag": 0.25}       # detector confidence; all others use 0.30
FORGET = 6.0                    # seconds unseen until it leaves RViz
# --------------------------------------------------------------------
mimic.Y_LEFT, mimic.Y_RIGHT = 0.00, -0.36
base.GRIPPER_OPEN = -0.35       # a smaller opening, to fit between objects
HAND_HALF = 0.053               # half width of the open hand (measured)
FLOOR = base.TABLE_TOP + base.AIR
CLEAR = 0.018                   # pass this high above other objects
WINDOW = "AVAYO multi pick"


def bgr(kind):
    r, g, b = KINDS[kind].colour
    return int(b * 255), int(g * 255), int(r * 255)


# ======================= 1. Eyes: many objects, one hand =======================
class Finder(mimic.ObjectFinder):
    """YOLOX, plus the bag that the person has shown to the program."""

    def __init__(self):
        mimic.OBJECTS.clear()
        for kind, info in KINDS.items():
            for number in info.numbers:
                mimic.OBJECTS[number] = kind
        mimic.MIN_SCORE = min(MIN_SCORE.values())
        super().__init__()
        self.lesson = None

    SMALL = 0.375                # look for the bag in a smaller picture: faster

    def teach(self, frame, box):
        """Remember how the thing in this box looks."""
        x1, y1, x2, y2 = [int(v) for v in box]
        part = cv2.resize(frame[y1:y2, x1:x2], None, fx=self.SMALL, fy=self.SMALL,
                          interpolation=cv2.INTER_AREA)
        self.lesson = [cv2.resize(part, None, fx=s, fy=s) for s in (0.85, 1.0, 1.18)]

    def find_lesson(self, frame):
        """Template matching: slide the remembered picture over the new one and
        take the place where they agree best (1.0 = exactly the same)."""
        small = cv2.resize(frame, None, fx=self.SMALL, fy=self.SMALL,
                           interpolation=cv2.INTER_AREA)
        best = (0.0, None)
        for part in self.lesson or []:
            h, w = part.shape[:2]
            if h >= small.shape[0] or w >= small.shape[1]:
                continue
            _, score, _, (x, y) = cv2.minMaxLoc(
                cv2.matchTemplate(small, part, cv2.TM_CCOEFF_NORMED))
            if score > best[0]:
                best = (score, np.array([x, y, x + w, y + h]) / self.SMALL)
        return best

    def find(self, frame):
        found = [r for r in super().find(frame) if r[1] >= MIN_SCORE.get(r[0], 0.30)]
        if self.lesson is None:
            return found
        score, box = self.find_lesson(frame)
        found = [r for r in found if r[0] != "bag"]
        if score > 0.55:
            # Whatever YOLOX calls the thing in this place, it is the bag.
            found = [r for r in found if overlap(r[2], box) < 0.5]
            found.append(("bag", float(score), box))
        return found


def overlap(a, b):
    """Shared area divided by the area of both together (1.0 = same box).
    A small bottle in front of a big bag gives a low value, so both stay."""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    both = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h
    return w * h / both


class Thing:
    """One object in the camera picture."""

    period = 0.15                  # seconds between two results of the detector.
    #                                Measured, so a slow computer also works.

    def __init__(self):
        self.box = None
        self.time = -99.0          # when it was last seen
        self.rest = None           # its box when it last lay still
        self.path = []             # (time, middle), last 0.8 seconds
        self.hits = 0
        self.gap = None            # distance to the hand at the same moment
        self.palm = None           # the hand at that moment
        self.far_count = 0
        self.ignored = False
        self.missed = 0            # pictures in a row without it
        self.elsewhere = 0         # pictures in a row with it at a new place
        self.twins = []            # places of other things of the same kind
        self.cover = None          # (distance, hand place) nearest to it then
        self.visit = (0.0, 0.0)    # from when until when the hand was at it

    def seen(self, now):
        return self.box is not None and self.hits >= 2 and \
            now - self.time < max(0.6, 2.5 * Thing.period)

    def middle(self):
        return mimic.middle(self.box)

    def shift(self):
        """How far it really moved from its rest place. A hand in front of it
        hides one side, so only one edge jumps. When the object moves, both
        opposite edges move the same way."""
        if self.rest is None:
            return 0.0
        d = self.box - self.rest
        sideways = min(abs(d[0]), abs(d[2])) if d[0] * d[2] > 0 else 0.0
        up = min(abs(d[1]), abs(d[3])) if d[1] * d[3] > 0 else 0.0
        return math.hypot(sideways, up)

    def lies_still(self, now, size):
        if len(self.path) < 3 or self.path[-1][0] - self.path[0][0] < 0.5:
            return False
        return np.ptp(np.array([p[1] for p in self.path]), axis=0).max() < 0.25 * size


class Eyes:
    """Decides which object the person is holding."""

    def __init__(self):
        self.things = {kind: Thing() for kind in KINDS}
        self.hand = None
        self.hand_time = -99.0
        self.palms = []            # (time, place) of the hand, last second
        self.size = 60.0           # hand size in pixels
        self.held = None           # name of the held object
        self.sure = False          # True when the held object really moved
        self.grip = None           # from the palm to the middle of the object
        self.table = None          # height of the held object when it lay still
        self.maybe = None          # (object, since when)
        self.since_away = None
        self.last_result = time.monotonic()

    def guided(self, now):
        return self.grip is not None and now - self.hand_time < 0.25

    # ---------- new measurements ----------
    def see_objects(self, results, taken, now):
        step = min(now - self.last_result, 1.5)
        Thing.period, self.last_result = 0.8 * Thing.period + 0.2 * step, now
        for kind, thing in self.things.items():
            mine = [r for r in results if r[0] == kind]
            aim, width = None, 1.0
            if kind == self.held and self.guided(now):
                aim = self.hand.palm + self.grip
            elif thing.box is not None and now - thing.time < 3.0:
                aim = thing.middle()
            if aim is not None and mine:
                width = 2.5 * max(thing.box[2] - thing.box[0], thing.box[3] - thing.box[1])
                close = [r for r in mine
                         if np.linalg.norm(mimic.middle(r[2]) - aim) < width]
                # A second bottle in the room must not be mistaken for this one.
                new = [r for r in mine if not any(
                    np.linalg.norm(mimic.middle(r[2]) - t) < 0.3 * width
                    for t in thing.twins)]
                thing.elsewhere = thing.elsewhere + 1 if new and not close else 0
                # Seen several times at a new place: it really is there now.
                mine = new if thing.elsewhere >= 3 else close
            if not mine:
                thing.missed += 1
                if now - thing.time > max(1.0, 4 * Thing.period):
                    thing.hits = 0
                continue
            box = max(mine, key=lambda r: r[1] - (0 if aim is None else
                      np.linalg.norm(mimic.middle(r[2]) - aim) / width))[2]
            thing.elsewhere = 0
            if kind != self.held:
                thing.twins = [mimic.middle(r[2]) for r in results
                               if r[0] == kind and r[2] is not box]
            if thing.box is not None and now - thing.time < 1.0 and \
                    np.linalg.norm(mimic.middle(box) - thing.middle()) < 0.15 * self.size:
                box = 0.5 * thing.box + 0.5 * box           # less shaking
            thing.box, thing.time, thing.hits = box, now, thing.hits + 1
            thing.missed, thing.cover = 0, None
            thing.path = [p for p in thing.path if now - p[0] < max(0.8, 3.5 * Thing.period)] + \
                [(now, mimic.middle(box))]
            # Compare hand and object at the moment the picture was taken.
            thing.palm = thing.gap = None
            if self.palms:
                when, palm = min(self.palms, key=lambda p: abs(p[0] - taken))
                if abs(when - taken) < 0.12:
                    thing.palm, thing.gap = palm, mimic.outside(palm, box)
            away = thing.gap is not None and thing.gap > self.size
            thing.far_count = thing.far_count + 1 if away else 0

    def see_hands(self, hands, now):
        if not hands:
            return
        if self.held and self.hand is not None:
            def cost(h):
                return np.linalg.norm(h.palm - self.hand.palm)
        else:
            boxes = [t.box for t in self.things.values()
                     if t.seen(now) and not t.ignored]

            def cost(h):
                return min([mimic.outside(h.palm, b) for b in boxes], default=0.0)
        hand = min(hands, key=cost)
        if self.hand is not None and now - self.hand_time < 0.3 and \
                np.linalg.norm(hand.palm - self.hand.palm) < 2 * self.size:
            hand.palm = 0.4 * self.hand.palm + 0.6 * hand.palm
        self.size = 0.8 * self.size + 0.2 * hand.size
        self.hand, self.hand_time = hand, now
        self.palms = [p for p in self.palms if now - p[0] < 1.0] + [(now, hand.palm)]
        for thing in self.things.values():
            if thing.box is not None and now - thing.time < 5.0:
                distance = np.linalg.norm(hand.palm - thing.middle())
                if mimic.outside(hand.palm, thing.box) < 0.7 * self.size:
                    start = thing.visit[0] if now - thing.visit[1] < 0.5 else now
                    thing.visit = (start, now)
                if thing.cover is None or distance < thing.cover[0]:
                    thing.cover = (distance, hand.palm)

    def vanished(self, thing, now, hand):
        """A hand can hide a small object completely. If the hand stopped at
        the object, moved away, and the object is gone: the person took it."""
        if thing.rest is None or thing.missed < 3 or hand is None or \
                not 0.6 < now - thing.time < 5.0 or thing.cover is None:
            return False
        if thing.visit[1] - thing.visit[0] < 0.4 or now - thing.visit[1] > 3.5:
            return False                     # the hand only passed by
        return mimic.outside(thing.cover[1], thing.box) < 0.7 * self.size and \
            mimic.outside(hand.palm, thing.box) > 1.0 * self.size

    def hand_is_slow(self, now):
        recent = [p[1] for p in self.palms if now - p[0] < 0.3]
        return len(recent) >= 3 and \
            np.ptp(np.array(recent), axis=0).max() < 0.35 * self.size

    # ---------- what is the person doing? ----------
    def candidate(self, now, hand):
        """The object that is probably being picked up, or None."""
        moving, gripped = [], []
        for kind, thing in self.things.items():
            if thing.ignored or kind == self.held:
                continue
            if self.held is None and self.vanished(thing, now, hand):
                gripped.append((9.0, kind))
            if not thing.seen(now):
                continue
            far = hand is not None and thing.far_count >= 2
            near = hand is not None and thing.gap is not None and \
                thing.gap < 0.7 * self.size
            if thing.shift() > 0.4 * self.size and not far:
                moving.append((-thing.shift(), kind))
            elif near and hand.bend > 45 and self.hand_is_slow(now):
                size = np.linalg.norm(thing.box[2:] - thing.box[:2])
                gripped.append((np.linalg.norm(thing.palm - thing.middle())
                                / max(size, 1.0), kind))
            elif thing.lies_still(now, self.size) or far:
                thing.rest = thing.box.copy()
            if thing.rest is None:
                thing.rest = thing.box.copy()
        if moving:                 # a moving object is the best proof
            return min(moving)[1], True
        return (min(gripped)[1], False) if gripped else (None, False)

    def take(self, kind, sure):
        thing = self.things[kind]
        self.held, self.sure, self.since_away, self.maybe = kind, sure, None, None
        self.table = mimic.middle(thing.rest)[1]
        near = thing.palm is not None and thing.gap < 0.7 * self.size
        if thing.missed >= 3 and thing.cover is not None:
            self.grip = thing.middle() - thing.cover[1]
        else:
            self.grip = thing.middle() - thing.palm if near else None

    def drop(self):
        thing = self.things[self.held]
        thing.rest = None if thing.box is None else thing.box.copy()
        thing.visit, thing.cover = (0.0, 0.0), None
        self.held = self.grip = self.maybe = None

    def think(self, now):
        """Returns "grip <name>", "let go <name>" or None."""
        hand = self.hand if now - self.hand_time < 0.25 else None
        kind, moving = self.candidate(now, hand)
        if self.held is None:
            if kind is None:
                self.maybe = None
                return None
            if self.maybe is None or self.maybe[0] != kind:
                self.maybe = (kind, now)
            if now - self.maybe[1] < (0.15 if moving else 0.30):
                return None
            self.take(kind, moving)
            return f"grip {kind}"

        thing, name = self.things[self.held], self.held
        seen = thing.seen(now)
        if seen and thing.shift() > 0.4 * self.size:
            self.sure = True
        if not self.sure and moving:         # wrong guess: another one is moving
            self.drop()
            self.take(kind, True)
            return f"grip {kind}"
        near = seen and thing.gap is not None and thing.gap < 0.7 * self.size
        if hand is None:
            self.grip = None                 # measure it again when it is back
        elif self.grip is None and near:
            self.grip = thing.middle() - thing.palm
        on_table = seen and self.table - thing.middle()[1] < 0.6 * self.size
        if hand is not None and seen:
            leaving, patience = thing.far_count >= 2, 0.1
        elif hand is not None:               # only an open hand is visible
            leaving, patience = now - thing.time > 3.0 and hand.bend < 25, 0.7
        elif seen:
            leaving, patience = on_table and thing.lies_still(now, self.size), 0.3
        else:
            leaving, patience = True, 2.0
        if not leaving:
            self.since_away = None
            return None
        self.since_away = self.since_away or now
        if now - self.since_away < patience:
            return None
        self.drop()
        return f"let go {name}"

    def place(self, kind, now):
        """Middle of an object in the picture. A visible hand is the better
        measurement for the held object, because it covers part of it."""
        if kind == self.held and self.guided(now):
            return self.hand.palm + self.grip
        return self.things[kind].middle()


# =================== 2. Robot: choose, carry over, put down ===================
def inverse(goal, start, rest):
    """Inverse kinematics like in avayo_mimic_pick.py, but better at the edges:
    a joint that has reached its limit is taken out, and the others do the work."""
    q = np.array(start, float)
    for _ in range(12):
        place, rotation, jac = mimic.forward(q)
        twist = 0.5 * sum(np.cross(rotation[:, i], mimic.FORWARD[:, i])
                          for i in range(3))
        error = np.concatenate([goal - place, twist])
        if np.linalg.norm(error[:3]) < 5e-4 and np.linalg.norm(twist) < 2e-3:
            break
        free = np.ones(7, bool)
        for _ in range(4):
            part = jac * free
            pseudo = part.T @ np.linalg.inv(part @ part.T + 1e-4 * np.eye(6))
            step = pseudo @ error + \
                (np.diag(free.astype(float)) - pseudo @ part) @ (0.05 * (rest - q))
            stuck = free & (((q > mimic.HIGH - 0.01) & (step > 0))
                            | ((q < mimic.LOW + 0.01) & (step < 0)))
            if not stuck.any():
                break
            free &= ~stuck
        q = np.clip(q + np.clip(step * free, -0.2, 0.2), mimic.LOW, mimic.HIGH)
    return q


mimic.inverse = inverse          # the arm class uses this one from now on


class MultiArm(mimic.MimicArm):
    def show(self, kind, y):
        """Put an object on the simulated table."""
        info = KINDS[kind]
        obj = CollisionObject(id=kind, operation=CollisionObject.ADD)
        obj.header.frame_id = "world"
        obj.pose.position.x, obj.pose.position.y = mimic.DEPTH, y
        obj.pose.position.z = FLOOR
        obj.pose.orientation.w = 1.0
        for shape, sizes, height in info.parts:
            part = Pose()
            part.position.z = height
            part.orientation.w = 1.0
            obj.primitives.append(SolidPrimitive(type=shape, dimensions=list(sizes)))
            obj.primitive_poses.append(part)
        scene = PlanningScene()
        scene.world.collision_objects.append(obj)
        self.paint(scene, kind)
        self.apply(scene)

    @staticmethod
    def paint(scene, kind):
        paint = ObjectColor(id=kind)
        paint.color.r, paint.color.g, paint.color.b = KINDS[kind].colour
        paint.color.a = 1.0
        scene.object_colors.append(paint)

    def hide(self, name):
        scene = PlanningScene()
        scene.world.collision_objects.append(
            CollisionObject(id=name, operation=CollisionObject.REMOVE))
        self.apply(scene)

    def build(self):
        super().build()
        self.hide(base.GLASS)

    def hold(self, kind, on):
        """Attach the object to the hand, or put it back into the world."""
        item = AttachedCollisionObject(link_name=base.HAND)
        item.object.id = kind
        if on:
            item.touch_links = base.FINGERS
            item.object.operation = CollisionObject.ADD
        else:
            item.object.operation = CollisionObject.REMOVE
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


def room(a, b):
    """Smallest distance between two objects, so the open hand fits between."""
    return HAND_HALF + max(KINDS[a].half, KINDS[b].half) + 0.012


class MultiRobot(mimic.Robot):
    """Stages: FOLLOW -> REACH -> CARRY -> LOWER -> BACK -> FOLLOW ..."""

    def __init__(self, arm):
        super().__init__(arm)
        self.spots = {}            # object -> y on the simulated table
        self.pictured = {}         # object -> y in the picture at that time
        self.kind = None           # the object the arm works with
        self.in_hand = False
        # Written by the camera thread. held = name of the held object.
        self.held = None
        self.things = {}           # object -> (y, lift above the table)

    # ---------- where the objects stand in RViz ----------
    def layout(self, wishes):
        """Places for all objects: in the same order as in the picture, as near
        as possible to the wished places, and with room for the hand between."""
        order = sorted(wishes, key=wishes.get)
        if not order:
            return {}
        # Subtract the needed distances. Then "far enough apart" simply means
        # "not smaller than the one before", and groups can share an average.
        offset = np.cumsum([0.0] + [room(a, b) for a, b in zip(order, order[1:])])
        if offset[-1] > mimic.Y_LEFT - mimic.Y_RIGHT:
            raise base.Failed("Too many objects for the table.")
        groups = []
        for kind, off in zip(order, offset):
            groups.append([wishes[kind] - off, 1])
            while len(groups) > 1 and groups[-2][0] > groups[-1][0]:
                (v2, n2), (v1, n1) = groups.pop(), groups.pop()
                groups.append([(v1 * n1 + v2 * n2) / (n1 + n2), n1 + n2])
        values = np.concatenate([[v] * n for v, n in groups])
        values = np.clip(values, mimic.Y_RIGHT, mimic.Y_LEFT - offset[-1])
        return {k: float(v + off) for k, v, off in zip(order, values, offset)}

    def show_layout(self, places, but=None):
        for kind, y in places.items():
            if kind != but and abs(self.spots.get(kind, 9.0) - y) > 0.002:
                self.arm.show(kind, y)
                self.spots[kind] = y

    def update_table(self):
        """While the arm is free, the simulated objects follow the real ones."""
        things = dict(self.things)
        changed = False
        for kind in [k for k in self.spots if k not in things]:
            self.arm.hide(kind)
            del self.spots[kind], self.pictured[kind]
        for kind, (y, _) in things.items():
            if kind == self.held and kind in self.spots:
                continue
            if kind not in self.spots or abs(y - self.pictured[kind]) > 0.012:
                self.pictured[kind] = y
                changed = True
        if changed:
            self.show_layout(self.layout(self.pictured))

    follow_glass = update_table              # used while copying is stopped

    # ---------- the way over other objects ----------
    def route(self, y, z):
        """Next goal on the way to (y, z). If other objects stand in between,
        go up first, then across, and come down only behind them."""
        _, y_now, z_now = self.arm.tip()
        low, high = min(y, y_now), max(y, y_now)
        need, stop = 0.0, None
        for kind, spot in self.spots.items():
            if kind == self.kind:
                continue
            gap = HAND_HALF + KINDS[kind].half + 0.006
            if low < spot + gap and high > spot - gap:
                need = max(need, FLOOR + KINDS[kind].height + CLEAR
                           + KINDS[self.kind].grasp)
                edge = spot - gap if y > y_now else spot + gap
                before = (edge - y_now) * (1 if y > y_now else -1)
                if before >= 0 and (stop is None or before < abs(stop - y_now)):
                    stop = edge
                elif before < 0:
                    stop = y_now             # already above it
        if need == 0.0:
            return y, z
        if z_now < need - 0.004:
            return (stop if stop is not None else y_now), max(z, need)
        return y, max(z, need)

    def grasp_z(self):
        return FLOOR + KINDS[self.kind].grasp

    # ---------- keys ----------
    def begin(self):
        self.message = "Getting ready ..."
        if not self.in_hand:
            self.arm.get_ready()
            self.go("BACK")
        self.goal = self.arm.tip()
        self.active = True
        self.message = "Copying you"

    def let_go(self):
        self.arm.fingers(base.GRIPPER_OPEN)
        self.arm.hold(self.kind, False)
        self.in_hand = False
        self.spots[self.kind] = float(self.arm.tip()[1])
        self.go("BACK")

    def put_down_step(self):
        """One step towards the new place. True when the object stands there."""
        _, y, z = self.arm.tip()
        clear = FLOOR + max([KINDS[k].height for k in self.spots]) + CLEAR \
            + KINDS[self.kind].grasp
        if self.must_move and z < clear - 0.004:
            goal = (y, clear)                # go up, so the others can make room
        elif self.must_move:
            self.show_layout(self.plan, but=self.kind)
            self.must_move = False
            return False
        elif abs(y - self.target) > 0.006:
            goal = self.route(self.target, z)
        else:
            goal = (self.target, self.grasp_z())
        left = self.arm.step_to((mimic.DEPTH, *goal))
        self.blocked = self.blocked + 1 if left is None else 0
        if self.blocked > 60:
            raise base.Failed("Something is in the way of the arm.")
        return left is not None and left < 0.004 and goal[1] == self.grasp_z() \
            and abs(y - self.target) <= 0.006

    def choose_target(self):
        """Plan the new places of all objects, with this one at its new place."""
        if self.kind in self.things:
            self.pictured[self.kind] = self.things[self.kind][0]
        self.plan = self.layout(self.pictured)
        self.target = self.plan[self.kind]
        self.must_move = any(abs(self.spots[k] - y) > 0.002
                             for k, y in self.plan.items() if k != self.kind)

    def home(self):
        self.active = False
        self.message = "Going home ..."
        if self.in_hand:
            self.choose_target()
            self.go("LOWER")
            for _ in range(400):
                if self.put_down_step():
                    break
                time.sleep(self.arm.STEP)
            self.let_go()
            y, z = self.arm.tip()[1:]
            for _ in range(40):
                self.arm.step_to((mimic.DEPTH - base.GAP, y, z))
                time.sleep(self.arm.STEP)
        self.arm.go_home()
        self.go("FOLLOW")
        self.message = "Press SPACE to start copying"

    # ---------- one step, 20 times per second ----------
    def tick(self):
        arm, front = self.arm, mimic.DEPTH - base.GAP
        if self.stage == "FOLLOW":
            self.update_table()
            if self.held in self.spots:
                self.kind = self.held
                self.go("REACH")
            elif self.hand:
                self.goal = (front, *self.hand)
        if self.stage == "REACH":
            if self.held != self.kind and arm.tip()[0] < front + 0.02:
                self.go("FOLLOW")            # changed your mind: nothing taken
                return
            if time.monotonic() - self.since > 6.0:
                self.go("BACK")              # took too long: try again
                return
            spot, z = self.spots[self.kind], self.grasp_z()
            tip = arm.tip()
            lined_up = abs(tip[1] - spot) < 0.006 and abs(tip[2] - z) < 0.006
            self.goal = (mimic.DEPTH if lined_up or tip[0] > front + 0.01 else front,
                         spot, z)
        elif self.stage == "CARRY":
            if self.held == self.kind and self.kind in self.things:
                y, lift = self.things[self.kind]
                self.goal = (mimic.DEPTH, *self.route(
                    y, min(self.grasp_z() + lift, mimic.Z_TOP)))
            elif self.held != self.kind:
                self.choose_target()
                self.go("LOWER")
        elif self.stage == "BACK":
            self.goal = (front, *arm.tip()[1:])
        if self.stage == "LOWER":
            if self.put_down_step():
                self.let_go()
            return

        left = arm.step_to(self.goal)
        self.blocked = self.blocked + 1 if left is None else 0
        if self.blocked > 60 and self.stage in ("REACH", "BACK"):
            raise base.Failed("Something is in the way of the arm.")
        if left is None:
            return
        if self.stage == "REACH" and left < 0.006 and self.goal[0] == mimic.DEPTH:
            arm.hold(self.kind, True)
            arm.fingers(KINDS[self.kind].hold)
            self.in_hand = True
            self.go("CARRY")
        elif self.stage == "BACK" and (left < 0.01 or time.monotonic() - self.since > 2.0):
            self.go("FOLLOW")


# ========================= 3. Window and main loop =========================
def draw(view, eyes, robot, drag, taught, now):
    for kind, thing in eyes.things.items():
        if thing.box is None or not thing.seen(now):
            continue
        colour = (130, 130, 130) if thing.ignored else bgr(kind)
        shift = eyes.place(kind, now) - thing.middle()
        x1, y1, x2, y2 = (thing.box + np.tile(shift, 2)).astype(int)
        held = kind == eyes.held
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 6 if held else 2)
        label = kind + (" - HELD" if held else " (ignored)" if thing.ignored else "")
        mimic.write(view, label, max(x1, 8), max(y1 - 10, 130), 0.7,
                    (255, 255, 255) if held else colour)
    if now - eyes.hand_time < 0.3:
        dots = eyes.hand.dots.astype(int)
        for a, b in mimic.BONES:
            cv2.line(view, tuple(map(int, dots[a])), tuple(map(int, dots[b])),
                     (255, 255, 255), 2, cv2.LINE_AA)
    if drag:
        cv2.rectangle(view, drag[0], drag[1], (255, 255, 255), 2)
    mimic.write(view, robot.message if robot.active or "SPACE" not in robot.message
                else "ARM IS NOT COPYING.  " + robot.message, 14, 38, 0.9)
    there = [k for k, t in eyes.things.items() if t.seen(now) and not t.ignored]
    hand_ok = now - eyes.hand_time < 0.3
    working = mimic.STAGES[robot.stage].replace("the glass", str(robot.kind))
    mimic.write(view, f"I see: {', '.join(there) or 'nothing'}    "
                      f"Hand: {'seen' if hand_ok else 'NOT SEEN'}    "
                      f"Robot: {working if robot.active else 'waiting'}", 14, 80, 0.7)
    if not taught and not eyes.things["bag"].seen(now):
        mimic.write(view, "Bag not found? Drag the mouse around it", 14, 118, 0.7)
    mimic.write(view, "SPACE start/stop   H home   Q quit   click = ignore/use object",
                14, view.shape[0] - 18, 0.7)


def share(eyes, robot, area, now):
    """Give the robot thread the newest positions, in robot metres."""
    things, levels = {}, []
    for kind, thing in eyes.things.items():
        # Keep a hidden object for some seconds: a hand may be in front of it.
        if thing.ignored or thing.box is None or thing.rest is None or \
                (now - thing.time > FORGET and kind != eyes.held):
            continue
        place = eyes.place(kind, now)
        table = eyes.table if kind == eyes.held else mimic.middle(thing.rest)[1]
        levels.append(table)
        things[kind] = (area.y(place[0]),
                        max(0.0, float((table - place[1]) * area.metres)))
    robot.things = things
    if now - eyes.hand_time < 0.3:
        palm = eyes.hand.palm
        robot.hand = (area.y(palm[0]),
                      area.z(palm[1], np.mean(levels) if levels else palm[1]))
    else:
        robot.hand = None
    robot.held = eyes.held
    robot.alive = time.monotonic()


class Mouse:
    """Click = ignore or use an object. Drag = teach the bag."""

    def __init__(self, eyes, finder):
        self.eyes, self.finder = eyes, finder
        self.shrink, self.frame, self.start, self.drag = 1.0, None, None, None

    def __call__(self, event, u, v, *_):
        if self.frame is None or self.eyes.held:
            return
        height, width = self.frame.shape[:2]
        point = (int(np.clip(u / self.shrink, 0, width - 1)),
                 int(np.clip(v / self.shrink, 0, height - 1)))
        if event == cv2.EVENT_LBUTTONDOWN:
            self.start = point
        elif event == cv2.EVENT_MOUSEMOVE and self.start:
            self.drag = (self.start, point)
        elif event == cv2.EVENT_LBUTTONUP and self.start:
            (x1, y1), (x2, y2) = self.start, point
            self.start = self.drag = None
            if abs(x2 - x1) > 30 and abs(y2 - y1) > 30:
                self.finder.teach(self.frame, (min(x1, x2), min(y1, y2),
                                               max(x1, x2), max(y1, y2)))
                self.eyes.things["bag"] = Thing()
                print("I will remember this as the bag.")
            else:
                self.click(np.array(point, float))

    def click(self, point):
        now = time.monotonic()
        hit = [(np.prod(t.box[2:] - t.box[:2]), k) for k, t in self.eyes.things.items()
               if t.seen(now) and mimic.outside(point, t.box) == 0]
        if hit:                              # the smallest box under the mouse
            thing = self.eyes.things[min(hit)[1]]
            thing.ignored = not thing.ignored


def main():
    parser = argparse.ArgumentParser(description="Copy a person with several objects")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = Finder()
        hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=mimic.model_file(*mimic.HAND_MODEL)),
                running_mode=vision.RunningMode.VIDEO, num_hands=2,
                min_hand_detection_confidence=0.5, min_tracking_confidence=0.5))
        camera = mimic.open_camera(options.camera)
        arm = MultiArm()
        arm.connect()
        arm.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    eyes, robot = Eyes(), MultiRobot(arm)
    mouse = Mouse(eyes, finder)
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    cv2.setMouseCallback(WINDOW, mouse)
    begin, last, missed, counted = time.monotonic(), -1, 0, 0
    try:
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                frame = cv2.flip(frame, 1)             # like a mirror
                height, width = frame.shape[:2]
                mouse.shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                mouse.frame = frame.copy()
                picture = mimic.mp.Image(
                    image_format=mimic.mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                now = time.monotonic()
                finder.picture = (mouse.frame, now)
                last = max(last + 1, int((now - begin) * 1000))
                seen = hands.detect_for_video(picture, last)
                if finder.count != counted:
                    counted = finder.count
                    eyes.see_objects(finder.results, finder.taken, now)
                eyes.see_hands([mimic.Hand(a, b, width, height) for a, b in zip(
                    seen.hand_landmarks, seen.hand_world_landmarks)], now)
                eyes.think(now)
                share(eyes, robot, mimic.PictureMap(width), now)
                draw(frame, eyes, robot, mouse.drag, finder.lesson is not None, now)
                cv2.imshow(WINDOW, cv2.resize(
                    frame, None, fx=mouse.shrink, fy=mouse.shrink,
                    interpolation=cv2.INTER_AREA))
            key = ord(chr(cv2.waitKey(1) & 0xFF).lower())
            if key == ord(" "):
                robot.wish = "stop" if robot.active else "start"
            elif key == ord("h"):
                robot.wish = "home"
            elif key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    robot.quit = finder.quit = True
    robot.join(timeout=5.0)
    finder.join(timeout=2.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
```

### avayo_dual_pick.py

Program 6, 585 lines. [Go to the commands](#6-dual-pick-both-arms)

```python
#!/usr/bin/env python3
"""AVAYO dual pick: both of your hands, both arms of the simulated OpenArm 2.0.

Your right hand moves the robot's right arm, your left hand its left arm, at
the same time. Example: phone in your right hand and bottle in your left hand:
the robot's right arm carries the phone and its left arm carries the bottle.

Keep this file in the same folder as avayo_pick_loop.py, avayo_mimic_pick.py
and avayo_multi_pick.py. Start the robot (RViz) in Terminal 1 first. Then:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_dual_pick.py                (add  --camera 2  for another camera)

The camera picture is NOT mirrored: your right hand is on the left side of the
picture, exactly where RViz shows the robot's right arm from the front.
Prefer a mirror?  Add  --mirror  (then your right hand moves the LEFT arm).

In the camera window:
    SPACE = start/stop copying    H = home    Q = quit
    drag the mouse around your bag  = teach the program how your bag looks
    click on an object              = ignore it, click again = use it

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import os
import sys
import threading
import time

try:
    import avayo_multi_pick as multi      # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_multi_pick.py in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from control_msgs.action import FollowJointTrajectory
from mediapipe.tasks.python import BaseOptions, vision
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, Constraints, JointConstraint,
    PlanningScene, RobotState)
from moveit_msgs.srv import GetPositionIK, GetStateValidity
from rclpy.action import ActionClient
from rclpy.signals import SignalHandlerOptions
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

mimic, base, KINDS = multi.mimic, multi.base, multi.KINDS

# ---------------- Settings (metres) ----------------
OUTER, INNER = 0.37, 0.07      # each arm works between these distances from the
#                                middle of the table, so the arms never meet
PICTURE_PART = 0.85            # this much of the picture width = the whole table
UP = 0.7                       # how much of your lifting the robot copies
# ---------------------------------------------------
mimic.Y_RIGHT, mimic.Y_LEFT = -OUTER, -INNER
base.TABLE_SIZE = (0.46, 1.00, 0.03)
base.TABLE_CENTRE = (0.43, 0.0)
base.SPOT_A = (mimic.DEPTH, -0.22)
WINDOW = "AVAYO dual pick"
NAMES = ("right", "left")      # side 0 and side 1 of the robot


# ==================== 1. Eyes: two hands, many objects ====================
class HandEyes(multi.Eyes):
    """Watches one hand. The rules for gripping and letting go are the same as
    in avayo_multi_pick.py. New: it leaves the objects of the other hand alone."""

    def __init__(self, side):
        super().__init__()
        self.side = side
        self.other = None
        self.quiet = {}            # object -> time until it may be taken again
        self.floor = None          # height of the hand when it took the object
        self.lifted = False        # the hand has been clearly higher since then
        self.landing = None        # where the hand came down again

    def visible(self, now):
        return now - self.hand_time < 0.25

    def not_mine(self, kind, thing, now, width):
        if kind == self.other.held:
            self.quiet[kind] = now + 1.5     # also a short time after letting go
            return True
        if now < self.quiet.get(kind, 0.0):
            return True
        if not self.visible(now) and thing.box is not None:
            # My hand is not visible. I may still notice that an object on my
            # side moves, but not if the other hand is the one moving it.
            u = thing.middle()[0]
            if (u < width / 2) != (self.side == 0):
                return True
            if self.other.visible(now) and self.other.held is None and \
                    mimic.outside(self.other.hand.palm, thing.box) < 1.2 * self.size:
                return True
        return False

    def candidate(self, now, hand):
        saved = {}
        for kind, thing in self.things.items():
            if kind != self.held and self.not_mine(kind, thing, now, self.width):
                saved[kind] = thing.ignored
                thing.ignored = True
                if thing.box is not None:
                    thing.rest = thing.box.copy()
        try:
            return super().candidate(now, hand)
        finally:
            for kind, value in saved.items():
                self.things[kind].ignored = value

    def take(self, kind, sure):
        super().take(kind, sure)
        self.floor = self.landing = None
        self.lifted = False

    def think(self, now):
        """While the hand hides the object, the object cannot tell us that it
        was put down. Then the way of the hand tells it: up, down, and away."""
        if self.held is None or not self.visible(now):
            return super().think(now)
        palm = self.hand.palm
        if self.floor is None:
            self.floor = palm[1]
        self.floor = max(self.floor, palm[1])
        height = self.floor - palm[1]
        if height > 1.0 * self.size:
            self.lifted = True
        elif self.lifted and height < 0.5 * self.size:
            self.landing = palm
        thing = self.things[self.held]
        if thing.seen(now):
            return super().think(now)
        gone = self.landing is not None and self.hand.bend < 40 and \
            np.linalg.norm(palm - self.landing) > 1.3 * self.size
        slid = now - thing.time > 8.0 and self.hand.bend < 20
        if not (gone or slid):
            self.since_away = None
            return None
        self.since_away = self.since_away or now
        if now - self.since_away < 0.4:
            return None
        name = self.held
        self.drop()
        return f"let go {name}"

    def cost(self, hand, now, width):
        """How badly this hand fits to me (small = it is probably my hand)."""
        size = max(self.size, 30.0)
        if now - self.hand_time < 1.0:
            distance = np.linalg.norm(hand.palm - self.hand.palm) / size
        elif self.held and self.things[self.held].box is not None:
            distance = 0.5 + np.linalg.norm(
                hand.palm - self.things[self.held].middle()) / size
        else:
            distance = 1.5
        if self.held:
            return distance if distance < 4.0 else 1000.0
        # An empty hand belongs to the side where it is.
        over = (hand.palm[0] / width - 0.5) * (1 if self.side == 0 else -1)
        return distance + (3.0 if over > 0.03 else 0.0)


class TwoHands:
    """Gives each visible hand to the right pair of eyes."""

    def __init__(self):
        self.eyes = [HandEyes(0), HandEyes(1)]
        self.eyes[0].other, self.eyes[1].other = self.eyes[1], self.eyes[0]

    @property
    def things(self):
        return self.eyes[0].things

    @property
    def held(self):
        return self.eyes[0].held or self.eyes[1].held

    def of(self, kind):
        """The eyes that know best where this object is."""
        return self.eyes[1] if self.eyes[1].held == kind else self.eyes[0]

    def see_objects(self, results, taken, now):
        for eyes in self.eyes:
            eyes.see_objects(results, taken, now)

    def see_hands(self, hands, now, width):
        a, b = self.eyes
        a.width = b.width = width
        given = [[], []]
        if len(hands) == 1:
            costs = [e.cost(hands[0], now, width) for e in self.eyes]
            if min(costs) < 1000.0:
                given[int(costs[1] < costs[0])] = hands
        elif len(hands) >= 2:
            h, k = hands[:2]
            straight = a.cost(h, now, width) + b.cost(k, now, width)
            crossed = a.cost(k, now, width) + b.cost(h, now, width)
            pair = (h, k) if straight <= crossed else (k, h)
            for side, hand in enumerate(pair):
                if self.eyes[side].cost(hand, now, width) < 1000.0:
                    given[side] = [hand]
        for eyes, mine in zip(self.eyes, given):
            eyes.see_hands(mine, now)

    def think(self, now):
        return [e.think(now) for e in self.eyes]


# ======================= 2. Robot: a right and a left arm =======================
class SideArm(multi.MultiArm):
    """One arm. The left arm is an exact mirror of the right one, so all the
    maths is done for a right arm (y < 0), and only here it is mirrored:
        y -> -y,  and the joints 1, 2, 3, 5, 6, 7 turn the other way."""

    def __init__(self, side, partner=None):
        if partner is None:
            super().__init__()
        else:                      # use the same ROS 2 node and services
            self.__dict__.update(partner.__dict__)
            self.q = self.rest_pose = None
        name = NAMES[side]
        self.flip = 1.0 if side == 0 else -1.0
        self.signs = np.ones(7) if side == 0 else np.array([-1, -1, -1, 1, -1, -1, -1.0])
        self.group = f"{name}_arm"
        self.link = f"openarm_{name}_ee_base_link"
        self.touch = [self.link, f"openarm_{name}_ee_link1", f"openarm_{name}_ee_link2"]
        self.names = [f"openarm_{name}_joint{i}" for i in range(1, 8)]
        self.finger = f"openarm_{name}_finger_joint1"
        self.sibling_spots = {}
        self.arm_topic = self.node.create_publisher(
            JointTrajectory, f"/{name}_joint_trajectory_controller/joint_trajectory", 1)
        self.finger_topic = self.node.create_publisher(
            JointTrajectory, f"/{name}_gripper_controller/joint_trajectory", 1)
        self.gripper_action = ActionClient(
            self.node, FollowJointTrajectory,
            f"/{name}_gripper_controller/follow_joint_trajectory")

    # ---------- joints ----------
    def positions(self):
        for _ in range(5):
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return [float(s * self.joints[j]) for s, j in zip(self.signs, self.names)]

    def state(self, joints):
        state = RobotState(is_diff=True)
        state.joint_state.name = list(self.names)
        state.joint_state.position = [float(v) for v in self.signs * np.array(joints)]
        return state

    def is_safe(self, q):
        request = GetStateValidity.Request(robot_state=self.state(q),
                                           group_name=self.group)
        return self.call(self.check, request).valid

    def solve_ik(self, pose, seed):
        request = GetPositionIK.Request()
        q = request.ik_request
        q.group_name, q.ik_link_name = self.group, self.link
        q.avoid_collisions = True
        q.timeout.nanosec = 200_000_000
        q.robot_state = self.state(seed)
        q.pose_stamped.header.frame_id = "world"
        q.pose_stamped.pose = multi.base.shifted(pose)
        q.pose_stamped.pose.position.y *= self.flip
        answer = self.call(self.ik, request)
        if answer.error_code.val != base.SUCCESS:
            return None
        found = dict(zip(answer.solution.joint_state.name,
                         answer.solution.joint_state.position))
        return [float(s * found[j]) for s, j in zip(self.signs, self.names)]

    def go_joints(self, joints, name):
        goal = MoveGroup.Goal()
        r = goal.request
        r.group_name = self.group
        r.num_planning_attempts = 5
        r.allowed_planning_time = 5.0
        r.max_velocity_scaling_factor = r.max_acceleration_scaling_factor = base.SPEED
        r.start_state.is_diff = True
        r.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=j, position=float(v), weight=1.0,
                            tolerance_above=0.001, tolerance_below=0.001)
            for j, v in zip(self.names, self.signs * np.array(joints))])]
        for _ in range(10):
            if self.run(self.move, goal).error_code.val == base.SUCCESS:
                return
        raise base.Failed(f"{name}: no safe path found.")

    def send(self, topic, names, values, seconds):
        if topic is self.finger_topic:
            names, values = [self.finger], [self.flip * values[0]]
        else:
            names, values = list(self.names), self.signs * np.array(values)
        super().send(topic, names, values, seconds)

    def gripper(self, value):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [self.finger]
        point = JointTrajectoryPoint(positions=[self.flip * value])
        point.time_from_start.sec = 1
        goal.trajectory.points = [point]
        if self.run(self.gripper_action, goal).error_code != 0:
            raise base.Failed("The gripper did not move.")

    # ---------- objects ----------
    def show(self, kind, y):
        super().show(kind, self.flip * y)

    def hide(self, name):
        if name not in self.sibling_spots:   # the other arm may have it now
            super().hide(name)

    def hold(self, kind, on):
        item = AttachedCollisionObject(link_name=self.link)
        item.object.id = kind
        item.object.operation = CollisionObject.ADD if on else CollisionObject.REMOVE
        if on:
            item.touch_links = self.touch
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


class TwoArms(threading.Thread):
    """Moves both arms, 20 times per second."""

    def __init__(self, arms):
        super().__init__(daemon=True)
        self.parts = [multi.MultiRobot(arm) for arm in arms]
        for part, twin in zip(self.parts, reversed(self.parts)):
            part.arm.sibling_spots = twin.spots
        self.quit = self.active = False
        self.wish = ""
        self.alive = 0.0
        self.message = "Press SPACE to start copying"
        self.period = 0.05         # measured time per round

    def command(self, wish):
        self.active = False
        if wish == "start":
            self.message = "Getting ready ..."
            for part in self.parts:
                part.begin()
            self.message, self.active = "Copying you", True
        elif wish == "stop":
            self.message = "STOPPED. SPACE = continue, H = home"
        elif wish == "home":
            self.message = "Going home ..."
            for part in self.parts:
                part.home()
            self.message = "Press SPACE to start copying"

    def run(self):
        for part in self.parts:
            part.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish:
                    self.command(wish)
                elif self.active and start - self.alive < 0.5:
                    for part in self.parts:
                        part.tick()
                elif not self.active:
                    for part in self.parts:
                        if part.stage == "FOLLOW":
                            part.update_table()
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            used = time.monotonic() - start
            self.period = 0.95 * self.period + 0.05 * max(used, mimic.MimicArm.STEP)
            time.sleep(max(0.0, mimic.MimicArm.STEP - used))


# ========================= 3. Window and main loop =========================
class Sharer:
    """Turns picture places into robot places and gives them to the arms."""

    def __init__(self, hands, robot):
        self.hands, self.robot = hands, robot
        self.side = {}             # object -> 0 (right arm) or 1 (left arm)

    def choose_side(self, kind, u, width):
        for eyes in self.hands.eyes:
            if eyes.held == kind:
                return eyes.side
        old = self.side.get(kind)
        if old is not None:
            part = self.robot.parts[old]
            if part.kind == kind and part.stage != "FOLLOW":
                return old         # the arm is still busy with it
            if abs(u / width - 0.5) < 0.02:
                return old         # exactly in the middle: do not jump around
        return 0 if u < width / 2 else 1

    def share(self, now, width):
        metres = 2 * OUTER / (PICTURE_PART * width)

        def across(u, side):       # always as if it were the right arm
            y = (u - width / 2) * metres * (1 if side == 0 else -1)
            return float(np.clip(y, -OUTER, -INNER))

        things, levels = [{}, {}], []
        for kind in KINDS:
            eyes = self.hands.of(kind)
            thing = eyes.things[kind]
            held = kind == eyes.held
            if thing.ignored or thing.box is None or thing.rest is None or \
                    (now - thing.time > multi.FORGET and not held):
                self.side.pop(kind, None)
                continue
            u, v = eyes.place(kind, now)
            side = self.side[kind] = self.choose_side(kind, u, width)
            table = eyes.table if held else mimic.middle(thing.rest)[1]
            levels.append(table)
            things[side][kind] = (across(u, side),
                                  max(0.0, float((table - v) * metres * UP)))
        for part, eyes in zip(self.robot.parts, self.hands.eyes):
            part.things = things[eyes.side]
            part.held = eyes.held
            part.hand = None
            if eyes.visible(now):
                u, v = eyes.hand.palm
                level = np.mean(levels) if levels else v
                z = base.GLASS_Z + (level - v) * metres * UP
                part.hand = (across(u, eyes.side),
                             float(np.clip(z, base.GLASS_Z, mimic.Z_TOP)))
        self.robot.alive = time.monotonic()


HAND_COLOURS = ((255, 255, 0), (255, 0, 255))      # right arm, left arm


def draw(view, hands, robot, drag, taught, now):
    height, width = view.shape[:2]
    cv2.line(view, (width // 2, 130), (width // 2, height - 60), (200, 200, 200), 1)
    for kind in KINDS:
        eyes = hands.of(kind)
        thing = eyes.things[kind]
        held = kind == eyes.held
        if thing.box is None or not (thing.seen(now) or held):
            continue
        colour = (130, 130, 130) if thing.ignored else multi.bgr(kind)
        shift = eyes.place(kind, now) - thing.middle()
        x1, y1, x2, y2 = (thing.box + np.tile(shift, 2)).astype(int)
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 6 if held else 2)
        label = kind + (" - HELD" if held else " (ignored)" if thing.ignored else "")
        mimic.write(view, label, max(x1, 8), max(y1 - 10, 150), 0.7,
                    (255, 255, 255) if held else colour)
    for eyes in hands.eyes:
        if eyes.visible(now):
            dots = eyes.hand.dots.astype(int)
            for a, b in mimic.BONES:
                cv2.line(view, tuple(map(int, dots[a])), tuple(map(int, dots[b])),
                         HAND_COLOURS[eyes.side], 2, cv2.LINE_AA)
    if drag:
        cv2.rectangle(view, drag[0], drag[1], (255, 255, 255), 2)
    waiting = not robot.active and "SPACE" in robot.message
    mimic.write(view, ("ARMS ARE NOT COPYING.  " if waiting else "") + robot.message,
                14, 38, 0.9)
    there = [k for k in KINDS if hands.things[k].seen(now)
             and not hands.things[k].ignored]
    mimic.write(view, f"I see: {', '.join(there) or 'nothing'}", 14, 80, 0.7)
    for part, eyes, x in zip(robot.parts, hands.eyes, (14, width // 2 + 14)):
        work = mimic.STAGES[part.stage].replace("the glass", str(part.kind)) \
            if robot.active else "waiting"
        if robot.active and part.stage == "FOLLOW" and not eyes.visible(now):
            work = "no hand seen"
        mimic.write(view, f"ROBOT {NAMES[eyes.side].upper()} ARM: {work}", x, 118, 0.7,
                    HAND_COLOURS[eyes.side])
    if not taught and not hands.things["bag"].seen(now):
        mimic.write(view, "Bag not found? Drag the mouse around it",
                    14, height - 56, 0.7)
    mimic.write(view, "SPACE start/stop   H home   Q quit   click = ignore/use object",
                14, height - 18, 0.7)


class Mouse(multi.Mouse):
    def __call__(self, *event):
        before = self.eyes.things["bag"]
        super().__call__(*event)
        first, second = self.eyes.eyes
        if first.things["bag"] is not before:         # a new bag was taught
            second.things["bag"] = multi.Thing()
        for kind, thing in first.things.items():
            second.things[kind].ignored = thing.ignored


def main():
    parser = argparse.ArgumentParser(description="Copy both hands with both arms")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    parser.add_argument("--mirror", action="store_true",
                        help="mirror picture: your right hand moves the left arm")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = multi.Finder()
        tracker = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=mimic.model_file(*mimic.HAND_MODEL)),
                running_mode=vision.RunningMode.VIDEO, num_hands=2,
                min_hand_detection_confidence=0.5, min_tracking_confidence=0.5))
        camera = mimic.open_camera(options.camera)
        right = SideArm(0)
        right.connect()
        left = SideArm(1, partner=right)
        if not left.gripper_action.wait_for_server(timeout_sec=20.0):
            raise base.Failed("The left arm is not ready. Restart Terminal 1.")
        right.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    hands, robot = TwoHands(), TwoArms([right, left])
    sharer, mouse = Sharer(hands, robot), Mouse(hands, finder)
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    cv2.setMouseCallback(WINDOW, mouse)
    begin, last, missed, counted = time.monotonic(), -1, 0, 0
    try:
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                if options.mirror:
                    frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                mouse.shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                mouse.frame = frame.copy()
                picture = mimic.mp.Image(
                    image_format=mimic.mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                now = time.monotonic()
                finder.picture = (mouse.frame, now)
                last = max(last + 1, int((now - begin) * 1000))
                seen = tracker.detect_for_video(picture, last)
                if finder.count != counted:
                    counted = finder.count
                    hands.see_objects(finder.results, finder.taken, now)
                hands.see_hands([mimic.Hand(a, b, width, height) for a, b in zip(
                    seen.hand_landmarks, seen.hand_world_landmarks)], now, width)
                hands.think(now)
                sharer.share(now, width)
                draw(frame, hands, robot, mouse.drag, finder.lesson is not None, now)
                cv2.imshow(WINDOW, cv2.resize(
                    frame, None, fx=mouse.shrink, fy=mouse.shrink,
                    interpolation=cv2.INTER_AREA))
            key = ord(chr(cv2.waitKey(1) & 0xFF).lower())
            if key == ord(" "):
                robot.wish = "stop" if robot.active else "start"
            elif key == ord("h"):
                robot.wish = "home"
            elif key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    robot.quit = finder.quit = True
    robot.join(timeout=5.0)
    finder.join(timeout=2.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
```

### avayo_handover_pick.py

Program 7, 457 lines. [Go to the commands](#7-handover-with-several-objects-first-version)

```python
#!/usr/bin/env python3
"""AVAYO handover: the robot gives the bottle from one arm to the other.

Everything of avayo_dual_pick.py works as before (your right hand moves the
robot's right arm, your left hand its left arm). New:

  1. Give the bottle from one of your hands to the other. The robot does it too.
  2. Or press T: the robot does it alone, without your hands.

Keep this file in the same folder as avayo_pick_loop.py, avayo_mimic_pick.py,
avayo_multi_pick.py and avayo_dual_pick.py. Start RViz in Terminal 1 first. Then:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_handover_pick.py            (add  --camera 2  for another camera)

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import math
import os
import sys
import time

try:
    import avayo_dual_pick as dual        # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_dual_pick.py in the same folder as this file?")
import cv2
import numpy as np
from geometry_msgs.msg import Pose
from moveit_msgs.msg import AttachedCollisionObject, CollisionObject, PlanningScene
from shape_msgs.msg import SolidPrimitive

multi, mimic, base, KINDS = dual.multi, dual.mimic, dual.base, dual.KINDS

# ---------------- Settings (metres) ----------------
THING = "bottle"               # what is handed over (one hand under the other)
LOW, UPPER = 0.038, 0.125      # the two places where a hand can hold the bottle
MEET_X = 0.34                  # where the hands meet: in front of the robot ...
MEET_BOTTOM = 0.52             # ... with the bottom of the bottle at this height
MEET_TURN = math.radians(75)   # each hand turns this much towards the middle
WIDE = -0.50                   # the hands open wider for the handover
BACK_OFF = 0.09                # distance of the second hand before it takes it
# ---------------------------------------------------
# A taller bottle, so that two hands fit on it. The bag is held a little lower,
# because it must still fit over the taller bottle.
KINDS["bottle"] = multi.Kind((39,), (0.10, 0.75, 0.15),
                             [(multi.CYLINDER, (0.16, 0.025), 0.080)],
                             0.16, 0.025, LOW, -0.14)
KINDS["bag"] = multi.Kind((24, 26, 28), (0.90, 0.15, 0.35),
                          [(multi.BOX, (0.05, 0.08, 0.044), 0.022),
                           (multi.BOX, (0.012, 0.016, 0.068), 0.078)],
                          0.112, 0.040, 0.085, -0.02)
multi.CLEAR = 0.015
dual.WINDOW = "AVAYO handover"
STRAIGHT = mimic.FORWARD.copy()
GOOD_ELBOW = np.array([-0.34, 0.08, 0.08, 1.92, 0.10, 0.01, 0.04])   # 7 joints


# ================ 1. Eyes: notice that you change the hand ================
class PassingHands(dual.TwoHands):
    def __init__(self):
        super().__init__()
        self.close_since = [None, None]      # since when the free hand is at it

    def think(self, now):
        passed = [None, None]
        for giver in self.eyes:
            taker, side = giver.other, giver.side
            kind = giver.held
            if kind is None or taker.held is not None:
                self.close_since[side] = None
                continue
            thing = taker.things[kind]
            if taker.visible(now) and thing.seen(now) and \
                    thing.gap is not None and thing.gap < 0.7 * taker.size:
                first = self.close_since[side][0] if self.close_since[side] else now
                self.close_since[side] = (first, now)
            elif self.close_since[side] and now - self.close_since[side][1] > 0.8:
                self.close_since[side] = None      # two hands hide each other
            near = self.close_since[side]          # often, so wait a little
            mine = giver.things[kind]
            gone = mine.seen(now) and mine.far_count >= 2
            hidden = giver.lifted and now - giver.hand_time > 0.8
            in_air = giver.table - mine.middle()[1] > 0.6 * giver.size
            # A bottle does not float: if you let go of it in the air, your
            # other hand has it, even if the camera cannot see that hand.
            if not (gone and in_air) and not (
                    near and near[1] - near[0] > 0.3 and (gone or hidden)):
                continue
            table, floor, rest = giver.table, giver.floor, giver.things[kind].rest
            giver.drop()
            thing.rest = rest.copy()         # where it stood on the table
            taker.take(kind, True)
            taker.table, taker.floor, taker.lifted = table, floor, True
            taker.quiet.pop(kind, None)
            self.close_since[side] = None
            passed[side] = f"gives {kind} to the other hand"
        return [p or e for p, e in zip(passed, super().think(now))]


class PassingEyes(dual.HandEyes):
    def cost(self, hand, now, width):
        # While the other hand holds something, this hand may cross the middle.
        cost = super().cost(hand, now, width)
        over = (hand.palm[0] / width - 0.5) * (1 if self.side == 0 else -1)
        if self.held is None and self.other.held and over > 0.03 and \
                now - self.hand_time < 1.0:
            cost -= 3.0
        return cost


# ====================== 2. Robot: hand it over in the air ======================
class TurningArm(dual.SideArm):
    """An arm that can also turn its hand to the side."""

    def __init__(self, side, partner=None):
        super().__init__(side, partner)
        self.turn = 0.0            # direction of the hand; + = to the middle

    def step_to(self, goal, turn=0.0):
        """Like before, but position and direction change together."""
        now = self.tip()
        way = np.asarray(goal, float) - now
        distance, angle = np.linalg.norm(way), turn - self.turn
        speed = min(mimic.HAND_SPEED, 6.0 * distance)
        spin = min(1.5, 6.0 * abs(angle))
        part = 1.0
        if distance > 1e-4:
            part = min(part, speed * self.STEP / distance)
        if abs(angle) > 1e-3:
            part = min(part, spin * self.STEP / abs(angle))
        new_turn = self.turn + part * angle
        c, s = math.cos(new_turn), math.sin(new_turn)
        mimic.FORWARD = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ STRAIGHT
        wrist = now + part * way - base.FINGER_LENGTH * np.array([c, s, 0])
        q = multi.inverse(wrist, self.q, self.rest_pose)
        mimic.FORWARD = STRAIGHT
        change = np.abs(q - self.q).max()
        if change > 0.12:
            q = self.q + (q - self.q) * 0.12 / change
            new_turn = self.turn + part * angle * 0.12 / change
        if not self.is_safe(q):
            return None
        self.q, self.turn = q, new_turn
        self.send(self.arm_topic, list(base.JOINTS), q, 2 * self.STEP)
        return distance + 0.05 * abs(angle)

    def get_ready(self):
        """Always start with the same elbow position. MoveIt alone would choose
        another one each time, and some of them cannot reach the middle."""
        self.gripper(base.GRIPPER_OPEN)
        goal = np.array([mimic.DEPTH - base.GAP - base.FINGER_LENGTH,
                         -0.22, base.GLASS_Z + 0.05])
        q = GOOD_ELBOW
        for _ in range(10):
            q = multi.inverse(goal, q, GOOD_ELBOW)
        self.go_joints(q.tolist(), "Get ready")
        self.q = np.array(self.positions())
        self.rest_pose, self.turn = GOOD_ELBOW.copy(), 0.0

    def hold(self, kind, on):
        """Take the object exactly in the middle of the fingers. Otherwise a
        small error would grow with every handover."""
        if not on:
            super().hold(kind, on)
            return
        info = KINDS[kind]
        item = AttachedCollisionObject(link_name=self.link, touch_links=self.touch)
        obj = item.object
        obj.id, obj.operation = kind, CollisionObject.ADD
        obj.header.frame_id = self.link
        # Seen from the hand: -z points to the fingertips and x points up.
        obj.pose.position.x = -info.grasp
        obj.pose.position.z = -base.FINGER_LENGTH
        obj.pose.orientation.y = obj.pose.orientation.w = math.sqrt(0.5)
        for shape, sizes, height in info.parts:
            part = Pose()
            part.position.z = height
            part.orientation.w = 1.0
            obj.primitives.append(SolidPrimitive(type=shape, dimensions=list(sizes)))
            obj.primitive_poses.append(part)
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


class Part(multi.MultiRobot):
    """One arm of the robot. "forced" = the T key told it to take something."""

    forced = None

    @property
    def held(self):
        return self.forced or self.seen_held

    @held.setter
    def held(self, kind):
        self.seen_held = kind

    def let_go(self):
        super().let_go()
        if self.kind == THING:
            KINDS[THING].grasp = LOW


class GivingArms(dual.TwoArms):
    def __init__(self, arms):
        super().__init__(arms)
        self.parts = [Part(arm) for arm in arms]
        for part, twin in zip(self.parts, reversed(self.parts)):
            part.arm.sibling_spots = twin.spots
        self.job = None            # the handover that is running now
        self.parked = {}           # object -> (side, y, picture u or None)
        self.note = ""

    # ---------- small steps, so the camera and the keys keep working ----------
    def move(self, *goals):
        """Move one or both arms: (part, fingertip place, turn), ..."""
        blocked, start = 0, time.monotonic()
        while True:
            left = [part.arm.step_to(tip, turn) for part, tip, turn in goals]
            if all(d is not None and d < 0.004 for d in left):
                return
            blocked = blocked + 1 if None in left else 0
            if blocked > 80 or time.monotonic() - start > 20.0:
                raise base.Failed("The arms cannot reach the handover place.")
            yield

    @staticmethod
    def pause(seconds):
        for _ in range(int(seconds / mimic.MimicArm.STEP)):
            yield

    def handover(self, giver, taker):
        """The whole handover. Both arms use "right arm" numbers here, so the
        middle of the table is y = 0 for both."""
        self.message = f"Giving the {THING} to the {self.name(taker)} arm"
        print(f"{self.message} ...")
        if taker.in_hand:                    # the other hand must be empty
            taker.choose_target()
            while not taker.put_down_step():
                yield
            taker.let_go()
        info = KINDS[THING]
        hold_1 = info.grasp
        hold_2 = UPPER if hold_1 < 0.5 * (LOW + UPPER) else LOW
        z_1, z_2 = MEET_BOTTOM + hold_1, MEET_BOTTOM + hold_2
        meet = np.array([MEET_X, 0.0, 0.0])
        ahead = np.array([math.cos(MEET_TURN), math.sin(MEET_TURN), 0.0])
        up = np.array([0.0, 0.0, 1.0])
        over = MEET_BOTTOM + LOW             # high enough to pass all objects
        # 1. Straight up, over all other objects. High AND close to the body is
        #    not possible for the arm, so the taker then goes outside first.
        taker_x, taker_y, _ = taker.arm.tip()
        yield from self.move(
            (giver, (mimic.DEPTH, giver.arm.tip()[1], z_1), 0.0),
            (taker, (taker_x, taker_y, over), 0.0))
        yield from self.move((taker, (MEET_X, -0.20, z_2), 0.0))
        # 2. Giver to the middle; taker waits beside it with an open hand
        taker.arm.fingers(WIDE)
        yield from self.move((giver, meet + z_1 * up, MEET_TURN),
                             (taker, meet + z_2 * up - BACK_OFF * ahead, MEET_TURN))
        # 3. Taker goes forward and closes. For a moment both hold it
        yield from self.move((taker, meet + z_2 * up, MEET_TURN))
        taker.arm.fingers(info.hold)
        yield from self.pause(0.5)
        # 4. Only now the giver opens
        giver.arm.fingers(WIDE)
        yield from self.pause(0.5)
        giver.arm.hold(THING, False)
        info.grasp = hold_2
        taker.arm.hold(THING, True)
        giver.in_hand, taker.in_hand, taker.kind = False, True, THING
        for table in (giver.spots, giver.pictured):
            table.pop(THING, None)
        taker.spots[THING] = taker.pictured[THING] = -0.5 * (dual.INNER + dual.OUTER)
        # 5. Apart again
        yield from self.move((giver, meet + z_1 * up - BACK_OFF * ahead, MEET_TURN))
        yield from self.move((giver, (MEET_X, -0.20, over), 0.0),
                             (taker, (mimic.DEPTH, -0.17, z_2), 0.0))
        giver.arm.fingers(base.GRIPPER_OPEN)
        giver.go("BACK")
        giver.goal = tuple(giver.arm.tip())
        taker.go("CARRY")
        taker.goal = tuple(taker.arm.tip())
        self.message = "Copying you"

    def alone(self, giver, taker):
        """T key: the robot takes the bottle itself, then hands it over."""
        self.message = f"Taking the {THING} with the {self.name(giver)} arm"
        giver.forced = THING
        try:
            start = time.monotonic()
            while not giver.in_hand:
                if time.monotonic() - start > 12.0:
                    raise base.Failed(f"The arm could not take the {THING}.")
                giver.tick()
                taker.tick()
                yield
            yield from self.handover(giver, taker)
        finally:
            giver.forced = None
        # Your real bottle did not move. Until you move it, RViz keeps the
        # simulated one on the new side.
        self.parked[THING] = (self.parts.index(taker), -0.20, None)
        yield from self.pause(0.5)

    def name(self, part):
        return dual.NAMES[self.parts.index(part)]

    # ---------- keys and main loop ----------
    def start_alone(self):
        self.note = ""
        owner = [p for p in self.parts if THING in p.spots]
        if not self.active:
            self.note = "Press SPACE first, then T"
        elif self.job is not None:
            pass
        elif any(p.seen_held == THING for p in self.parts):
            self.note = f"You hold the {THING}: give it to your other hand"
        elif not owner:
            self.note = f"I do not see a {THING}"
        elif any(p.in_hand or p.stage != "FOLLOW" for p in self.parts):
            self.note = "The arms are busy. Try again in a moment"
        else:
            taker = self.parts[1 - self.parts.index(owner[0])]
            self.job = self.alone(owner[0], taker)

    def command(self, wish):
        if wish == "handover":
            self.start_alone()
            return
        self.note = ""
        if self.job is not None and wish == "start":
            self.active, self.message = True, "Going on"
            return
        if self.job is not None and wish == "home":
            for _ in self.job:               # finish it, then go home
                time.sleep(mimic.MimicArm.STEP)
            self.job = None
        super().command(wish)

    def round(self):
        """One step of everything, 20 times per second."""
        if self.job is None:
            for giver, taker in zip(self.parts, reversed(self.parts)):
                if giver.in_hand and giver.kind == THING and \
                        taker.seen_held == THING:
                    self.job = self.handover(giver, taker)
        if self.job is not None:
            try:
                next(self.job)
            except StopIteration:
                self.job = None
                self.message = "Copying you"
            except base.Failed:
                self.job = None
                raise
        else:
            for part in self.parts:
                part.tick()

    def run(self):
        for part in self.parts:
            part.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish:
                    self.command(wish)
                elif self.active and start - self.alive < 0.5:
                    self.round()
                elif not self.active and self.job is None:
                    for part in self.parts:
                        if part.stage == "FOLLOW":
                            part.update_table()
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            time.sleep(max(0.0, mimic.MimicArm.STEP - (time.monotonic() - start)))


# ========================= 3. Small changes in the window =========================
class ParkingSharer(dual.Sharer):
    """Keeps the bottle on the new side after the robot moved it alone."""

    def share(self, now, width):
        parked = self.robot.parked.get(THING)
        if parked:
            side, y, first = parked
            thing = self.hands.things[THING]
            if self.hands.held == THING or thing.box is None:
                self.robot.parked.pop(THING, None)
                parked = None
            else:
                u = thing.middle()[0]
                if first is None:
                    self.robot.parked[THING] = (side, y, u)
                elif abs(u - first) > 0.04 * width:      # you moved the real one
                    self.robot.parked.pop(THING, None)
                    parked = None
        self.fixed = parked
        super().share(now, width)
        if parked and THING in self.robot.parts[side].things:
            self.robot.parts[side].things[THING] = (y, 0.0)

    fixed = None

    def choose_side(self, kind, u, width):
        if kind == THING and self.fixed:
            return self.fixed[0]
        return super().choose_side(kind, u, width)


def draw(view, hands, robot, *rest):
    old_draw(view, hands, robot, *rest)
    height = view.shape[0]
    mimic.write(view, f"T = robot gives the {THING} to its other arm",
                14, height - 94, 0.7, (120, 255, 255))
    if robot.note:
        mimic.write(view, robot.note, 14, 156, 0.8, (120, 255, 255))


def wait_key(delay):
    """The T key is handled here; all other keys go on to the main loop."""
    key = old_wait_key(delay)
    if key & 0xFF in (ord("t"), ord("T")) and GivingArms.now is not None:
        GivingArms.now.wish = "handover"
        return -1
    return key


GivingArms.now = None


def make_arms(arms):
    GivingArms.now = GivingArms(arms)
    return GivingArms.now


old_draw, old_wait_key = dual.draw, cv2.waitKey
dual.HandEyes = PassingEyes
dual.TwoHands = PassingHands
dual.SideArm = TurningArm
dual.TwoArms = make_arms
dual.Sharer = ParkingSharer
dual.draw = draw
cv2.waitKey = wait_key

if __name__ == "__main__":
    code = dual.main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
```

### avayo_bottle_handover.py

Program 8, 424 lines. [Go to the commands](#8-bottle-handover-one-bottle-simple-version)

```python
#!/usr/bin/env python3
"""AVAYO bottle handover: one bottle, two arms, nothing else.

The webcam follows only your bottle, not your hands.
  - Lift the bottle: the robot arm on that side lifts its bottle too.
  - Move it over the middle to the other side: the robot gives the bottle from
    one arm to the other, once.
  - Put it down: the robot puts it down.
  - Or leave it on the desk and press T: the robot hands it over alone.

While the robot copies you, the bottle in RViz moves only when an arm carries it.

Keep this file in the same folder as the other avayo_*pick.py files.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_bottle_handover.py          (add  --camera 2  for another camera)

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import os
import sys
import time

try:
    import avayo_handover_pick as give    # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Are all avayo_*pick.py files in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from rclpy.signals import SignalHandlerOptions

dual, multi, mimic, base = give.dual, give.multi, give.mimic, give.base
THING, KINDS = give.THING, give.KINDS
for other in [k for k in KINDS if k != THING]:
    del KINDS[other]                      # only the bottle

# ---------------- Settings ----------------
MIDDLE = 0.07        # the bottle must be this far over the middle (part of width)
CROSS_TIME = 0.6     # ... for this many seconds, before the robot hands it over
LIFT = 0.20          # lifted = this part of its own height above the table
NEW_SCORE, KEEP_SCORE = 0.40, 0.18     # detector confidence: first time, later
# ------------------------------------------
multi.MIN_SCORE.clear()
multi.MIN_SCORE[THING] = KEEP_SCORE
WINDOW = "AVAYO bottle handover"
NAMES = dual.NAMES


# ============================ 1. Eye: the bottle ============================
class BottleEye:
    """Follows one bottle in the picture."""

    def __init__(self):
        self.box = None
        self.time = -99.0          # last time it was seen
        self.wish = None           # the person clicked here
        self.jumps = 0
        self.path = []             # (time, u, bottom)
        self.height = None         # height of the bottle in pixels
        self.table = None          # bottom of the bottle when it stands
        self.side = None           # 0 = robot's right arm, 1 = left arm
        self.cross = None          # since when it is over the middle

    def choose(self, point):
        self.__init__()
        self.wish = np.array(point, float)

    def see(self, results, now, width):
        found = [r for r in results if r[0] == THING]
        if self.wish is not None:
            found = [r for r in found if mimic.outside(self.wish, r[2]) < 40]
        fresh = self.box is None or now - self.time > 4.0
        if fresh:
            found = [r for r in found if r[1] > NEW_SCORE]
            if not found:
                return
            box = max(found, key=lambda r: r[1] * (r[2][3] - r[2][1]))[2]
        else:
            here = mimic.middle(self.box)
            tall = self.box[3] - self.box[1]

            def distance(r):
                return np.linalg.norm(mimic.middle(r[2]) - here)
            near = [r for r in found if distance(r) < 1.2 * tall]
            if near:
                self.jumps = 0
                box = min(near, key=lambda r: distance(r) - 0.5 * tall * r[1])[2]
            else:                          # seen far away: only believe it if
                found = [r for r in found if r[1] > NEW_SCORE]  # it stays there
                self.jumps = self.jumps + 1 if found else 0
                if self.jumps < 5:
                    return
                self.jumps = 0
                box = max(found, key=lambda r: r[1])[2]
        self.wish = None
        if not fresh and now - self.time < 1.0 and \
                np.linalg.norm(mimic.middle(box) - mimic.middle(self.box)) \
                < 0.10 * (box[3] - box[1]):
            box = 0.6 * self.box + 0.4 * box                    # less shaking
        self.box, self.time = box, now
        u, bottom = (box[0] + box[2]) / 2, box[3]
        self.path = [p for p in self.path if now - p[0] < 1.0] + [(now, u, bottom)]
        tall = box[3] - box[1]
        if self.height is None:
            self.height, self.table = tall, bottom
        if self.still():
            above = self.table - bottom
            if above < 0.35 * self.height or self.still(0.03, 4.0):
                # It stands on the desk (or on a book): this is the table now.
                self.table = 0.8 * self.table + 0.2 * bottom
                self.height = 0.8 * self.height + 0.2 * tall
        self.watch_side(u, now, width)

    def still(self, part=0.12, seconds=0.6):
        if seconds > 0.9:
            # A hand always shakes a little; a table does not.
            self.calm = getattr(self, "calm", None)
            if not self.still(part):
                self.calm = None
                return False
            self.calm = self.calm or self.path[-1][0]
            return self.path[-1][0] - self.calm > seconds
        if len(self.path) < 3 or self.path[-1][0] - self.path[0][0] < seconds:
            return False
        return np.ptp(np.array(self.path)[:, 1:], axis=0).max() < part * self.height

    def watch_side(self, u, now, width):
        over = u / width - 0.5
        if self.side is None:
            self.side = int(over > 0)
        elif over * (1 if self.side == 0 else -1) > MIDDLE:
            self.cross = self.cross or now
            if now - self.cross > CROSS_TIME:
                self.side, self.cross = 1 - self.side, None
        else:
            self.cross = None

    def lifted(self):
        return self.table - self.box[3] > LIFT * self.height

    def want(self, width):
        """What the robot should do: (side, y, height above table, lifted, still, u).
        y is always written as for the right arm (negative)."""
        metres = 2 * dual.OUTER / (dual.PICTURE_PART * width)
        u = (self.box[0] + self.box[2]) / 2
        y = (u - width / 2) * metres * (1 if self.side == 0 else -1)
        lift = max(0.0, float(self.table - self.box[3]) * metres * dual.UP)
        return (self.side, float(np.clip(y, -dual.OUTER, -dual.INNER)), lift,
                self.lifted(), self.still(), u)


# ========================= 2. Robot: one owner at a time =========================
class QuietPart(give.Part):
    """An arm that never moves the bottle without carrying it."""

    def update_table(self):
        pass

    follow_glass = update_table


class BottleArms(give.GivingArms):
    def __init__(self, arms):
        super().__init__(arms)
        self.parts = [QuietPart(arm) for arm in arms]
        self.wanted = None         # written by the camera thread
        self.seen_time = -99.0
        self.ignore = None         # after T: place of your real bottle
        self.apart = None          # since when real and simulated place differ
        self.down = None           # since when your bottle stands again
        self.width = 1280

    def owner(self):
        for part in self.parts:
            if part.in_hand or THING in part.spots:
                return part
        return None

    def stand(self, side, y):
        """Put the bottle on the table without an arm (only while not copying)."""
        for part in self.parts:
            part.spots.clear()
            part.pictured.clear()
        part = self.parts[side]
        part.arm.show(THING, y)
        part.spots[THING] = part.pictured[THING] = y

    def busy(self):
        return any(p.in_hand or p.stage != "FOLLOW" for p in self.parts)

    def round(self):
        if self.job is not None:
            try:
                next(self.job)
            except StopIteration:
                self.job, self.message = None, "Copying you"
                self.apart = self.down = None
            except base.Failed:
                self.job = None
                raise
            return
        want, owner = self.wanted, self.owner()
        if want is None:
            for part in self.parts:
                part.tick()
            return
        side, y, lift, lifted, still, u = want
        now = time.monotonic()
        lost = now - self.seen_time
        if owner is None:
            self.stand(side, y)
            return
        if self.ignore is not None:
            if self.ignore == "now":
                self.ignore = u
            if abs(u - self.ignore) < 0.04 * self.width and not lifted:
                for part in self.parts:      # your real bottle did not move
                    part.tick()
                return
            self.ignore = None
        here = self.parts.index(owner)
        if side == here:
            owner.things = {THING: (y, lift)}
        else:                                # wait at the middle for the handover
            owner.things = {THING: (-dual.INNER, lift)}
        if owner.in_hand:
            if side != here and owner.stage == "CARRY":
                self.job = self.handover(owner, self.parts[side])
                return
            standing = (not lifted and still) or lost > 6.0
            self.down = (self.down or now) if standing else None
            if self.down and now - self.down > 0.4:
                owner.held = None            # the arm puts it down
        elif owner.stage == "FOLLOW" and lost < 1.0:
            moved = lifted or side != here or \
                abs(y - owner.spots[THING]) > 0.035
            self.apart = (self.apart or now) if moved else None
            if self.apart and now - self.apart > 0.25:
                owner.held, self.down = THING, None
        for part in self.parts:
            part.tick()

    def alone(self, giver, taker):
        """T key: take the bottle, hand it over, put it down."""
        self.message = f"Taking the {THING} with the {self.name(giver)} arm"
        giver.things = {THING: (giver.spots[THING], 0.0)}
        giver.held = THING
        start = time.monotonic()
        while not giver.in_hand:
            if time.monotonic() - start > 12.0:
                raise base.Failed(f"The arm could not take the {THING}.")
            giver.tick()
            taker.tick()
            yield
        yield from self.handover(giver, taker)
        giver.held = taker.held = None
        taker.things = {THING: (-0.20, 0.0)}
        while taker.in_hand or taker.stage != "FOLLOW":
            giver.tick()
            taker.tick()
            yield
        self.ignore = "now"

    def handover(self, giver, taker):
        yield from super().handover(giver, taker)
        giver.held, taker.held = None, THING
        giver.things, taker.things = {}, {THING: (-0.20, 0.0)}

    def start_alone(self):
        self.note, owner = "", self.owner()
        if not self.active:
            self.note = "Press SPACE first, then T"
        elif owner is None:
            self.note = "Show me the bottle first"
        elif self.job is not None or self.busy():
            self.note = "The arms are busy. Try again in a moment"
        else:
            self.job = self.alone(owner, self.parts[1 - self.parts.index(owner)])

    def command(self, wish):
        super().command(wish)
        if wish in ("start", "home"):
            self.apart = self.down = None

    def run(self):
        for part in self.parts:
            part.held = None
            part.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish:
                    self.command(wish)
                elif self.active and start - self.alive < 0.5:
                    self.round()
                elif not self.active and self.job is None and self.wanted \
                        and not self.busy() and start - self.seen_time < 0.5 \
                        and self.ignore is None:
                    side, y = self.wanted[:2]
                    part = self.owner()
                    if part is None or self.parts.index(part) != side or \
                            abs(part.spots[THING] - y) > 0.012:
                        self.stand(side, y)
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            time.sleep(max(0.0, mimic.MimicArm.STEP - (time.monotonic() - start)))


# ========================= 3. Window and main loop =========================
def draw(view, eye, robot, now):
    height, width = view.shape[:2]
    for part in (0.5 - MIDDLE, 0.5 + MIDDLE):
        x = int(part * width)
        cv2.line(view, (x, 130), (x, height - 60), (120, 255, 255), 1)
    seen = eye.box is not None and now - eye.time < 0.8
    if eye.box is not None and now - eye.time < 3.0:
        x1, y1, x2, y2 = eye.box.astype(int)
        colour = (0, 200, 0) if seen else (130, 130, 130)
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 5 if eye.lifted() else 2)
        mimic.write(view, "bottle - LIFTED" if eye.lifted() else "bottle",
                    max(x1, 8), max(y1 - 10, 160), 0.7)
    waiting = not robot.active and "SPACE" in robot.message
    mimic.write(view, ("ARMS ARE NOT COPYING.  " if waiting else "") + robot.message,
                14, 38, 0.9)
    owner = robot.owner()
    where = "nobody" if owner is None else \
        f"{NAMES[robot.parts.index(owner)]} arm" if owner.in_hand else \
        f"on the table, {NAMES[robot.parts.index(owner)]} side"
    mimic.write(view, f"Camera: {'bottle seen' if seen else 'BOTTLE NOT SEEN'}    "
                      f"Robot's bottle: {where}", 14, 80, 0.7)
    mimic.write(view, "ROBOT RIGHT ARM", 14, 118, 0.7, dual.HAND_COLOURS[0])
    mimic.write(view, "ROBOT LEFT ARM", width - 270, 118, 0.7, dual.HAND_COLOURS[1])
    if robot.note:
        mimic.write(view, robot.note, 14, height - 56, 0.8, (120, 255, 255))
    mimic.write(view, "SPACE start/stop   T = robot hands it over alone   H home   "
                      "Q quit", 14, height - 18, 0.7)


def main():
    parser = argparse.ArgumentParser(description="Hand over one bottle")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = multi.Finder()
        camera = mimic.open_camera(options.camera)
        right = give.TurningArm(0)
        right.connect()
        left = give.TurningArm(1, partner=right)
        if not left.gripper_action.wait_for_server(timeout_sec=20.0):
            raise base.Failed("The left arm is not ready. Restart Terminal 1.")
        right.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    eye, robot = BottleEye(), BottleArms([right, left])
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    shrink = 1.0

    def on_mouse(event, u, v, *_):
        if event == cv2.EVENT_LBUTTONDOWN and not robot.active:
            eye.choose((u / shrink, v / shrink))

    cv2.setMouseCallback(WINDOW, on_mouse)
    missed, counted = 0, 0
    keys = {ord("h"): "home", ord("t"): "handover"}
    try:
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                width = frame.shape[1]
                shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                now = time.monotonic()
                finder.picture = (frame.copy(), now)
                if finder.count != counted:
                    counted = finder.count
                    eye.see(finder.results, now, width)
                if eye.box is not None:
                    robot.width, robot.seen_time = width, eye.time
                    robot.wanted = eye.want(width)
                robot.alive = now
                draw(frame, eye, robot, now)
                cv2.imshow(WINDOW, cv2.resize(frame, None, fx=shrink, fy=shrink,
                                              interpolation=cv2.INTER_AREA))
            key = ord(chr(cv2.waitKey(1) & 0xFF).lower())
            if key == ord(" "):
                robot.wish = "stop" if robot.active else "start"
            elif key in keys:
                robot.wish = keys[key]
            elif key in (ord("q"), 27):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    robot.quit = finder.quit = True
    robot.join(timeout=5.0)
    finder.join(timeout=2.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
```

### bicep_pose_both_arms.py

File in this repository: [`snippets/openarm/bicep_pose_both_arms.py`](../snippets/openarm/bicep_pose_both_arms.py)

Program 9, 93 lines. [Go to the commands](#9-bicep-pose-both-arms)

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class BothArmsBicepPose(Node):
    def __init__(self):
        super().__init__("both_arms_bicep_pose")
        self._left_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._done = 0

    def _make_traj(self, prefix: str, points: list[tuple[list[float], int]]) -> JointTrajectory:
        traj = JointTrajectory()
        traj.joint_names = [f"{prefix}_joint{i}" for i in range(1, 8)]
        for positions, sec in points:
            pt = JointTrajectoryPoint()
            pt.positions = positions
            pt.time_from_start = Duration(sec=sec, nanosec=0)
            traj.points.append(pt)
        return traj

    def _send_goal(self, client: ActionClient, name: str, traj: JointTrajectory):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal(f, name))

    def _on_goal(self, fut, name: str):
        handle = fut.result()
        if not handle.accepted:
            self.get_logger().error(f"{name} goal rejected")
            self._finish()
            return
        self.get_logger().info(f"{name} goal accepted")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_result(f, name))

    def _on_result(self, fut, name: str):
        code = fut.result().result.error_code
        self.get_logger().info(f"{name} finished (error_code={code})")
        self._finish()

    def _finish(self):
        self._done += 1
        if self._done >= 2:
            rclpy.shutdown()

    def run(self):
        self.get_logger().info("Waiting for left and right trajectory action servers...")
        self._left_client.wait_for_server()
        self._right_client.wait_for_server()

        # [joint1, joint2, joint3, joint4 (elbow), joint5, joint6, joint7]
        LEFT_BICEP = [0.0, -0.5, 0.0, 1.5, 0.0, 0.0, 0.0]
        RIGHT_BICEP = [0.0, 0.5, 0.0, 1.5, 0.0, 0.0, 0.0]
        ZERO_POSE = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        left_points = [
            (LEFT_BICEP, 3),
            (LEFT_BICEP, 5),
            (ZERO_POSE, 8),
        ]
        right_points = [
            (RIGHT_BICEP, 3),
            (RIGHT_BICEP, 5),
            (ZERO_POSE, 8),
        ]

        self._send_goal(self._left_client, "left", self._make_traj("openarm_left", left_points))
        self._send_goal(self._right_client, "right", self._make_traj("openarm_right", right_points))


def main():
    rclpy.init()
    node = BothArmsBicepPose()
    node.run()
    rclpy.spin(node)


if __name__ == "__main__":
    main()
```

### both_arms_at_once.py

File in this repository: [`snippets/openarm/both_arms_at_once.py`](../snippets/openarm/both_arms_at_once.py)

Program 10, 91 lines. [Go to the commands](#10-both-arms-at-once-wave)

```python
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class BothArmsSimultaneous(Node):
    def __init__(self):
        super().__init__("both_arms_simultaneous")
        self._left_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._done = 0

    def _build_traj(self, prefix: str, points_sec: list[tuple[list[float], int]]) -> JointTrajectory:
        traj = JointTrajectory()
        traj.joint_names = [f"{prefix}_joint{i}" for i in range(1, 8)]
        for pos, sec in points_sec:
            pt = JointTrajectoryPoint()
            pt.positions = pos
            pt.time_from_start = Duration(sec=sec, nanosec=0)
            traj.points.append(pt)
        return traj

    def _send(self, client: ActionClient, name: str, traj: JointTrajectory):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal(f, name))

    def _on_goal(self, fut, name: str):
        handle = fut.result()
        if not handle.accepted:
            self.get_logger().error(f"{name} goal rejected")
            self._finish()
            return
        self.get_logger().info(f"{name} goal accepted")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_done(f, name))

    def _on_done(self, fut, name: str):
        code = fut.result().result.error_code
        self.get_logger().info(f"{name} finished (error_code={code})")
        self._finish()

    def _finish(self):
        self._done += 1
        if self._done >= 2:
            rclpy.shutdown()

    def run(self):
        self.get_logger().info("Waiting for both arm action servers...")
        self._left_client.wait_for_server()
        self._right_client.wait_for_server()

        left_pts = [
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.6, 0.0], 2),
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.1, 0.0], 3),
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.6, 0.0], 4),
            ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 6),
        ]

        right_pts = [
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.6, 0.0], 2),
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.1, 0.0], 3),
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.6, 0.0], 4),
            ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 6),
        ]

        self._send(self._left_client, "left", self._build_traj("openarm_left", left_pts))
        self._send(self._right_client, "right", self._build_traj("openarm_right", right_pts))


def main():
    rclpy.init()
    node = BothArmsSimultaneous()
    node.run()
    rclpy.spin(node)


if __name__ == "__main__":
    main()
```

### openarm_dashboard.py

File in this repository: [`snippets/openarm/openarm_dashboard.py`](../snippets/openarm/openarm_dashboard.py)

Program 11, 307 lines. [Go to the commands](#11-openarm-dashboard)

```python
import math
import threading
import time
import tkinter as tk
from tkinter import ttk

import rclpy
from rclpy.action import ActionClient
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
ALL_ARM_JOINTS = set(LEFT_JOINTS + RIGHT_JOINTS)


def direction_label(joint_name: str, deg: float) -> str:
    if abs(deg) < 0.5:
        return "Center / 0°"
    side = "Left" if "left" in joint_name else "Right"
    sign_word = "+ (Pos)" if deg > 0 else "- (Neg)"
    if joint_name.endswith("joint4"):
        motion = "Bend / Flex" if deg > 0 else "Extend"
    elif joint_name.endswith("joint6"):
        motion = "Wave / Wrist +" if deg > 0 else "Wave / Wrist -"
    else:
        motion = f"{side} {sign_word}"
    return f"{motion} ({sign_word})"


class DashboardBridge(Node):
    def __init__(self, on_status):
        super().__init__("openarm_joint_dashboard")
        self.on_status = on_status

        self._lock = threading.Lock()
        self.latest_deg = {j: 0.0 for j in LEFT_JOINTS + RIGHT_JOINTS}
        self.baseline_deg = dict(self.latest_deg)
        self.msg_count = 0
        self.last_msg_time = 0.0
        self.hz = 0.0
        self.dirty = False

        qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        # Fallback to RELIABLE if publisher requires it
        try:
            self.create_subscription(JointState, "/joint_states", self._on_joint_states, qos)
        except Exception:
            self.create_subscription(JointState, "/joint_states", self._on_joint_states, 10)

        self._left_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )

    def _on_joint_states(self, msg: JointState):
        if not msg.name or not msg.position:
            return
        now = time.monotonic()
        with self._lock:
            changed_any = False
            for name, pos in zip(msg.name, msg.position):
                if name in ALL_ARM_JOINTS and not math.isnan(pos):
                    deg = math.degrees(pos)
                    if abs(deg - self.latest_deg.get(name, 0.0)) > 1e-4:
                        changed_any = True
                    self.latest_deg[name] = deg

            if self.last_msg_time > 0.0:
                dt = now - self.last_msg_time
                if dt > 1e-4:
                    inst_hz = 1.0 / dt
                    self.hz = 0.85 * self.hz + 0.15 * inst_hz
            self.last_msg_time = now
            self.msg_count += 1
            if changed_any or self.msg_count == 1:
                self.dirty = True

    def snapshot(self):
        with self._lock:
            angles = dict(self.latest_deg)
            deltas = {j: angles[j] - self.baseline_deg.get(j, 0.0) for j in LEFT_JOINTS + RIGHT_JOINTS}
            # Roll baseline slowly when stationary so delta highlights active displacement
            max_step = max(
                (abs(angles[j] - self.baseline_deg.get(j, 0.0)) for j in LEFT_JOINTS + RIGHT_JOINTS),
                default=0.0,
            )
            if max_step < 0.05:
                self.baseline_deg = dict(angles)
            count = self.msg_count
            hz = self.hz
            age = (time.monotonic() - self.last_msg_time) if self.last_msg_time > 0 else 999.0
            dirty = self.dirty
            self.dirty = False
        return angles, deltas, count, hz, age, dirty

    def reset_baseline(self):
        with self._lock:
            self.baseline_deg = dict(self.latest_deg)
            self.dirty = True

    def send_pose(self, arm: str, deg_values: list[float], duration_sec: float = 1.5):
        client = self._left_ac if arm == "left" else self._right_ac
        names = LEFT_JOINTS if arm == "left" else RIGHT_JOINTS
        if not client.wait_for_server(timeout_sec=1.5):
            self.on_status(f"{arm.upper()} controller action server not ready")
            return

        traj = JointTrajectory()
        traj.joint_names = names
        pt = JointTrajectoryPoint()
        pt.positions = [math.radians(v) for v in deg_values]
        pt.time_from_start = Duration(
            sec=int(duration_sec),
            nanosec=int((duration_sec % 1.0) * 1e9),
        )
        traj.points = [pt]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        self.on_status(f"Sending {arm} arm goal...")
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal_sent(f, arm))

    def _on_goal_sent(self, fut, arm: str):
        try:
            handle = fut.result()
        except Exception as exc:
            self.on_status(f"{arm} goal error: {exc}")
            return
        if not handle.accepted:
            self.on_status(f"{arm} goal rejected")
            return
        self.on_status(f"{arm} arm executing...")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_goal_done(f, arm))

    def _on_goal_done(self, fut, arm: str):
        try:
            code = fut.result().result.error_code
            self.on_status(f"{arm} arm done (code={code})")
        except Exception as exc:
            self.on_status(f"{arm} result error: {exc}")


class DashboardGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("OpenArm 2.0 Live Dashboard & Controller")
        self.bridge = None
        self.rows = {}
        self.sliders = {"left": [], "right": []}
        self._override_status_until = 0.0
        self._override_status_text = ""

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        self.status_lbl = ttk.Label(top, text="Waiting for /joint_states...", font=("Sans", 10, "bold"))
        self.status_lbl.pack(side="left")

        btns = ttk.Frame(top)
        btns.pack(side="right")
        ttk.Button(btns, text="Zero Both", command=self.zero_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Wave Both", command=self.wave_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Reset Δ", command=self.reset_delta).pack(side="left", padx=3)

        body = ttk.Frame(root, padding=(10, 0, 10, 10))
        body.pack(fill="both", expand=True)

        for col, (arm_key, title, joints) in enumerate(
            [("left", "LEFT ARM", LEFT_JOINTS), ("right", "RIGHT ARM", RIGHT_JOINTS)]
        ):
            box = ttk.LabelFrame(body, text=title, padding=8)
            box.grid(row=0, column=col, padx=6, sticky="nsew")
            body.columnconfigure(col, weight=1)

            for idx, text in enumerate(["Joint", "Angle", "Δ", "Direction", "Target (deg)"]):
                ttk.Label(box, text=text, font=("Sans", 9, "bold")).grid(row=0, column=idx, sticky="w", padx=3)

            for r, jname in enumerate(joints, start=1):
                lbl_j = ttk.Label(box, text=jname.replace("openarm_", ""))
                lbl_a = ttk.Label(box, text="+0.0°", width=8, anchor="e")
                lbl_d = ttk.Label(box, text="+0.0", width=7, anchor="e")
                lbl_dir = ttk.Label(box, text="Center / 0°", width=20)
                slider = tk.Scale(box, from_=-90, to=90, orient="horizontal", length=110, resolution=1, showvalue=False)

                lbl_j.grid(row=r, column=0, sticky="w", pady=1, padx=3)
                lbl_a.grid(row=r, column=1, sticky="e", pady=1, padx=3)
                lbl_d.grid(row=r, column=2, sticky="e", pady=1, padx=3)
                lbl_dir.grid(row=r, column=3, sticky="w", pady=1, padx=3)
                slider.grid(row=r, column=4, sticky="w", pady=1, padx=3)

                self.rows[jname] = (lbl_a, lbl_d, lbl_dir)
                self.sliders[arm_key].append(slider)

            ttk.Button(
                box,
                text=f"Move {title}",
                command=lambda k=arm_key: self.apply_arm(k),
            ).grid(row=len(joints) + 1, column=0, columnspan=5, pady=(6, 0), sticky="ew")

        self.root.after(50, self._poll_ui)

    def set_status(self, text: str):
        self._override_status_text = text
        self._override_status_until = time.monotonic() + 3.0

    def reset_delta(self):
        if self.bridge:
            self.bridge.reset_baseline()

    def apply_arm(self, arm_key: str):
        if not self.bridge:
            return
        vals = [float(s.get()) for s in self.sliders[arm_key]]
        threading.Thread(target=self.bridge.send_pose, args=(arm_key, vals, 1.5), daemon=True).start()

    def zero_both(self):
        if not self.bridge:
            return
        for k in ("left", "right"):
            for s in self.sliders[k]:
                s.set(0)
            threading.Thread(target=self.bridge.send_pose, args=(k, [0.0] * 7, 1.5), daemon=True).start()

    def wave_both(self):
        if not self.bridge:
            return
        left_wave = [17.0, 11.0, 0.0, -45.0, 0.0, 45.0, 0.0]
        right_wave = [-17.0, -11.0, 0.0, -45.0, 0.0, -45.0, 0.0]
        for s, v in zip(self.sliders["left"], left_wave):
            s.set(v)
        for s, v in zip(self.sliders["right"], right_wave):
            s.set(v)
        threading.Thread(target=self.bridge.send_pose, args=("left", left_wave, 1.5), daemon=True).start()
        threading.Thread(target=self.bridge.send_pose, args=("right", right_wave, 1.5), daemon=True).start()

    def _poll_ui(self):
        if self.bridge:
            angles, deltas, count, hz, age, dirty = self.bridge.snapshot()
            now = time.monotonic()
            if count == 0 or age > 2.0:
                status = f"Stale / Waiting (/joint_states age={age:.1f}s)"
            else:
                moving = any(abs(d) >= 0.5 for d in deltas.values())
                tag = " [MOVING]" if moving else ""
                status = f"Live{tag} | {hz:.0f} Hz | msgs: {count}"
            if now < self._override_status_until:
                status = f"{self._override_status_text}  ||  {status}"
            self.status_lbl.config(text=status)

            if dirty or count <= 2:
                for jname, (lbl_a, lbl_d, lbl_dir) in self.rows.items():
                    deg = angles.get(jname, 0.0)
                    delta = deltas.get(jname, 0.0)
                    lbl_a.config(text=f"{deg:+.1f}°")
                    lbl_d.config(text=f"{delta:+.1f}")
                    lbl_dir.config(text=direction_label(jname, deg))

        self.root.after(50, self._poll_ui)


def main():
    rclpy.init()
    root = tk.Tk()
    gui = DashboardGUI(root)
    bridge = DashboardBridge(gui.set_status)
    gui.bridge = bridge

    executor = SingleThreadedExecutor()
    executor.add_node(bridge)
    stop_event = threading.Event()

    def _spin():
        while not stop_event.is_set() and rclpy.ok():
            executor.spin_once(timeout_sec=0.05)

    t = threading.Thread(target=_spin, daemon=True)
    t.start()
    try:
        root.mainloop()
    finally:
        stop_event.set()
        t.join(timeout=1.0)
        executor.remove_node(bridge)
        bridge.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### openarm_moveit2_dashboard.py

File in this repository: [`snippets/openarm/openarm_moveit2_dashboard.py`](../snippets/openarm/openarm_moveit2_dashboard.py)

Program 12, 341 lines. [Go to the commands](#12-openarm-moveit-2-dashboard)

```python
import math
import threading
import time
import tkinter as tk
from tkinter import ttk

import rclpy
from rclpy.action import ActionClient
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
ALL_ARM_JOINTS = set(LEFT_JOINTS + RIGHT_JOINTS)


def direction_label(joint_name: str, deg: float) -> str:
    if abs(deg) < 0.5:
        return "Center / 0°"
    side = "Left" if "left" in joint_name else "Right"
    sign_word = "+ (Pos)" if deg > 0 else "- (Neg)"
    if joint_name.endswith("joint4"):
        motion = "Bend / Flex" if deg > 0 else "Extend"
    elif joint_name.endswith("joint6"):
        motion = "Wave / Wrist +" if deg > 0 else "Wave / Wrist -"
    else:
        motion = f"{side} {sign_word}"
    return f"{motion} ({sign_word})"


class MoveIt2DashboardNode(Node):
    def __init__(self, on_status):
        super().__init__("openarm_moveit2_dashboard")
        self.on_status = on_status

        self._lock = threading.Lock()
        self.latest_deg = {j: 0.0 for j in LEFT_JOINTS + RIGHT_JOINTS}
        self.baseline_deg = dict(self.latest_deg)
        self.msg_count = 0
        self.last_msg_time = 0.0
        self.hz = 0.0
        self.dirty = False

        qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
        )
        self.create_subscription(JointState, "/joint_states", self._on_joint_states, qos)

        self._left_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )

    def _on_joint_states(self, msg: JointState):
        if not msg.name or not msg.position:
            return
        now = time.monotonic()
        with self._lock:
            changed_any = False
            for name, pos in zip(msg.name, msg.position):
                if name in ALL_ARM_JOINTS and not math.isnan(pos):
                    deg = math.degrees(pos)
                    if abs(deg - self.latest_deg.get(name, 0.0)) > 1e-4:
                        changed_any = True
                    self.latest_deg[name] = deg

            if self.last_msg_time > 0.0:
                dt = now - self.last_msg_time
                if dt > 1e-4:
                    self.hz = 0.85 * self.hz + 0.15 * (1.0 / dt)
            self.last_msg_time = now
            self.msg_count += 1
            if changed_any or self.msg_count == 1:
                self.dirty = True

    def check_moveit2_health(self) -> str:
        node_names = [n for n, _ in self.get_node_names_and_namespaces()]
        has_move_group = any("move_group" in n for n in node_names)
        has_rviz = any("rviz" in n for n in node_names)
        left_ok = self._left_ac.wait_for_server(timeout_sec=0.2)
        right_ok = self._right_ac.wait_for_server(timeout_sec=0.2)
        return (
            f"move_group={'OK' if has_move_group else 'OFF'} | "
            f"rviz={'OK' if has_rviz else 'OFF'} | "
            f"L_ctrl={'OK' if left_ok else 'OFF'} | "
            f"R_ctrl={'OK' if right_ok else 'OFF'}"
        )

    def snapshot(self):
        with self._lock:
            angles = dict(self.latest_deg)
            deltas = {j: angles[j] - self.baseline_deg.get(j, 0.0) for j in LEFT_JOINTS + RIGHT_JOINTS}
            max_step = max(
                (abs(angles[j] - self.baseline_deg.get(j, 0.0)) for j in LEFT_JOINTS + RIGHT_JOINTS),
                default=0.0,
            )
            if max_step < 0.05:
                self.baseline_deg = dict(angles)
            count = self.msg_count
            hz = self.hz
            age = (time.monotonic() - self.last_msg_time) if self.last_msg_time > 0 else 999.0
            dirty = self.dirty
            self.dirty = False
        return angles, deltas, count, hz, age, dirty

    def reset_baseline(self):
        with self._lock:
            self.baseline_deg = dict(self.latest_deg)
            self.dirty = True

    def send_arm_pose(self, arm: str, deg_values: list[float], duration_sec: float = 1.5):
        client = self._left_ac if arm == "left" else self._right_ac
        names = LEFT_JOINTS if arm == "left" else RIGHT_JOINTS
        if not client.wait_for_server(timeout_sec=1.5):
            self.on_status(f"{arm.upper()} controller action server not ready")
            return

        traj = JointTrajectory()
        traj.joint_names = names
        pt = JointTrajectoryPoint()
        pt.positions = [math.radians(v) for v in deg_values]
        pt.time_from_start = Duration(
            sec=int(duration_sec),
            nanosec=int((duration_sec % 1.0) * 1e9),
        )
        traj.points = [pt]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        self.on_status(f"Sending {arm} arm trajectory...")
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal_sent(f, arm))

    def _on_goal_sent(self, fut, arm: str):
        try:
            handle = fut.result()
        except Exception as exc:
            self.on_status(f"{arm} goal error: {exc}")
            return
        if not handle.accepted:
            self.on_status(f"{arm} goal rejected")
            return
        self.on_status(f"{arm} arm executing...")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_goal_done(f, arm))

    def _on_goal_done(self, fut, arm: str):
        try:
            code = fut.result().result.error_code
            self.on_status(f"{arm} arm done (code={code})")
        except Exception as exc:
            self.on_status(f"{arm} result error: {exc}")


class MoveIt2DashboardApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("OpenArm 2.0 MoveIt2 Dashboard")
        self.node = None
        self.rows = {}
        self.sliders = {"left": [], "right": []}
        self._override_until = 0.0
        self._override_text = ""
        self._health_text = "Checking MoveIt2..."
        self._last_health_check = 0.0

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        self.status_lbl = ttk.Label(top, text="Waiting for /joint_states...", font=("Sans", 10, "bold"))
        self.status_lbl.pack(side="left")

        btns = ttk.Frame(top)
        btns.pack(side="right")
        ttk.Button(btns, text="Zero Both", command=self.zero_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Wave Both", command=self.wave_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Bicep Pose", command=self.bicep_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Reset Δ", command=self.reset_delta).pack(side="left", padx=3)

        self.health_lbl = ttk.Label(root, text=self._health_text, padding=(10, 0, 10, 6), font=("Sans", 9))
        self.health_lbl.pack(fill="x")

        body = ttk.Frame(root, padding=(10, 0, 10, 10))
        body.pack(fill="both", expand=True)

        for col, (arm_key, title, joints) in enumerate(
            [("left", "LEFT ARM", LEFT_JOINTS), ("right", "RIGHT ARM", RIGHT_JOINTS)]
        ):
            box = ttk.LabelFrame(body, text=title, padding=8)
            box.grid(row=0, column=col, padx=6, sticky="nsew")
            body.columnconfigure(col, weight=1)

            for idx, text in enumerate(["Joint", "Angle", "Δ", "Direction", "Target (deg)"]):
                ttk.Label(box, text=text, font=("Sans", 9, "bold")).grid(row=0, column=idx, sticky="w", padx=3)

            for r, jname in enumerate(joints, start=1):
                lbl_j = ttk.Label(box, text=jname.replace("openarm_", ""))
                lbl_a = ttk.Label(box, text="+0.0°", width=8, anchor="e")
                lbl_d = ttk.Label(box, text="+0.0", width=7, anchor="e")
                lbl_dir = ttk.Label(box, text="Center / 0°", width=20)
                slider = tk.Scale(box, from_=-90, to=90, orient="horizontal", length=110, resolution=1, showvalue=False)

                lbl_j.grid(row=r, column=0, sticky="w", pady=1, padx=3)
                lbl_a.grid(row=r, column=1, sticky="e", pady=1, padx=3)
                lbl_d.grid(row=r, column=2, sticky="e", pady=1, padx=3)
                lbl_dir.grid(row=r, column=3, sticky="w", pady=1, padx=3)
                slider.grid(row=r, column=4, sticky="w", pady=1, padx=3)

                self.rows[jname] = (lbl_a, lbl_d, lbl_dir)
                self.sliders[arm_key].append(slider)

            ttk.Button(
                box,
                text=f"Execute {title}",
                command=lambda k=arm_key: self.apply_arm(k),
            ).grid(row=len(joints) + 1, column=0, columnspan=5, pady=(6, 0), sticky="ew")

        self.root.after(50, self._poll_ui)

    def set_status(self, text: str):
        self._override_text = text
        self._override_until = time.monotonic() + 3.0

    def reset_delta(self):
        if self.node:
            self.node.reset_baseline()

    def apply_arm(self, arm_key: str):
        if not self.node:
            return
        vals = [float(s.get()) for s in self.sliders[arm_key]]
        threading.Thread(target=self.node.send_arm_pose, args=(arm_key, vals, 1.5), daemon=True).start()

    def zero_both(self):
        if not self.node:
            return
        for k in ("left", "right"):
            for s in self.sliders[k]:
                s.set(0)
            threading.Thread(target=self.node.send_arm_pose, args=(k, [0.0] * 7, 1.5), daemon=True).start()

    def wave_both(self):
        if not self.node:
            return
        left_wave = [17.0, 11.0, 0.0, -45.0, 0.0, 45.0, 0.0]
        right_wave = [-17.0, -11.0, 0.0, -45.0, 0.0, -45.0, 0.0]
        for s, v in zip(self.sliders["left"], left_wave):
            s.set(v)
        for s, v in zip(self.sliders["right"], right_wave):
            s.set(v)
        threading.Thread(target=self.node.send_arm_pose, args=("left", left_wave, 1.5), daemon=True).start()
        threading.Thread(target=self.node.send_arm_pose, args=("right", right_wave, 1.5), daemon=True).start()

    def bicep_both(self):
        if not self.node:
            return
        left_b = [0.0, -28.0, 0.0, 86.0, 0.0, 0.0, 0.0]
        right_b = [0.0, 28.0, 0.0, 86.0, 0.0, 0.0, 0.0]
        for s, v in zip(self.sliders["left"], left_b):
            s.set(v)
        for s, v in zip(self.sliders["right"], right_b):
            s.set(v)
        threading.Thread(target=self.node.send_arm_pose, args=("left", left_b, 1.5), daemon=True).start()
        threading.Thread(target=self.node.send_arm_pose, args=("right", right_b, 1.5), daemon=True).start()

    def _poll_ui(self):
        if self.node:
            now = time.monotonic()
            if now - self._last_health_check > 2.0:
                self._last_health_check = now
                threading.Thread(target=self._refresh_health, daemon=True).start()

            angles, deltas, count, hz, age, dirty = self.node.snapshot()
            if count == 0 or age > 2.0:
                status = f"Waiting for /joint_states (age={age:.1f}s)"
            else:
                moving = any(abs(d) >= 0.5 for d in deltas.values())
                tag = " [MOVING]" if moving else ""
                status = f"Live{tag} | {hz:.0f} Hz | msgs: {count}"
            if now < self._override_until:
                status = f"{self._override_text}  ||  {status}"
            self.status_lbl.config(text=status)
            self.health_lbl.config(text=f"MoveIt2 Status: {self._health_text}")

            if dirty or count <= 2:
                for jname, (lbl_a, lbl_d, lbl_dir) in self.rows.items():
                    deg = angles.get(jname, 0.0)
                    delta = deltas.get(jname, 0.0)
                    lbl_a.config(text=f"{deg:+.1f}°")
                    lbl_d.config(text=f"{delta:+.1f}")
                    lbl_dir.config(text=direction_label(jname, deg))

        self.root.after(50, self._poll_ui)

    def _refresh_health(self):
        if self.node:
            self._health_text = self.node.check_moveit2_health()


def main():
    rclpy.init()
    root = tk.Tk()
    app = MoveIt2DashboardApp(root)
    node = MoveIt2DashboardNode(app.set_status)
    app.node = node

    executor = SingleThreadedExecutor()
    executor.add_node(node)
    stop_event = threading.Event()

    def _spin():
        while not stop_event.is_set() and rclpy.ok():
            executor.spin_once(timeout_sec=0.05)

    t = threading.Thread(target=_spin, daemon=True)
    t.start()
    try:
        root.mainloop()
    finally:
        stop_event.set()
        t.join(timeout=1.0)
        executor.remove_node(node)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### moveit2_both_arms_mimic.py

File in this repository: [`snippets/openarm/moveit2_both_arms_mimic.py`](../snippets/openarm/moveit2_both_arms_mimic.py)

Program 13, 148 lines. [Go to the commands](#13-both-arms-mimic-webcam)

```python
import time
import cv2
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


class MoveIt2BothArmsMimic(Node):
    def __init__(self):
        super().__init__("moveit2_both_arms_mimic")
        self._left_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._busy = False
        self._last_sent = 0.0
        self._l_sh = self._l_el = self._r_sh = self._r_el = 0.0

    def _send_arm(self, client, joints, q):
        if not client.server_is_ready():
            return False
        traj = JointTrajectory()
        traj.joint_names = joints
        pt = JointTrajectoryPoint()
        pt.positions = q
        pt.time_from_start = Duration(sec=0, nanosec=600_000_000)
        traj.points = [pt]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        fut = client.send_goal_async(goal)
        fut.add_done_callback(self._on_goal)
        return True

    def _on_goal(self, fut):
        handle = fut.result()
        if not handle or not handle.accepted:
            self._busy = False
            return
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda _: setattr(self, "_busy", False))

    def send_both(self, l_sh, l_el, r_sh, r_el):
        now = time.monotonic()
        if self._busy or (now - self._last_sent) < 0.75:
            return

        q_left = [0.0, clamp(l_sh, -0.4, 0.6), 0.0, clamp(l_el, -1.2, 0.2), 0.0, 0.0, 0.0]
        q_right = [0.0, clamp(-r_sh, -0.6, 0.4), 0.0, clamp(r_el, -1.2, 0.2), 0.0, 0.0, 0.0]

        self._busy = True
        self._last_sent = now
        ok_l = self._send_arm(self._left_ac, LEFT_JOINTS, q_left)
        ok_r = self._send_arm(self._right_ac, RIGHT_JOINTS, q_right)
        if not (ok_l or ok_r):
            self._busy = False


def get_pose_detector():
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "pose"):
            return ("solutions", mp.solutions.pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6))
    except Exception:
        pass
    return ("fallback", None)


def main():
    rclpy.init()
    node = MoveIt2BothArmsMimic()
    cap = cv2.VideoCapture(0)
    mode, detector = get_pose_detector()
    node.get_logger().info(f"Pose detector mode: {mode}")
    alpha = 0.25

    try:
        while rclpy.ok() and cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)

            if mode == "solutions":
                import mediapipe as mp
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = detector.process(rgb)
                if res.pose_landmarks:
                    lm = res.pose_landmarks.landmark
                    l_sh, l_el, l_wr = lm[11], lm[13], lm[15]
                    r_sh, r_el, r_wr = lm[12], lm[14], lm[16]

                    raw_l_sh = clamp((l_sh.y - l_wr.y) * 1.2, -0.4, 0.6)
                    raw_l_el = clamp(-(l_el.y - l_sh.y) * 2.0, -1.2, 0.2)
                    raw_r_sh = clamp((r_sh.y - r_wr.y) * 1.2, -0.4, 0.6)
                    raw_r_el = clamp(-(r_el.y - r_sh.y) * 2.0, -1.2, 0.2)

                    node._l_sh = alpha * raw_l_sh + (1 - alpha) * node._l_sh
                    node._l_el = alpha * raw_l_el + (1 - alpha) * node._l_el
                    node._r_sh = alpha * raw_r_sh + (1 - alpha) * node._r_sh
                    node._r_el = alpha * raw_r_el + (1 - alpha) * node._r_el
                    node.send_both(node._l_sh, node._l_el, node._r_sh, node._r_el)
            else:
                # Keyboard fallback so you can still test MoveIt2 both-arms mimic immediately
                k = cv2.waitKey(1) & 0xFF
                if k == ord("q"):
                    break
                if k == ord("w"):
                    node.send_both(0.35, -0.7, 0.35, -0.7)
                elif k == ord("z"):
                    node.send_both(0.0, 0.0, 0.0, 0.0)
                cv2.putText(frame, "Fallback: press w=wave, z=zero, q=quit", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                rclpy.spin_once(node, timeout_sec=0.01)
                cv2.imshow("MoveIt2 Both Arms Mimic", frame)
                continue

            rclpy.spin_once(node, timeout_sec=0.01)
            cv2.imshow("MoveIt2 Both Arms Mimic (q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        if mode == "solutions" and detector is not None:
            detector.close()
        cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### hand_direction_mimic_7dof.py

File in this repository: [`snippets/openarm/hand_direction_mimic_7dof.py`](../snippets/openarm/hand_direction_mimic_7dof.py)

Program 14, 165 lines. [Go to the commands](#14-hand-direction-control-with-the-7-dof-dashboard)

```python
import json
import math
import socket
import time
import cv2
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]

# Full 7-DOF poses in radians: [j1, j2, j3, j4, j5, j6, j7]
# Tune j1/j2/j3/j5/j6/j7 signs against your RViz URDF readout if needed.
DIR_POSES_LEFT_7DOF = {
    "IDLE":     [0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00],
    "UP":       [0.10,  0.55,  0.15, -0.35,  0.00,  0.20,  0.00],
    "DOWN":     [0.00, -0.35,  0.00, -0.10,  0.00, -0.15,  0.00],
    "LEFT":     [0.45,  0.15,  0.25, -0.30,  0.20,  0.10,  0.00],
    "RIGHT":    [-0.25, 0.15, -0.25, -0.30, -0.20, -0.10,  0.00],
    "FORWARD":  [0.00,  0.30,  0.00, -0.95,  0.00,  0.35,  0.15],
    "BACKWARD": [0.00, -0.25, -0.15, -0.50, -0.15, -0.20, -0.10],
}

DIR_POSES_RIGHT_7DOF = {
    "IDLE":     [0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00],
    "UP":       [-0.10, -0.55, -0.15, -0.35,  0.00, -0.20,  0.00],
    "DOWN":     [0.00,  0.35,  0.00, -0.10,  0.00,  0.15,  0.00],
    "LEFT":     [0.25, -0.15,  0.25, -0.30,  0.20,  0.10,  0.00],
    "RIGHT":    [-0.45, -0.15, -0.25, -0.30, -0.20, -0.10,  0.00],
    "FORWARD":  [0.00, -0.30,  0.00, -0.95,  0.00, -0.35, -0.15],
    "BACKWARD": [0.00,  0.25,  0.15, -0.50,  0.15,  0.20,  0.10],
}

JOINT_CLAMP_RAD = 1.55


def classify_hand_direction(sh, wr, is_left: bool) -> str:
    dx = (wr.x - sh.x) if is_left else (sh.x - wr.x)
    dy = sh.y - wr.y
    dz = getattr(sh, "z", 0.0) - getattr(wr, "z", 0.0)

    if abs(dz) > 0.22 and abs(dz) > abs(dx) and abs(dz) > abs(dy):
        return "FORWARD" if dz > 0 else "BACKWARD"
    if abs(dy) > 0.16 and abs(dy) >= abs(dx):
        return "UP" if dy > 0 else "DOWN"
    if abs(dx) > 0.16:
        return "LEFT" if dx > 0 else "RIGHT"
    return "IDLE"


class HandDirection7DOFBridge(Node):
    def __init__(self):
        super().__init__("hand_direction_mimic_7dof")
        self.left_ac = ActionClient(
            self, FollowJointTrajectory, "/left_joint_trajectory_controller/follow_joint_trajectory"
        )
        self.right_ac = ActionClient(
            self, FollowJointTrajectory, "/right_joint_trajectory_controller/follow_joint_trajectory"
        )
        self.last_sent = 0.0
        self.last_pair = (None, None)

    @staticmethod
    def _clamp_vec(q: list[float]) -> list[float]:
        return [max(-JOINT_CLAMP_RAD, min(JOINT_CLAMP_RAD, float(v))) for v in q]

    def send_directions(self, l_dir: str, r_dir: str):
        now = time.monotonic()
        if (l_dir, r_dir) == self.last_pair and (now - self.last_sent) < 1.2:
            return
        if (now - self.last_sent) < 0.45:
            return
        if not (self.left_ac.server_is_ready() and self.right_ac.server_is_ready()):
            return

        q_left = self._clamp_vec(DIR_POSES_LEFT_7DOF.get(l_dir, DIR_POSES_LEFT_7DOF["IDLE"]))
        q_right = self._clamp_vec(DIR_POSES_RIGHT_7DOF.get(r_dir, DIR_POSES_RIGHT_7DOF["IDLE"]))

        for ac, names, q in (
            (self.left_ac, LEFT_JOINTS, q_left),
            (self.right_ac, RIGHT_JOINTS, q_right),
        ):
            traj = JointTrajectory()
            traj.joint_names = names
            pt = JointTrajectoryPoint()
            pt.positions = q
            pt.time_from_start = Duration(sec=0, nanosec=500_000_000)
            traj.points = [pt]
            goal = FollowJointTrajectory.Goal()
            goal.trajectory = traj
            ac.send_goal_async(goal)

        self.last_sent = now
        self.last_pair = (l_dir, r_dir)


def main():
    rclpy.init()
    node = HandDirection7DOFBridge()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cap = cv2.VideoCapture(0)

    pose_det = None
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "pose"):
            pose_det = mp.solutions.pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6)
    except Exception:
        pose_det = None

    l_dir, r_dir = "IDLE", "IDLE"
    try:
        while rclpy.ok() and cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)

            if pose_det is not None:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = pose_det.process(rgb)
                if res.pose_landmarks:
                    lm = res.pose_landmarks.landmark
                    l_dir = classify_hand_direction(lm[11], lm[15], is_left=True)
                    r_dir = classify_hand_direction(lm[12], lm[16], is_left=False)
                    node.send_directions(l_dir, r_dir)

            msg = json.dumps({"left_dir": l_dir, "right_dir": r_dir, "pose": f"L:{l_dir} R:{r_dir}"})
            sock.sendto(msg.encode("utf-8"), ("127.0.0.1", 5005))

            cv2.putText(
                frame,
                f"7-DOF L:{l_dir} | R:{r_dir} (1/2/3/4/0 test, q quit)",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )
            cv2.imshow("7-DOF Hand Direction Camera", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if pose_det is None:
                keymap = {ord("1"): "UP", ord("2"): "LEFT", ord("3"): "FORWARD", ord("4"): "BACKWARD", ord("0"): "IDLE"}
                if key in keymap:
                    l_dir = r_dir = keymap[key]
                    node.send_directions(l_dir, r_dir)

            rclpy.spin_once(node, timeout_sec=0.01)
    finally:
        if pose_det is not None:
            pose_det.close()
        cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### avayo_direction_dashboard_7dof.py

File in this repository: [`snippets/openarm/avayo_direction_dashboard_7dof.py`](../snippets/openarm/avayo_direction_dashboard_7dof.py)

Program 14, 287 lines. [Go to the commands](#14-hand-direction-control-with-the-7-dof-dashboard)

```python
import json
import math
import socket
import sys
import threading
import time

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QPainter, QPalette
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import JointState

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]

JOINT_LABELS = {
    "joint1": "j1 shoulder roll",
    "joint2": "j2 shoulder pitch",
    "joint3": "j3 upper arm yaw",
    "joint4": "j4 elbow",
    "joint5": "j5 forearm roll",
    "joint6": "j6 wrist pitch",
    "joint7": "j7 wrist yaw",
}


class OrangeDot(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active = False
        self.setFixedSize(64, 34)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor("#f59e0b" if self.active else "#4b5563"))
        p.setPen(Qt.NoPen)
        p.drawEllipse(22, 7, 20, 20)


class ArmCard7DOF(QFrame):
    def __init__(self, title: str, joint_names: list[str]):
        super().__init__()
        self.joint_names = joint_names
        self.setStyleSheet(
            "QFrame { background: #1e232b; border: 1px solid #323946; border-radius: 6px; }"
            "QLabel { color: #e5e7eb; border: none; }"
        )
        root = QVBoxLayout(self)
        root.setSpacing(6)

        hdr = QLabel(title)
        hdr.setStyleSheet("font-weight: bold; color: #9ca3af;")
        root.addWidget(hdr)

        pad = QGridLayout()
        pad.setSpacing(4)
        self.tiles = {}
        for name in ("UP", "LEFT", "RIGHT", "DOWN", "FORWARD", "BACKWARD"):
            lbl = QLabel(name)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setMinimumHeight(32)
            self._set_tile_active(lbl, False)
            self.tiles[name] = lbl

        self.dot = OrangeDot()
        pad.addWidget(self.tiles["UP"], 0, 1)
        pad.addWidget(self.tiles["LEFT"], 1, 0)
        pad.addWidget(self.dot, 1, 1, alignment=Qt.AlignCenter)
        pad.addWidget(self.tiles["RIGHT"], 1, 2)
        pad.addWidget(self.tiles["DOWN"], 2, 1)
        pad.addWidget(self.tiles["FORWARD"], 3, 0)
        pad.addWidget(self.tiles["BACKWARD"], 3, 2)
        root.addLayout(pad)

        self.bars = {}
        self.deltas = {}
        for jname in joint_names:
            suffix = jname.split("_")[-1]
            label = JOINT_LABELS.get(suffix, suffix)
            row = QHBoxLayout()
            row.setSpacing(6)

            name_lbl = QLabel(label)
            name_lbl.setFixedWidth(135)

            bar = QProgressBar()
            bar.setRange(-120, 120)
            bar.setValue(0)
            bar.setFormat("%v°")
            bar.setAlignment(Qt.AlignCenter)
            bar.setStyleSheet(
                "QProgressBar { background: #2c3340; border-radius: 4px; height: 20px; color: #fff; }"
                "QProgressBar::chunk { background: #2596be; border-radius: 4px; }"
            )

            d_lbl = QLabel("Δ 0°")
            d_lbl.setFixedWidth(56)
            d_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            d_lbl.setStyleSheet("color: #9ca3af; font-size: 11px;")

            row.addWidget(name_lbl)
            row.addWidget(bar, 1)
            row.addWidget(d_lbl)
            root.addLayout(row)

            self.bars[jname] = bar
            self.deltas[jname] = d_lbl

    @staticmethod
    def _set_tile_active(lbl: QLabel, active: bool):
        if active:
            lbl.setStyleSheet(
                "background: #22c55e; color: #0b1117; font-weight: bold; border-radius: 4px;"
            )
        else:
            lbl.setStyleSheet(
                "background: #2b313c; color: #cbd5e1; font-weight: bold; border-radius: 4px;"
            )

    def set_direction(self, direction: str):
        direction = (direction or "IDLE").upper()
        for k, lbl in self.tiles.items():
            self._set_tile_active(lbl, k == direction)
        self.dot.active = direction != "IDLE"
        self.dot.update()

    def set_joints_deg(self, degs: dict, prev_degs: dict):
        for jname in self.joint_names:
            val = float(degs.get(jname, 0.0))
            prev = float(prev_degs.get(jname, val))
            delta = val - prev
            clamped = int(round(max(-120.0, min(120.0, val))))
            self.bars[jname].setValue(clamped)
            moved = abs(delta) >= 0.5
            self.deltas[jname].setText(f"Δ {delta:+.0f}°")
            self.deltas[jname].setStyleSheet(
                "color: #22c55e; font-weight: bold; font-size: 11px;"
                if moved
                else "color: #9ca3af; font-size: 11px;"
            )


class JointListener(Node):
    def __init__(self):
        super().__init__("avayo_direction_dashboard_7dof")
        self.latest_deg = {j: 0.0 for j in LEFT_JOINTS + RIGHT_JOINTS}
        self.prev_deg = dict(self.latest_deg)
        self.last_js_time = 0.0
        self.create_subscription(JointState, "/joint_states", self._cb, 10)

    def _cb(self, msg: JointState):
        changed = False
        for n, p in zip(msg.name, msg.position):
            if n in self.latest_deg and not math.isnan(p):
                deg = math.degrees(p)
                if abs(deg - self.latest_deg[n]) >= 0.5:
                    changed = True
                self.latest_deg[n] = deg
        if changed and self.last_js_time > 0.0:
            pass
        self.last_js_time = time.monotonic()


class DashboardWindow(QMainWindow):
    def __init__(self, ros_node: JointListener):
        super().__init__()
        self.ros_node = ros_node
        self.setWindowTitle("AVAYO OpenArm 2.0 (7-DOF) Direction Dashboard")
        self.resize(980, 660)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.setCentralWidget(scroll)

        central = QWidget()
        scroll.setWidget(central)
        layout = QVBoxLayout(central)

        cards = QHBoxLayout()
        self.left_card = ArmCard7DOF("LEFT ARM (7 DOF)", LEFT_JOINTS)
        self.right_card = ArmCard7DOF("RIGHT ARM (7 DOF)", RIGHT_JOINTS)
        cards.addWidget(self.left_card)
        cards.addWidget(self.right_card)
        layout.addLayout(cards)

        status_bar = QHBoxLayout()
        self.pose_lbl = QLabel("Pose: —")
        self.ros_lbl = QLabel("ROS: waiting for /joint_states | cam OFF")
        self.pose_lbl.setStyleSheet("background:#1e232b; padding:8px; border-radius:4px; color:#e5e7eb;")
        self.ros_lbl.setStyleSheet("background:#1e232b; padding:8px; border-radius:4px; color:#22c55e;")
        status_bar.addWidget(self.pose_lbl, 1)
        status_bar.addWidget(self.ros_lbl, 1)
        layout.addLayout(status_bar)

        self.cmd_state = {"left_dir": "IDLE", "right_dir": "IDLE", "pose": "—", "last_udp": 0.0}
        self._last_snapshot = dict(self.ros_node.latest_deg)
        self._last_snap_t = time.monotonic()

        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.bind(("127.0.0.1", 5005))
        self._sock.settimeout(0.05)
        threading.Thread(target=self._udp_loop, daemon=True).start()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(75)

    def _udp_loop(self):
        while True:
            try:
                data, _ = self._sock.recvfrom(2048)
                payload = json.loads(data.decode("utf-8"))
                self.cmd_state.update(payload)
                self.cmd_state["last_udp"] = time.monotonic()
            except socket.timeout:
                continue
            except Exception:
                continue

    def refresh(self):
        deg = dict(self.ros_node.latest_deg)
        now = time.monotonic()
        if (now - self._last_snap_t) > 0.6:
            prev = dict(self._last_snapshot)
            self._last_snapshot = dict(deg)
            self._last_snap_t = now
        else:
            prev = self._last_snapshot

        self.left_card.set_joints_deg(deg, prev)
        self.right_card.set_joints_deg(deg, prev)

        cam_ok = (now - self.cmd_state["last_udp"]) < 1.5
        l_dir = self.cmd_state["left_dir"] if cam_ok else "IDLE"
        r_dir = self.cmd_state["right_dir"] if cam_ok else "IDLE"
        self.left_card.set_direction(l_dir)
        self.right_card.set_direction(r_dir)

        pose_txt = self.cmd_state["pose"] if cam_ok else "—"
        self.pose_lbl.setText(f"Pose: {pose_txt}")
        js_ok = (now - self.ros_node.last_js_time) < 2.0
        self.ros_lbl.setText(f"ROS: {'joints OK' if js_ok else 'joints WAIT'} | cam {'OK' if cam_ok else 'OFF'}")


def main():
    rclpy.init()
    node = JointListener()
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    threading.Thread(target=lambda: executor.spin(), daemon=True).start()

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor("#14181f"))
    pal.setColor(QPalette.WindowText, QColor("#e5e7eb"))
    app.setPalette(pal)

    win = DashboardWindow(node)
    win.show()
    try:
        sys.exit(app.exec_())
    finally:
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### openarm_arm_sim.py

File in this repository: [`snippets/openarm/openarm_arm_sim.py`](../snippets/openarm/openarm_arm_sim.py)

Program 15, 214 lines. [Go to the commands](#15-arm-simulator-without-rviz)

```python
import argparse
import math
import threading
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
ALL_JOINTS = (
    ["openarm_left_finger_joint1"]
    + LEFT_JOINTS
    + ["openarm_right_finger_joint1"]
    + RIGHT_JOINTS
)


def _dur_to_sec(d: Duration) -> float:
    return float(d.sec) + float(d.nanosec) * 1e-9


class OpenArmSimNode(Node):
    def __init__(self, rate_hz: float = 50.0):
        super().__init__("openarm_arm_sim")
        self._lock = threading.Lock()
        self._positions = {name: 0.0 for name in ALL_JOINTS}
        self._velocities = {name: 0.0 for name in ALL_JOINTS}

        self._pub = self.create_publisher(JointState, "/joint_states", 10)

        ActionServer(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
            execute_callback=self._exec_left,
            goal_callback=self._goal_cb,
            cancel_callback=self._cancel_cb,
        )
        ActionServer(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
            execute_callback=self._exec_right,
            goal_callback=self._goal_cb,
            cancel_callback=self._cancel_cb,
        )

        self._timer = self.create_timer(1.0 / rate_hz, self._publish_state)
        self.get_logger().info("OpenArm 2.0 arm simulator started (publishing /joint_states + action servers).")

    def _goal_cb(self, goal_request):
        return GoalResponse.ACCEPT

    def _cancel_cb(self, goal_handle):
        return CancelResponse.ACCEPT

    def set_joint_positions(self, updates: dict[str, float]):
        with self._lock:
            for k, v in updates.items():
                if k in self._positions:
                    prev = self._positions[k]
                    self._positions[k] = float(v)
                    self._velocities[k] = (float(v) - prev) * 20.0

    def _publish_state(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "base_link"
        with self._lock:
            msg.name = list(ALL_JOINTS)
            msg.position = [self._positions[n] for n in ALL_JOINTS]
            msg.velocity = [self._velocities[n] for n in ALL_JOINTS]
            msg.effort = [0.0 for _ in ALL_JOINTS]
        self._pub.publish(msg)

    async def _exec_left(self, goal_handle):
        return await self._execute_trajectory(goal_handle, "left")

    async def _exec_right(self, goal_handle):
        return await self._execute_trajectory(goal_handle, "right")

    async def _execute_trajectory(self, goal_handle, arm_label: str):
        traj = goal_handle.request.trajectory
        joint_names = list(traj.joint_names)
        points = list(traj.points)

        if not points:
            goal_handle.succeed()
            res = FollowJointTrajectory.Result()
            res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
            return res

        with self._lock:
            start_pos = [self._positions.get(n, 0.0) for n in joint_names]

        prev_t = 0.0
        prev_pos = start_pos

        for pt in points:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                res = FollowJointTrajectory.Result()
                res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
                return res

            target_t = max(prev_t + 0.05, _dur_to_sec(pt.time_from_start))
            target_pos = list(pt.positions)
            duration = target_t - prev_t
            steps = max(1, int(duration * 50.0))

            for s in range(1, steps + 1):
                alpha = s / steps
                # Smooth cosine ease-in/out
                smooth = 0.5 - 0.5 * math.cos(math.pi * alpha)
                updates = {}
                for idx, jname in enumerate(joint_names):
                    if idx < len(target_pos):
                        p0 = prev_pos[idx]
                        p1 = target_pos[idx]
                        updates[jname] = p0 + (p1 - p0) * smooth
                self.set_joint_positions(updates)
                time.sleep(duration / steps)

            prev_t = target_t
            prev_pos = target_pos

        with self._lock:
            for n in joint_names:
                self._velocities[n] = 0.0

        goal_handle.succeed()
        res = FollowJointTrajectory.Result()
        res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
        self.get_logger().info(f"{arm_label} trajectory completed.")
        return res


def _demo_motion_loop(sim: OpenArmSimNode):
    time.sleep(1.5)
    poses = [
        # Bicep pose
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.0, -0.5, 0.0, 1.5, 0.0, 0.0, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([0.0, 0.5, 0.0, 1.5, 0.0, 0.0, 0.0], 1)},
            },
            2.0,
        ),
        # Wave 1
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.3, 0.2, 0.0, -0.8, 0.0, 0.8, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([-0.3, -0.2, 0.0, -0.8, 0.0, -0.8, 0.0], 1)},
            },
            2.0,
        ),
        # Wave 2
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.3, 0.2, 0.0, -0.8, 0.0, 0.0, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([-0.3, -0.2, 0.0, -0.8, 0.0, 0.0, 0.0], 1)},
            },
            1.5,
        ),
        # Zero
        ({n: 0.0 for n in LEFT_JOINTS + RIGHT_JOINTS}, 2.0),
    ]
    while rclpy.ok():
        for target, dur in poses:
            if not rclpy.ok():
                return
            with sim._lock:
                start = {k: sim._positions[k] for k in target}
            steps = max(1, int(dur * 50))
            for s in range(1, steps + 1):
                if not rclpy.ok():
                    return
                smooth = 0.5 - 0.5 * math.cos(math.pi * (s / steps))
                sim.set_joint_positions({k: start[k] + (v - start[k]) * smooth for k, v in target.items()})
                time.sleep(dur / steps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Continuously displace both arms in a demo loop")
    args = parser.parse_args()

    rclpy.init()
    node = OpenArmSimNode()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    if args.demo:
        threading.Thread(target=_demo_motion_loop, args=(node,), daemon=True).start()

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.remove_node(node)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
```
