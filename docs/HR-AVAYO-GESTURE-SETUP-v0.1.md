# AVAYO OpenArm 2.0 gesture control: setup and run commands

| Field | Value |
| --- | --- |
| Document ID | HR-AVAYO-GESTURE-SETUP |
| Version | 0.1 |
| Status | Other document. Not part of the requirement set |
| Date | 2026-12-21 |
| Source | AVAYO OpenArm 2.0 gesture control setup and run commands (Janeman) |
| Target | ROS 2 Jazzy on Ubuntu 24.04, workspace `~/avayo_ws` |

## Overview

The laptop camera tracks your arms and the OpenArm 2.0 arms in MoveIt 2 copy them, while the dashboard shows arm direction and voice direction. Everything runs on ROS 2 Jazzy (Ubuntu 24.04) in the workspace `~/avayo_ws`, with simulated (mock) hardware until the real arms are connected.

| Package | Source | What it does |
| --- | --- | --- |
| `openarm_description` | [enactic/openarm_description](https://github.com/enactic/openarm_description) | OpenArm 2.0 robot model (URDF, meshes) |
| `openarm_ros2` | [enactic/openarm_ros2](https://github.com/enactic/openarm_ros2) | `ros2_control` controllers, MoveIt 2 config, bringup |
| `zed_description` | apt (Stereolabs) | ZED body-camera model the OpenArm model needs |
| `avayo_dashboard` | our package | camera tracking, OpenArm bridge, voice direction, dashboard |

MoveIt plan-and-execute takes 0.1–1 s per motion, too slow to follow a person live. So `openarm_moveit_bridge` streams small steps to the trajectory controllers 20 times a second, and uses MoveIt only to check every target for collisions.

![Your arm angles reach OpenArm only after MoveIt clears them. System flow: camera to OpenArm, voice to dashboard.](images/avayo-gesture/system-flow.png)

A pose that MoveIt finds unsafe is never sent to the controllers; the arm holds its last safe pose.

## 1. Install the system packages (once)

These install MoveIt 2, `ros2_control`, the ZED camera model and the camera-tracking library.

```bash
sudo apt update
sudo apt install -y ros-jazzy-moveit ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-zed-description python3-rosdep python3-vcstool
sudo apt install -y libportaudio2 python3-numpy python3-pyqt5
pip3 install sounddevice mediapipe "numpy<2" --break-system-packages
```

Check the camera libraries:

```bash
python3 -c "import mediapipe, cv2, numpy; print('OK', mediapipe.__version__, numpy.__version__)"
```

- `--break-system-packages` is needed on Ubuntu 24.04 to install with pip.
- `"numpy<2"` keeps numpy at version 1, which ROS 2 Jazzy is built with.
- If apt cannot find `ros-jazzy-zed-description`, clone https://github.com/stereolabs/zed-ros2-description.git into `~/avayo_ws/src` instead.

Load ROS 2 in every new terminal (Jazzy only, no Humble line):

```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
sed -i '/opt\/ros\/humble/d' ~/.bashrc
```

## 2. Put the packages in the workspace (once)

The three source packages live in `~/avayo_ws/src`.

```bash
mkdir -p ~/avayo_ws/src
cd ~/avayo_ws/src
git clone https://github.com/enactic/openarm_description.git
git clone https://github.com/enactic/openarm_ros2.git
```

If `openarm_description` already exists, update it instead (only when `git status` shows no changed files):

```bash
cd ~/avayo_ws/src/openarm_description && git status && git pull
```

Install `avayo_dashboard` with the installer script (no download needed): open the [AVAYO package installer page](https://claude.ai/artifact/TvVkhNnmjNzvvsxv2oDk37), click **Copy install script**, then:

```bash
gnome-text-editor ~/install_avayo.sh   # paste with Ctrl+V, save with Ctrl+S
tail -3 ~/install_avayo.sh             # last line must be the ls command
bash ~/install_avayo.sh
```

The last command must print `dashboard.launch.py openarm_moveit_mimic.launch.py`.

Install the remaining ROS dependencies:

```bash
cd ~/avayo_ws
rosdep install --from-paths src --ignore-src -r -y --skip-keys "ros_gz"
```

## 3. Build

Build everything except the real-motor driver, which needs the CAN library (section 8):

```bash
cd ~/avayo_ws
colcon build --symlink-install --packages-ignore openarm_hardware --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
```

After changing or replacing only `avayo_dashboard`, rebuild just that package:

```bash
cd ~/avayo_ws
rm -rf build/avayo_dashboard install/avayo_dashboard
colcon build --symlink-install --packages-select avayo_dashboard
source install/setup.bash
```

- `--symlink-install` lets edited Python files take effect without rebuilding, but new files still need a rebuild.
- `-DBUILD_TESTING=OFF` skips OpenArm’s own test tools.
- `source install/setup.bash` is needed in every new terminal.

## 4. Test OpenArm and MoveIt on their own

This checks the OpenArm model, the controllers and MoveIt before the camera is added.

```bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

MoveIt RViz shows both OpenArm 2.0 arms hanging down from the column. Drag the arrows at a wrist a little and click **Plan & Execute**: the arm moves slowly to the target. Change **Planning Group** to `right_arm` for the other arm.

In a second terminal, check the controllers:

```bash
source ~/avayo_ws/install/setup.bash
ros2 control list_controllers
```

All five must say `active`: `joint_state_broadcaster`, `left_joint_trajectory_controller`, `right_joint_trajectory_controller`, `left_gripper_controller`, `right_gripper_controller`.

Stop the demo with Ctrl+C before section 5. The gesture launch starts its own copy, and two copies fight over the controllers.

In RViz, **Views → Zero** resets a camera that is too close; scroll to zoom.

## 5. Run gesture control

One command starts OpenArm + MoveIt, the camera tracking, the bridge, voice direction and the dashboard.

```bash
source ~/avayo_ws/install/setup.bash
ros2 launch avayo_dashboard openarm_moveit_mimic.launch.py
```

After about 15 seconds the terminal shows these lines, and no `Failed to configure controller`:

```text
OpenArm bridge ready | mode=mimic | max speed 1.0 rad/s | collision check ON
Got the robot state, ready to move.
Pose mimic ready | camera 0 | COPY mode.
```

Three windows open: MoveIt RViz, **AVAYO - camera** (find it with Alt+Tab) and the **AVAYO** dashboard with “Robot: OpenArm 2.0 (7-DOF)” at the top right.

How to use it:

1. Stand 1.5–2 m from the laptop, with your head, elbows and both hands in the camera picture.
2. Check the camera window: each arm needs green lines from shoulder to elbow to wrist. An arm the camera cannot see is held still on purpose.
3. Move slowly: the arms move at most 1 rad/s (57° per second).
4. **COPY** mode: your right arm drives the robot’s right arm. Press `m` in the camera window to switch to **MIRROR**, `q` to close the window.
5. A pose where the arms would hit each other or the body is refused by MoveIt: the terminal shows `this pose would collide - holding`.
6. Dashboard **Stop / Demo** pauses following so MoveIt Plan & Execute can be used; **Mimic me (camera)** resumes.

| Your hand | OpenArm arm | Dashboard tile |
| --- | --- | --- |
| Up over your head | arm up | UP |
| Straight down | arm down | DOWN |
| Out to your side | arm out to that side | LEFT or RIGHT |
| Pointing at the camera | arm forward | FORWARD |
| Behind you | arm back (hard for one camera to see) | BACKWARD |
| Elbow bent, hand sideways | bends and twists the same way | follows the hand |

Optional launch settings:

| Setting | Default | Example |
| --- | --- | --- |
| `max_joint_speed` (rad/s) | 1.0 | `max_joint_speed:=2.0` (simulation only) |
| `camera_index` | 0 | `camera_index:=2` |
| `mirror` | false | `mirror:=true` |
| `simulate_voice` | false | `simulate_voice:=true` |
| `use_fake_hardware` | true | `false` = real arms (section 8) |

Voice direction with the laptop’s 2 microphones covers −90° to +90° only; front and back cannot be told apart. Full 360° needs a mic array such as the ReSpeaker 4-mic (`mic_array:=respeaker_4mic`).

## 6. Clean restart

Run this whenever something behaves strangely, or before starting again, so no old copy is left running:

```bash
pkill -f rviz2; pkill -f move_group; pkill -f ros2_control_node; pkill -f robot_state_publisher; pkill -f avayo_dashboard
ros2 daemon stop
ros2 node list
```

`ros2 node list` must print nothing. Then close the other terminals and start section 5 again in one fresh terminal.

A “System program problem detected” popup after an RViz crash is harmless: click **Cancel**.

## 7. Troubleshooting

Every row below is an error met during setup, with the fix that worked.

| Error or symptom | Cause | Fix |
| --- | --- | --- |
| `package 'zed_description' not found` | The OpenArm 2.0 model includes the ZED body camera | `sudo apt install -y ros-jazzy-zed-description` |
| `Could not find ... "OpenArmCAN"` while building `openarm_hardware` | The CAN library for real motors is not installed | Build with `--packages-ignore openarm_hardware`, or install the CAN library (section 8) |
| `file 'openarm_moveit_mimic.launch.py' was not found` | Old `avayo_dashboard` in the workspace | Run the installer script (section 2), then rebuild `avayo_dashboard` (section 3) |
| `No module named 'mediapipe'` | Camera tracking library missing | `pip3 install mediapipe "numpy<2" --break-system-packages` |
| Camera window never opens | `pose_mimic_node` crashed | Run `ros2 run avayo_dashboard pose_mimic_node` alone and read its error |
| `Failed to configure controller`, `Publisher already registered for node name: 'rviz2'`, RViz exit code -11 | Two copies of OpenArm running | Clean restart (section 6) |
| One arm moves, the other stays DOWN at 0° | Camera cannot see that arm | Step back to 1.5–2 m, both hands in the picture, light from the front |
| `Waiting for MoveIt /check_state_validity` | `move_group` still starting | Wait about 10 seconds |
| `this pose would collide - holding` | MoveIt protecting the arms | Move your arms apart |
| Arms do not follow after using Plan & Execute | Bridge paused | Click **Mimic me (camera)** in the dashboard |
| `Cannot open camera 0` | Another app uses the camera, or wrong number | Close the other app; try `camera_index:=2` (`ls /dev/video*` lists cameras) |
| `/opt/ros/humble/setup.bash: No such file` | Old Humble line in `~/.bashrc` | `sed -i '/opt\/ros\/humble/d' ~/.bashrc` |
| `gedit` not found | Ubuntu 24.04 uses Text Editor | `gnome-text-editor <file>` or `nano <file>` |
| Files from the chat do not reach `~/Downloads` | Download not completed in the browser | Use the installer page and script (section 2) |
| RViz arm looks transparent or tangled | MoveIt draws goal and start copies over the arm | MotionPlanning → untick Query Start State and Loop Animation |

## 8. Next: the real OpenArm arms (not yet tested)

The real arms need the OpenArm CAN library, the motor driver build, and the CAN ports up. Do this only after section 5 works perfectly in simulation.

Install the CAN library from OpenArm’s PPA ([OpenArm CAN setup guide](https://otegami.github.io/openarm/software/setup/can-setup)):

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:openarm/main
sudo apt update
sudo apt install -y can-utils iproute2 libopenarm-can-dev openarm-can-utils
```

Build with the motor driver included:

```bash
cd ~/avayo_ws
colcon build --symlink-install --cmake-args -DBUILD_TESTING=OFF
source install/setup.bash
```

Bring up the CAN ports (`can0` = right arm, `can1` = left arm, OpenArm’s defaults), CAN FD at 5 Mbit/s:

```bash
openarm-can-configure-socketcan can0 -fd -b 1000000 -d 5000000
openarm-can-configure-socketcan can1 -fd -b 1000000 -d 5000000
ip link show can0
ip link show can1
```

Start slowly on the real arms:

```bash
ros2 launch avayo_dashboard openarm_moveit_mimic.launch.py use_fake_hardware:=false max_joint_speed:=0.3
```

Safety for the first real test:

- Keep a hand on the power switch or emergency stop.
- Keep people out of the arms’ reach.
- Stand still in front of the camera before the arms start.
- Keep `max_joint_speed` at 0.3 rad/s until tracking is proven stable.
