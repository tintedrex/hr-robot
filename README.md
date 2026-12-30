# hr-robot

Humanoid Robot (HR) software workspace — ROS 2 **Jazzy** (Ubuntu 24.04) with MoveIt 2 and RViz. Phase 1 tests the head and two RobStride 01 neck motors on a Jetson Orin Nano Super, and runs two OpenArm 2.0 arms with their hands on a Jetson AGX Thor. In Phase 2 the Thor replaces the Nano: it runs the head, the arms and the new lower body.

## Quick start: AVAYO robot in simulation

On a computer with Ubuntu 24.04, open a terminal and run:

```bash
sudo apt install -y git
git clone https://github.com/tintedrex/hr-robot.git ~/hr-robot
bash ~/hr-robot/setup.sh
```

This installs ROS 2 Jazzy, MoveIt 2, RViz and the camera and voice libraries, and sets up the AVAYO robot in `~/avayo_ws`, the OpenArm 2.0 simulation in `~/openarm2_ws` and the camera dashboard in `~/avayo_dashboard`. It needs internet and asks for your password. Then start the robot:

```bash
source ~/avayo_ws/install/setup.bash
ros2 launch avayo_dashboard torso_mimic.launch.py
```

The robot opens in RViz and copies your arms through the webcam. Its motors are simulated. Without a camera and microphone, add `mimic:=false assistant:=false simulate_voice:=true`.

To use the OpenArm programs instead, stop the robot above with Ctrl+C and start the OpenArm simulation in terminal 1:

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

When the robot appears, run a program in terminal 2, for example:

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/bicep_pose_both_arms.py
```

The commands for all 16 programs are in [the programs guide](docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md).

To install only some parts, or by hand, use the [install manual](#install-manual-fresh-ubuntu-2404-task-by-task).

If you already have ROS 2 Jazzy and all the libraries, you can run only `bash ~/hr-robot/scripts/avayo_all_in_one.sh`. It installs or updates the AVAYO robot packages. Older copies of them are moved to `~/avayo_backup`.

## Install manual: fresh Ubuntu 24.04, task by task

`setup.sh` from the quick start does tasks 1 to 5 for you. Use this manual to install only what you need, or to see what each part is. If you already ran `setup.sh`, skip the **Install** steps and use only the **Run** steps.

| Task | What you get | Do first |
| --- | --- | --- |
| [0. Get this repository](#task-0-get-this-repository) | The code in `~/hr-robot` | |
| [1. ROS 2 Jazzy and MoveIt 2](#task-1-ros-2-jazzy-and-moveit-2) | The base for everything, with RViz | 0 |
| [2. AVAYO robot](#task-2-avayo-robot) | Torso, head and two arms that copy you | 1 |
| [3. OpenArm 2.0 simulation](#task-3-openarm-20-simulation) | Two OpenArm arms in RViz with MoveIt | 1 |
| [4. OpenArm programs](#task-4-openarm-programs) | Pick and place, waves, dashboards, webcam control | 3. For programs 4 to 8 also 5 |
| [5. Camera and voice dashboard](#task-5-camera-and-voice-dashboard) | The AVAYO dashboard v3 window | 1 |
| [6. Spoken answers](#task-6-spoken-answers) | The AVAYO robot answers free questions | 2 |
| [7. Robot software in `src/`](#task-7-robot-software-in-src) | The HR packages for development | 1 |

Before you start:

- You need Ubuntu **24.04**, an internet connection, and a user who can use `sudo`. Check the version with `lsb_release -a`.
- Open a terminal with **Ctrl+Alt+T** and paste with **Ctrl+Shift+V**. Ubuntu shows nothing while you type your password.
- Everything here is **simulation only**. Do not use these programs on real arms.
- Run only one robot at a time: the AVAYO robot (task 2) or the OpenArm simulation (task 3). Stop the other one with **Ctrl+C**.

### Task 0. Get this repository

```bash
sudo apt update
sudo apt install -y git
git clone https://github.com/tintedrex/hr-robot.git ~/hr-robot
```

### Task 1. ROS 2 Jazzy and MoveIt 2

**Install.** First add the ROS 2 package source ([official steps](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)):

<!-- install -->
```bash
sudo apt update
sudo apt install -y curl software-properties-common
sudo add-apt-repository -y universe
URL=https://github.com/ros-infrastructure/ros-apt-source/releases
VERSION=$(curl -fsSL -o /dev/null -w '%{url_effective}' $URL/latest | awk -F/ '{print $NF}')
curl -fL -o /tmp/ros2-apt-source.deb "$URL/download/$VERSION/ros2-apt-source_$VERSION.noble_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
```

Then install ROS 2, MoveIt 2 and the build tools:

<!-- install -->
```bash
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-jazzy-moveit ros-jazzy-ros2-control \
  ros-jazzy-ros2-controllers ros-jazzy-ros2controlcli ros-jazzy-xacro \
  python3-colcon-common-extensions python3-rosdep python3-pip python3-venv
```

**Check.** RViz opens with an empty scene:

```bash
source /opt/ros/jazzy/setup.bash
rviz2
```

### Task 2. AVAYO robot

**Install:**

<!-- install -->
```bash
sudo apt install -y ros-jazzy-joint-state-publisher-gui python3-pyqt5 libportaudio2 espeak-ng
python3 -m pip install --user --break-system-packages "numpy<2" mediapipe sounddevice vosk faster-whisper
bash ~/hr-robot/scripts/avayo_all_in_one.sh
```

The last lines must say `NEW ROBOT INSTALLED`.

**Run:**

```bash
source ~/avayo_ws/install/setup.bash
ros2 launch avayo_dashboard torso_mimic.launch.py
```

RViz and the AVAYO dashboard open, and the robot copies your arms through the webcam. The first start needs internet to download the camera and voice models. Without a camera and microphone, add `mimic:=false assistant:=false simulate_voice:=true`.

### Task 3. OpenArm 2.0 simulation

**Install:**

<!-- install -->
```bash
sudo apt install -y git ros-jazzy-zed-description ros-jazzy-joint-state-publisher-gui
mkdir -p ~/openarm2_ws/src
cd ~/openarm2_ws/src
git clone https://github.com/enactic/openarm_description.git
git clone https://github.com/enactic/openarm_ros2.git
cp -r ~/hr-robot/snippets/openarm/avayo_pick_place .
cd ~/openarm2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-ignore openarm_hardware --cmake-args -DBUILD_TESTING=OFF
```

`openarm_hardware` is only for real motors, so it is left out.

**Run:**

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true
```

RViz shows the two arms. More RViz commands are in [the dashboard and RViz guide](docs/HR-OPENARM-DASHBOARD-RVIZ-v0.1.md).

### Task 4. OpenArm programs

**Install:**

<!-- install -->
```bash
sudo apt install -y python3-tk python3-pyqt5 python3-opencv
```

**Run.** Terminal 1: start the OpenArm simulation from task 3 and keep it open. Wait until the arms are in RViz, then 20 more seconds. Terminal 2: run **one** of the programs, for example:

```bash
source ~/openarm2_ws/install/setup.bash
python3 ~/hr-robot/snippets/openarm/bicep_pose_both_arms.py
```

| To do this | Last line in terminal 2 |
| --- | --- |
| Pick and place, one run | `ros2 run avayo_pick_place pick_place` |
| Pick and place when you type `pick` | `python3 ~/hr-robot/snippets/openarm/avayo_pick_loop.py` |
| Both arms wave | `python3 ~/hr-robot/snippets/openarm/both_arms_at_once.py` |
| Move joints with sliders | `python3 ~/hr-robot/snippets/openarm/openarm_dashboard.py` |
| Pick with your hand in front of the webcam (needs task 5) | `python3 ~/hr-robot/snippets/openarm/avayo_mimic_pick.py` |

All 16 programs, their keys and their problems are in [the programs guide](docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md).

### Task 5. Camera and voice dashboard

**Install:**

<!-- install -->
```bash
sudo apt install -y python3-pyqt5 python3-venv libportaudio2
mkdir -p ~/avayo_dashboard
cp -r ~/hr-robot/snippets/openarm/avayo_dashboard_v3/. ~/avayo_dashboard/
/usr/bin/python3 -m venv --system-site-packages ~/.avayo_dashboard_venv
~/.avayo_dashboard_venv/bin/pip install -r ~/avayo_dashboard/requirements.txt
touch ~/.avayo_dashboard_venv/ready
```

**Run** without a robot, to try it:

```bash
cd ~/avayo_dashboard
bash run.sh --sim
```

**Run** with the arms in RViz: start the OpenArm simulation from task 3 in terminal 1. Then in terminal 2:

```bash
source ~/openarm2_ws/install/setup.bash
cd ~/avayo_dashboard
bash run.sh
```

STATUS must say `ROS: joints OK | controllers OK`. Press **Demo J1–J7** first, then **Mimic me (camera)**.

### Task 6. Spoken answers

The AVAYO robot obeys spoken commands and answers simple questions without this. For free questions it uses a small AI model on your own computer, with [Ollama](https://ollama.com):

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:1.5b
```

Then start the AVAYO robot as in task 2 and ask, for example, "What is a robot?"

### Task 7. Robot software in `src/`

**Install:**

<!-- install -->
```bash
source /opt/ros/jazzy/setup.bash
[ -e /etc/ros/rosdep/sources.list.d/20-default.list ] || sudo rosdep init
rosdep update
cd ~/hr-robot
rosdep install --from-paths src snippets/openarm/avayo_pick_place -y --ignore-src
colcon build --symlink-install
```

If you built this workspace on Humble before, delete its old `build/`, `install/` and `log/` folders first.

**Run:**

```bash
source ~/hr-robot/install/setup.bash
ros2 launch hr_bringup bringup.launch.py
```

This prints one `HR bringup scaffold` message. These packages are still stubs.

### Update to the newest version

```bash
git -C ~/hr-robot pull
bash ~/hr-robot/setup.sh
```

### If something goes wrong

| What you see | What to do |
| --- | --- |
| `Unable to locate package ros-jazzy-...` | Do the first block of task 1 again. Check that `lsb_release -a` says 24.04 |
| `ros2: command not found` or `Package ... not found` | Run the `source` line of that task again. Every new terminal needs it |
| `destination path ... already exists` | You already have that folder. Continue with the next line |
| The camera does not open | Close other camera programs, such as a browser call |
| The arms do not move or jump | Two robots are running. Stop both with **Ctrl+C** and start only one |

## Requirement documents

Current engineering set follows that head sheet. The earlier Rev 1 purchase list stays in the BOM as the previous quote.

| Doc | Markdown |
| --- | --- |
| System requirements | [`docs/HR-SRS-SYS-v0.6.md`](docs/HR-SRS-SYS-v0.6.md) |
| Software requirements | [`docs/HR-SRS-SW-v0.9.md`](docs/HR-SRS-SW-v0.9.md) |
| Architecture | [`docs/HR-SAD-v0.9.md`](docs/HR-SAD-v0.9.md) |
| Software design | [`docs/HR-SDD-v0.5.md`](docs/HR-SDD-v0.5.md) |
| Interfaces | [`docs/HR-ICD-v0.7.md`](docs/HR-ICD-v0.7.md) |
| Test plan | [`docs/HR-TEST-SW-v0.8.md`](docs/HR-TEST-SW-v0.8.md) |
| Safety | [`docs/HR-SAFE-v0.7.md`](docs/HR-SAFE-v0.7.md) |
| Bill of materials | [`docs/HR-BOM-v0.5.md`](docs/HR-BOM-v0.5.md) |
| Supplier register | [`docs/HR-SUP-v0.5.md`](docs/HR-SUP-v0.5.md) |

## Other documents

These are not part of the requirement set above.

| Doc | Markdown |
| --- | --- |
| Simulation setup | [`docs/HR-SIM-SETUP-v0.1.md`](docs/HR-SIM-SETUP-v0.1.md) |
| Component sources | [`docs/HR-COMPONENT-SOURCES.md`](docs/HR-COMPONENT-SOURCES.md) |
| Open humanoid CAD survey | [`docs/HR-OPEN-HUMANOID-CAD-v0.2.md`](docs/HR-OPEN-HUMANOID-CAD-v0.2.md) |

## OpenArm documents

Guides for the OpenArm 2.0 arms. These are not part of the requirement set above.

| Doc | Markdown |
| --- | --- |
| AVAYO OpenArm gesture setup | [`docs/HR-AVAYO-GESTURE-SETUP-v0.1.md`](docs/HR-AVAYO-GESTURE-SETUP-v0.1.md) |
| OpenArm dashboard and RViz | [`docs/HR-OPENARM-DASHBOARD-RVIZ-v0.1.md`](docs/HR-OPENARM-DASHBOARD-RVIZ-v0.1.md) |
| OpenArm 2.0 arm gesture simulation | [`docs/HR-OPENARM-GESTURE-SIM-v0.1.md`](docs/HR-OPENARM-GESTURE-SIM-v0.1.md) |
| AVAYO OpenArm programs and commands | [`docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md`](docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md) |

## Code snippets

OpenArm 2.0 scripts, in [`snippets/openarm/`](snippets/openarm/). **Simulation only. Do not use them on real arms.** Commands for each one are in [the programs guide](docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md).

| Snippet | What it does |
| --- | --- |
| [`avayo_pick_loop.py`](snippets/openarm/avayo_pick_loop.py) | The right arm moves a glass between two places when you type `pick` |
| [`avayo_camera_pick.py`](snippets/openarm/avayo_camera_pick.py) | Camera pick |
| [`avayo_mimic_pick.py`](snippets/openarm/avayo_mimic_pick.py) | Mimic pick, one object (webcam) |
| [`avayo_multi_pick.py`](snippets/openarm/avayo_multi_pick.py) | Mimic pick, up to 4 objects (webcam) |
| [`avayo_dual_pick.py`](snippets/openarm/avayo_dual_pick.py) | Mimic pick with both arms (webcam) |
| [`avayo_handover_pick.py`](snippets/openarm/avayo_handover_pick.py) | Handover with several objects, first version, not stable |
| [`avayo_bottle_handover.py`](snippets/openarm/avayo_bottle_handover.py) | One arm hands a bottle to the other (webcam) |
| [`bicep_pose_both_arms.py`](snippets/openarm/bicep_pose_both_arms.py) | Both arms bend the elbow, hold, then go to zero |
| [`both_arms_at_once.py`](snippets/openarm/both_arms_at_once.py) | Both arms wave together |
| [`openarm_dashboard.py`](snippets/openarm/openarm_dashboard.py) | Live joint angles and sliders (Tkinter) |
| [`openarm_moveit2_dashboard.py`](snippets/openarm/openarm_moveit2_dashboard.py) | Dashboard with MoveIt 2 status and bicep pose |
| [`moveit2_pose_bridge.py`](snippets/openarm/moveit2_pose_bridge.py) | Sends one pose to both arms, then zero |
| [`moveit2_both_arms_mimic.py`](snippets/openarm/moveit2_both_arms_mimic.py) | Both arms copy you through the webcam |
| [`hand_direction_mimic_7dof.py`](snippets/openarm/hand_direction_mimic_7dof.py) | Moves the arms by hand direction (webcam) |
| [`avayo_direction_dashboard_7dof.py`](snippets/openarm/avayo_direction_dashboard_7dof.py) | Dashboard for hand direction and 7 joints (PyQt5) |
| [`openarm_arm_sim.py`](snippets/openarm/openarm_arm_sim.py) | Arm simulator, no RViz needed |

## OpenArm packages

OpenArm 2.0 programs with more than one file, also in [`snippets/openarm/`](snippets/openarm/). **Simulation only. Do not use them on real arms.**

| Folder | What it does |
| --- | --- |
| [`avayo_pick_place/`](snippets/openarm/avayo_pick_place/) | Pick and place ROS 2 package. `setup.sh` puts it in `~/openarm2_ws/src` |
| [`avayo_dashboard_v3/`](snippets/openarm/avayo_dashboard_v3/) | Camera and voice dashboard. `setup.sh` puts it in `~/avayo_dashboard` |

## What you get

| Piece | Purpose |
| --- | --- |
| `src/` | ROS 2 Jazzy colcon workspace |
| `docker/` | Dev container image (Jazzy, MoveIt 2 and build tools) |
| `docs/` | SRS and branch rules |
| `setup.sh` | Sets up a new Ubuntu 24.04 computer with one command |
| `scripts/` | `avayo_all_in_one.sh`: the AVAYO robot packages and meshes in one installer |
| `snippets/` | Standalone OpenArm scripts and packages |
| `.github/` | PR template + CI build workflow |

## Quick start (Docker — recommended on Windows)

Prerequisites: [Docker Desktop](https://www.docker.com/products/docker-desktop/) with WSL2 backend.

```bash
# From repo root
docker compose build
docker compose run --rm hr-dev
```

Inside the container:

```bash
cd /ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch hr_bringup bringup.launch.py
```

If you built this workspace on Humble before, delete the old `build/`, `install/` and `log/` folders first.

`colcon build` also builds the `avayo_pick_place` package in `snippets/openarm/`. To run it you need the OpenArm packages (`openarm_description` and `openarm_ros2`) as well. They are not in this repository. See [its README](snippets/openarm/avayo_pick_place/README.md).

## Workspace layout

```text
hr-robot/
  src/
    hr_msgs/          # shared messages / interfaces
    hr_bringup/       # launch + config entrypoint
    hr_balance_jetson/# Jetson-side balance outer loop (stub)
  docker/
    Dockerfile
    docker-compose.yml
  docs/
    HR-SRS-SYS-v0.6.md
    HR-SRS-SW-v0.9.md
    HR-SAD-v0.9.md
    HR-SDD-v0.5.md
    HR-ICD-v0.7.md
    HR-TEST-SW-v0.8.md
    HR-SAFE-v0.7.md
    HR-BOM-v0.5.md
    HR-SUP-v0.5.md
    BRANCH_RULES.md
    HR-SIM-SETUP-v0.1.md       # other: simulation guide
    HR-COMPONENT-SOURCES.md    # other: vendor links, CAD, URDF
    HR-OPEN-HUMANOID-CAD-v0.2.md  # other: open humanoid CAD and URDF survey
    HR-AVAYO-GESTURE-SETUP-v0.1.md  # openarm: AVAYO OpenArm gesture setup
    HR-OPENARM-DASHBOARD-RVIZ-v0.1.md  # openarm: OpenArm dashboard and RViz commands
    HR-OPENARM-GESTURE-SIM-v0.1.md  # openarm: OpenArm 2.0 arm gesture simulation
    HR-AVAYO-OPENARM-PROGRAMS-v0.1.md  # openarm: OpenArm programs and commands
  setup.sh            # one-command setup for a new computer
  scripts/
    avayo_all_in_one.sh  # AVAYO robot packages and meshes
  snippets/
    openarm/          # OpenArm scripts and packages
```

## Branch rules (summary)

- Default branch: `main` (protected).
- Work on `feature/*` or `fix/*`; open a PR into `main`.
- Require CI (`colcon build`) to pass before merge.
- Full policy: [`docs/BRANCH_RULES.md`](docs/BRANCH_RULES.md).

## Packages (v0.1 stubs)

| Package | Control level | Notes |
| --- | --- | --- |
| `hr_msgs` | System | Shared messages. Phase 1 adds the head topics in HR-SRS-SW v0.9 |
| `hr_bringup` | System | Launch entrypoint |
| `hr_balance_jetson` | Jetson | Earlier balance stub. Not part of the Phase 1 head launch |

In Phase 1 the head runs on the Jetson Orin Nano Super and the OpenArm arms run on the AGX Thor. In Phase 2 the Thor replaces the Nano and runs the head, the arms and the lower body. The neck is two RobStride 01 motors on the CAN interface in HR-ICD v0.7. OpenArm 2.0 uses CAN-FD.

## Create / connect GitHub remote

If this folder is not yet on GitHub:

```bash
# Install GitHub CLI, then:
gh auth login
gh repo create hr-robot --private --source=. --remote=origin --push
```

Then apply branch protection (see `docs/BRANCH_RULES.md`).

## License

Internal engineering — all rights reserved until otherwise stated.
