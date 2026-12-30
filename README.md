# hr-robot

Humanoid Robot (HR) software workspace — ROS 2 **Jazzy** (Ubuntu 24.04) with MoveIt 2. Phase 1 tests the head and two RobStride 01 neck motors on a Jetson Orin Nano Super, and runs two OpenArm 2.0 arms with their hands on a Jetson AGX Thor. Phase 2 is the lower body on that same Thor.

## Quick start: AVAYO robot in simulation

On a computer with Ubuntu 24.04, open a terminal and run:

```bash
sudo apt install -y git
git clone https://github.com/tintedrex/hr-robot.git ~/hr-robot
bash ~/hr-robot/setup.sh
```

This installs ROS 2 Jazzy, MoveIt 2 and the camera and voice libraries, and sets up the AVAYO robot in `~/avayo_ws`, the OpenArm 2.0 simulation in `~/openarm2_ws` and the camera dashboard in `~/avayo_dashboard`. It needs internet and asks for your password. Then start the robot:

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

If you already have ROS 2 Jazzy and all the libraries, you can run only `bash ~/hr-robot/scripts/avayo_all_in_one.sh`. It installs or updates the AVAYO robot packages. Older copies of them are moved to `~/avayo_backup`.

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

## Native build (Linux / WSL2 with Ubuntu 24.04 and ROS 2 Jazzy)

```bash
source /opt/ros/jazzy/setup.bash
cd /path/to/hr-robot
rosdep update
rosdep install --from-paths src snippets/openarm/avayo_pick_place -y --ignore-src
colcon build --symlink-install
source install/setup.bash
```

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

The head runs on the Jetson Orin Nano Super. The OpenArm arms run on the AGX Thor in Phase 1. Phase 2, the lower body, stays on that Thor. The neck is two RobStride 01 motors on the CAN interface in HR-ICD v0.7. OpenArm 2.0 uses CAN-FD.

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
