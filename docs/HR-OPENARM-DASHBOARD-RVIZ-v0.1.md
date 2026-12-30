# OpenArm Dashboard and RViz

| Field | Value |
| --- | --- |
| Document ID | HR-OPENARM-DASHBOARD-RVIZ |
| Version | 0.1 |
| Status | Other document. Not part of the requirement set |
| Date | 2026-12-22 |
| Source | OpenArm Dashboard and RViz Commands (AVAYO) |
| Target | OpenArm 2.0 on Ubuntu, ROS 2 Jazzy, workspace `~/openarm2_ws` |

All commands, step by step. For OpenArm 2.0 on Ubuntu, 22 December 2026.

This guide has every command for the AVAYO dashboard and for RViz. The label above each command tells you which terminal to paste it in.

| Your situation | Go to |
| --- | --- |
| You restarted the laptop | Part 1. This is all you need on a normal day. |
| You are installing or updating the dashboard | Part 3 |
| Something does not work | Part 8 |
| You have a new, empty computer | Part 10 |

## Contents

- Part 1. Every day: start RViz and the dashboard
- Part 2. How to use the terminal
- Part 3. Install or update the dashboard
- Part 4. RViz commands
- Part 5. Dashboard commands
- Part 6. Check that everything is running
- Part 7. Move the arms with commands
- Part 8. Fix problems
- Part 9. Real arms (only when you are ready)
- Part 10. New computer: install everything from the start

## Part 1. Every day: start RViz and the dashboard

Do these steps in this order each time you turn on the laptop. Nothing needs to be installed again.

### Step 1. Start RViz

Press Ctrl+Alt+T to open the first terminal. Paste this and press Enter:

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

Wait until the robot appears. Leave this terminal open.

### Step 2. Start the dashboard

Press Ctrl+Alt+T again to open a second terminal. Paste this and press Enter:

**TERMINAL 2 (dashboard)**

```bash
source ~/openarm2_ws/install/setup.bash
cd ~/avayo_dashboard
bash run.sh
```

Leave this terminal open too.

### Step 3. Check and move

- Look at STATUS at the bottom right of the dashboard. It should say `ROS: joints OK | controllers OK` in green.
- Press **Demo J1–J7**. The arms in RViz should move one joint at a time.
- Press **Mimic me (camera)** and stand 1.5 to 2 m back, with your shoulders, elbows and hands in the picture. Move your arms slowly.
- Press **STOP** when you finish.

### Step 4. Close everything

- Press **STOP**, then close the dashboard window.
- Click in Terminal 1 and press Ctrl+C. RViz closes. Wait until you see a line ending in `$`.

## Part 2. How to use the terminal

| To do this | Press or type |
| --- | --- |
| Open a terminal | Ctrl+Alt+T |
| Open a second terminal | Ctrl+Alt+T again, or the small + button at the top left of the terminal window |
| Paste a command | Ctrl+Shift+V (not Ctrl+V) |
| Copy text from the terminal | Select it, then Ctrl+Shift+C |
| Run the command | Enter |
| Stop a running program | Ctrl+C |
| Use the last command again | Up arrow, then Enter |

- A line ending in `$` means the terminal is free. If there is no `$`, a program is still running there, so use another terminal.
- When Ubuntu asks for your password, nothing shows while you type. This is normal. Type it and press Enter.
- If you close a terminal, the program running in it stops.
- `~` means your home folder. `~/Downloads` is your Downloads folder.

## Part 3. Install or update the dashboard

Do this once, and again when the dashboard changes in the repository.

### Step 1. Get the repository

If the dashboard is open, close it. The dashboard is in the folder `snippets/openarm/avayo_dashboard_v3` of this repository. The first command downloads the repository, or updates it if you already have it:

**TERMINAL 2 (dashboard)**

```bash
git -C ~/hr-robot pull || git clone https://github.com/tintedrex/hr-robot.git ~/hr-robot
ls ~/hr-robot/snippets/openarm/avayo_dashboard_v3
```

You should see `dashboard.py` and `run.sh` in the list. If `git` is not found, run `sudo apt install -y git` first.

### Step 2. Copy it to your home folder

**TERMINAL 2 (dashboard)**

```bash
mkdir -p ~/avayo_dashboard
cp -r ~/hr-robot/snippets/openarm/avayo_dashboard_v3/. ~/avayo_dashboard/
```

This makes the folder `~/avayo_dashboard`. If you had an older version there, its files are replaced.

### Step 3. Test it without RViz

**TERMINAL 2 (dashboard)**

```bash
cd ~/avayo_dashboard
bash run.sh --sim
```

The first start needs internet, installs what is missing and may ask for your password. Wait until the window opens, then press **Demo J1–J7** and watch the bars move. The first time you press **Mimic me (camera)**, it also downloads the tracking model (about 14 MB). Close the window when you are done.

With `--sim`, STATUS says `SIMULATION (no ROS)` and RViz does not move. To move RViz, start the dashboard without `--sim`, as in Part 1.

## Part 4. RViz commands

### Start RViz with the simulated robot

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

This starts RViz, MoveIt and the simulated arm controllers together. The real arms are not used.

![RViz on your laptop, with the MotionPlanning panel on the left](images/openarm-dashboard-rviz/rviz.png)

### Move the arms inside RViz

- In the dashboard, press **STOP** first. RViz and the dashboard must not move the arms at the same time.
- In MotionPlanning, open the Planning tab.
- Under Planning Group, choose `left_arm`, `right_arm` or `both_arms`.
- Set where the arm should go. Drag the coloured rings and arrows at the hand, use the sliders in the Joints tab, or choose a Goal State such as `home` or `hands_up`.
- Press **Plan** to see the path, then **Execute**. **Plan & Execute** does both.

### Mouse controls

Left-click and drag to rotate, middle-click and drag to move, right-click and drag or use the wheel to zoom.

### Other ways to start

Each of these replaces the launch command above. Stop the running one with Ctrl+C first.

Without MoveIt. This is lighter, and the dashboard still works with it:

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bringup openarm.bimanual.launch.py
```

Only look at the robot model, with a slider for each joint. The dashboard does not work with this one:

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_description display_openarm.launch.py arm_type:=v2.0
```

Without the RViz window. Only the controllers run:

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py use_rviz:=false
```

List every launch option:

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py --show-args
```

## Part 5. Dashboard commands

| Command (first run `cd ~/avayo_dashboard`) | What it does |
| --- | --- |
| `bash run.sh` | Moves the robot in RViz. Start RViz first. |
| `bash run.sh --sim` | Runs alone, with no RViz and no ROS |
| `bash run.sh --camera 2` | Uses another camera. Try 1, 2 or 3. |
| `bash run.sh --mic-spacing 0.065` | Sets the distance between your two microphones in metres, for a correct voice angle |
| `bash run.sh --namespace leader` | Use only if you started the robot with `arm_prefix:=leader` |
| `bash run.sh --help` | Shows all options |

You can combine options, for example `bash run.sh --sim --camera 2`.

![The dashboard while it follows a person. This picture uses a test photo.](images/openarm-dashboard-rviz/dashboard.png)

### Buttons

| Button | What it does |
| --- | --- |
| Both arms / Left arm / Right arm | Chooses which arms move |
| Mimic me (camera) | The robot follows your arms and hands. Press again to stop. |
| Demo J1–J7 | Moves each joint in turn, then the gripper |
| STOP, Esc or Space | Stops the movement. The arms hold their position. |
| Up, Down, Left, Right, Forward, Backward, Side, Reach | Moves to that ready-made pose |
| Open gripper / Close gripper | Moves only the gripper |
| Mirror image | The robot moves like your reflection |
| Speed | 10 % to 100 %. It starts at 25 % with ROS and 60 % with `--sim`. |

### What moves each joint

| Joint | Robot | What you do | Range (right arm) |
| --- | --- | --- | --- |
| J1 | shoulder pitch | raise your arm forward or back | -80° to 200° |
| J2 | shoulder roll | raise your arm to the side | -10° to 190° |
| J3 | upper arm yaw | bend your elbow and swing your forearm in or out | -90° to 90° |
| J4 | elbow | bend your elbow | 0° to 140° |
| J5 | forearm roll | turn your palm up or down | -90° to 90° |
| J6 | wrist side bend | tilt your hand towards your thumb or little finger | -45° to 45° |
| J7 | wrist flex | bend your hand towards the palm or the back | -90° to 90° |
| Gripper | open / close | open your hand to open it. Make a fist, or pinch thumb and index finger, to close it. | 0 % to 100 % |

On the left arm, J1 is -200° to 80° and J2 is -190° to 10°.

The text under the camera should say `following 16 of 16`. In the table beside it, green means the joint follows you. Grey means it holds still because the camera cannot see that part. The orange line tells you what is missing.

## Part 6. Check that everything is running

Open a third terminal with Ctrl+Alt+T while RViz is running. Paste this first:

**TERMINAL 3 (extra, for checks)**

```bash
source ~/openarm2_ws/install/setup.bash
```

Then use any of these, one at a time:

Are the controllers running? All five should say `active`.

**TERMINAL 3 (extra, for checks)**

```bash
ros2 control list_controllers
```

Show the joint angles once. The values are in radians.

**TERMINAL 3 (extra, for checks)**

```bash
ros2 topic echo --once /joint_states
```

Show the joint angles live. Press Ctrl+C to stop.

**TERMINAL 3 (extra, for checks)**

```bash
ros2 topic echo /joint_states
```

How often do the angles arrive? About 100 per second is normal. Press Ctrl+C to stop.

**TERMINAL 3 (extra, for checks)**

```bash
ros2 topic hz /joint_states
```

List the running programs (nodes), topics and actions:

**TERMINAL 3 (extra, for checks)**

```bash
ros2 node list
ros2 topic list
ros2 action list
```

Is the dashboard connected? "Publisher count" should be 1 or more while the dashboard is open.

**TERMINAL 3 (extra, for checks)**

```bash
ros2 topic info /left_joint_trajectory_controller/joint_trajectory
```

Which ROS 2 version is this?

**TERMINAL 3 (extra, for checks)**

```bash
echo $ROS_DISTRO
```

## Part 7. Move the arms with commands

Use these with the simulated robot only. They do not check for collisions. Press **STOP** in the dashboard first.

Run this once in Terminal 3, then paste one command at a time. Each command is one long line, so copy all of it.

**TERMINAL 3 (extra, for checks)**

```bash
source ~/openarm2_ws/install/setup.bash
```

Angles are in radians: 0.15 is about 9°, 0.785 is 45° and 1.57 is 90°. The seven numbers after `positions` are J1 to J7. To make your own move, change them and stay inside the ranges in Part 5.

Left arm, all 7 joints a little:

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /left_joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_left_joint1, openarm_left_joint2, openarm_left_joint3, openarm_left_joint4, openarm_left_joint5, openarm_left_joint6, openarm_left_joint7], points: [{positions: [0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15], time_from_start: {sec: 3}}]}}"
```

Left arm back to zero:

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /left_joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_left_joint1, openarm_left_joint2, openarm_left_joint3, openarm_left_joint4, openarm_left_joint5, openarm_left_joint6, openarm_left_joint7], points: [{positions: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], time_from_start: {sec: 3}}]}}"
```

Right arm, all 7 joints a little:

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /right_joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_right_joint1, openarm_right_joint2, openarm_right_joint3, openarm_right_joint4, openarm_right_joint5, openarm_right_joint6, openarm_right_joint7], points: [{positions: [0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15], time_from_start: {sec: 3}}]}}"
```

Right arm back to zero:

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /right_joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_right_joint1, openarm_right_joint2, openarm_right_joint3, openarm_right_joint4, openarm_right_joint5, openarm_right_joint6, openarm_right_joint7], points: [{positions: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], time_from_start: {sec: 3}}]}}"
```

Open the left gripper (for closed, change 0.785 to 0.0):

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /left_gripper_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_left_finger_joint1], points: [{positions: [0.785], time_from_start: {sec: 2}}]}}"
```

Open the right gripper (for closed, change -0.785 to 0.0):

**TERMINAL 3 (extra, for checks)**

```bash
ros2 action send_goal /right_gripper_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: [openarm_right_finger_joint1], points: [{positions: [-0.785], time_from_start: {sec: 2}}]}}"
```

Each one should end with `Goal finished with status: SUCCEEDED`.

## Part 8. Fix problems

| What you see | What to do |
| --- | --- |
| No such file or directory | The dashboard folder is not there. Do Part 3 again. |
| `ros2: command not found` or `Package ... not found` | Run `source ~/openarm2_ws/install/setup.bash` in that terminal, then try again. |
| STATUS: SIMULATION (no ROS) | You used `--sim`. Close the dashboard and run `bash run.sh`. |
| STATUS: no joint_states | RViz is not running yet. Start it in Terminal 1 and wait for the robot. |
| STATUS: no controller | Run `ros2 control list_controllers` (Part 6). If they are not all active, restart RViz. |
| Overrun detected in Terminal 1 | The laptop paused for a moment. This is fine in simulation. |
| Many INFO lines in Terminal 2 | These are normal messages from the camera tracking, not errors. |
| A joint stays grey | Move back until your elbow, wrist and hand are in the picture, in good light. |
| A fist does not close the gripper to 0 % | See "Adjust the fist" below. |

### The camera does not open

Close other programs that use the camera, such as a video call. Then list your cameras:

**TERMINAL 2 (dashboard)**

```bash
ls /dev/video*
```

If you see `/dev/video2`, for example, try that number:

**TERMINAL 2 (dashboard)**

```bash
cd ~/avayo_dashboard
bash run.sh --camera 2
```

### RViz or the controllers are stuck

Close the dashboard and press Ctrl+C in Terminal 1. If RViz still will not start properly, this closes anything left over. Use it only with the simulated robot:

**TERMINAL 1 (RViz)**

```bash
pkill -f ros2_control_node
pkill -f move_group
pkill -f robot_state_publisher
pkill -f rviz2
source ~/openarm2_ws/install/setup.bash
ros2 daemon stop
```

Then start RViz again as in Part 1.

### The dashboard installation is broken

This removes only the dashboard's installed packages, then installs them again. It needs internet:

**TERMINAL 2 (dashboard)**

```bash
rm -rf ~/.avayo_dashboard_venv
cd ~/avayo_dashboard
bash run.sh
```

### Adjust the fist

Open the file, find `FIST_CLOSED, FIST_OPEN = 1.10, 1.50`, and raise 1.10 a little, for example to 1.20. Save with Ctrl+S and start the dashboard again.

**TERMINAL 2 (dashboard)**

```bash
gnome-text-editor ~/avayo_dashboard/openarm_kinematics.py
```

## Part 9. Real arms (only when you are ready)

The dashboard has not been tested on real arms. Real arms can injure people. Do this only with someone who knows the robot, after the full OpenArm setup guide ([docs.openarm.dev](https://docs.openarm.dev)), including the motor zero positions.

- Keep one hand on the emergency stop or power switch. Keep people and objects away from the arms.
- **STOP** in the dashboard is only a software stop. It does not cut the power.
- Support the arms before you close Terminal 1 or cut the power. The motors stop holding them and the arms can fall.

### Step 1. Install the CAN tools (once)

**TERMINAL 1 (RViz)**

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:openarm/main
sudo apt update
sudo apt install -y can-utils iproute2 libopenarm-can-dev openarm-can-utils
```

### Step 2. Check that the hardware package is built (once)

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 pkg prefix openarm_hardware
```

If it says "Package not found", build it:

**TERMINAL 1 (RViz)**

```bash
source /opt/ros/$(ls /opt/ros | head -1)/setup.bash
cd ~/openarm2_ws
colcon build
```

### Step 3. Turn on the CAN connection (after every restart)

**TERMINAL 1 (RViz)**

```bash
ip link show
openarm-can-cli -i can0 can_configure
openarm-can-cli -i can1 can_configure
```

`ip link show` should list `can0` (right arm) and `can1` (left arm).

### Step 4. Start with the real arms

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=false right_can_interface:=can0 left_can_interface:=can1
```

### Step 5. Start the dashboard

**TERMINAL 2 (dashboard)**

```bash
source ~/openarm2_ws/install/setup.bash
cd ~/avayo_dashboard
bash run.sh
```

Choose one arm, set Speed to 10 %, and run **Demo J1–J7** before **Mimic me**. Do not use Plan & Execute in RViz at the same time.

## Part 10. New computer: install everything from the start

Your laptop already has all of this, so skip this part. Use it only for a new, empty computer with Ubuntu 24.04. It installs ROS 2 Jazzy. OpenArm says its Jazzy support is still being worked on.

Use one terminal for all these steps.

### Step 1. Add the ROS 2 software source

**ANY TERMINAL**

```bash
sudo apt update
sudo apt install -y software-properties-common curl git
sudo add-apt-repository -y universe
export ROS_APT_SOURCE_VERSION=$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo ${UBUNTU_CODENAME})_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
```

### Step 2. Install ROS 2 Jazzy and the tools

**ANY TERMINAL**

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y ros-jazzy-desktop ros-dev-tools ros-jazzy-ros2controlcli
source /opt/ros/jazzy/setup.bash
```

### Step 3. Download the OpenArm packages

**ANY TERMINAL**

```bash
mkdir -p ~/openarm2_ws/src
cd ~/openarm2_ws/src
git clone https://github.com/enactic/openarm_description.git
git clone https://github.com/enactic/openarm_ros2.git
```

### Step 4. Install what they need, including MoveIt

**ANY TERMINAL**

```bash
sudo rosdep init
rosdep update
cd ~/openarm2_ws
rosdep install --from-paths src --ignore-src -r -y --skip-keys openarm_can
```

If `sudo rosdep init` says the file already exists, continue with the next line.

### Step 5. Build

**ANY TERMINAL**

```bash
cd ~/openarm2_ws
colcon build --packages-ignore openarm_hardware
```

This builds the simulated robot only. For real arms, do Part 9 as well.

### Step 6. Start RViz, then install the dashboard

**TERMINAL 1 (RViz)**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

When the robot appears, do Part 3, then Part 1.

### Keep your own changes

Your laptop has a `both_arms` planning group that is not in the standard OpenArm download. To keep it, make a copy of your source files on the old laptop:

**ANY TERMINAL**

```bash
tar -czf ~/openarm2_src_backup.tar.gz -C ~/openarm2_ws src
```

Copy `openarm2_src_backup.tar.gz` to the home folder of the new computer. There, use this instead of Step 3:

**ANY TERMINAL**

```bash
mkdir -p ~/openarm2_ws
tar -xzf ~/openarm2_src_backup.tar.gz -C ~/openarm2_ws
```

### Official guides

- [OpenArm documentation](https://docs.openarm.dev)
- [ROS 2 Jazzy installation](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)
- [OpenArm ROS 2 packages](https://github.com/enactic/openarm_ros2)
