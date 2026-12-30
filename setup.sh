#!/bin/bash
# AVAYO: from a fresh Ubuntu 24.04 to the robot in RViz, with one command.
#   bash setup.sh
# Installs ROS 2 Jazzy, MoveIt 2 and the camera and voice libraries, then sets up:
#   ~/avayo_ws          the AVAYO robot (torso, head and two arms)
#   ~/openarm2_ws       the OpenArm 2.0 simulation and avayo_pick_place
#   ~/avayo_dashboard   the camera and voice dashboard
# It is safe to run again. Older copies are moved to ~/avayo_backup.
set -eo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "$SUDO_USER" ]; then
  echo "Run this without sudo:  bash setup.sh   (it asks for your password when needed)"
  exit 1
fi
. /etc/os-release
if [ "$ID" != "ubuntu" ] || [ "$VERSION_ID" != "24.04" ]; then
  echo "ROS 2 Jazzy needs Ubuntu 24.04. This computer has: $PRETTY_NAME"
  exit 1
fi

echo "== 1/5 ROS 2 package source"
sudo apt-get update
sudo apt-get install -y curl software-properties-common
if ! apt-cache show ros-jazzy-desktop >/dev/null 2>&1; then
  # Official steps: https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html
  sudo add-apt-repository -y universe
  URL=https://github.com/ros-infrastructure/ros-apt-source/releases
  VERSION="$(curl -fsSL -o /dev/null -w '%{url_effective}' "$URL/latest" | awk -F/ '{print $NF}')"
  DEB="$(mktemp --suffix=.deb)"
  curl -fL -o "$DEB" "$URL/download/$VERSION/ros2-apt-source_$VERSION.noble_all.deb"
  sudo dpkg -i "$DEB"
  rm -f "$DEB"
  sudo apt-get update
fi

echo "== 2/5 ROS 2 Jazzy, MoveIt 2 and system libraries"
sudo apt-get install -y \
  ros-jazzy-desktop ros-jazzy-moveit ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-ros2controlcli ros-jazzy-joint-state-publisher-gui ros-jazzy-xacro \
  ros-jazzy-zed-description git python3-venv python3-tk \
  python3-colcon-common-extensions python3-pip python3-pytest python3-pyqt5 \
  libportaudio2 espeak-ng

echo "== 3/5 Camera and voice libraries"
# numpy stays at version 1, because ROS 2 Jazzy is built with it
python3 -m pip install --user --break-system-packages \
  "numpy<2" mediapipe sounddevice vosk faster-whisper

echo "== 4/5 AVAYO robot"
bash "$REPO/scripts/avayo_all_in_one.sh"

echo "== 5/5 OpenArm 2.0 simulation and programs"
BACKUP="$HOME/avayo_backup/$(date +%Y-%m-%d_%H-%M-%S)"

# Copy a folder from this repository. A different older copy goes to the backup.
install_folder() {
  if [ -e "$2" ] && ! diff -rq -x __pycache__ "$1" "$2" >/dev/null; then
    mkdir -p "$BACKUP"
    mv "$2" "$BACKUP/"
    echo "Older $2 moved to $BACKUP"
  fi
  mkdir -p "$2"
  cp -r "$1/." "$2/"
}

WS="$HOME/openarm2_ws"
mkdir -p "$WS/src"
for name in openarm_description openarm_ros2; do
  # Keep what is already there: it may have your own changes
  [ -e "$WS/src/$name" ] || git clone --depth 1 "https://github.com/enactic/$name.git" "$WS/src/$name"
done
install_folder "$REPO/snippets/openarm/avayo_pick_place" "$WS/src/avayo_pick_place"
source /opt/ros/jazzy/setup.bash
# openarm_hardware drives the real motors. The simulation does not need it.
(cd "$WS" && colcon build --packages-ignore openarm_hardware --cmake-args -DBUILD_TESTING=OFF)

install_folder "$REPO/snippets/openarm/avayo_dashboard_v3" "$HOME/avayo_dashboard"
# The same private Python that avayo_dashboard/run.sh makes. Programs 4 to 8 use it too.
VENV="$HOME/.avayo_dashboard_venv"
if [ ! -f "$VENV/ready" ]; then
  /usr/bin/python3 -m venv --system-site-packages "$VENV"
  "$VENV/bin/pip" install -r "$HOME/avayo_dashboard/requirements.txt"
  touch "$VENV/ready"
fi

cat <<END

READY.

A) The AVAYO robot, copying your arms:

  source ~/avayo_ws/install/setup.bash
  ros2 launch avayo_dashboard torso_mimic.launch.py

Without a camera and microphone, add:  mimic:=false assistant:=false simulate_voice:=true

B) The OpenArm 2.0 programs. Terminal 1, keep it open:

  source ~/openarm2_ws/install/setup.bash
  ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true

Terminal 2, for example:

  source ~/openarm2_ws/install/setup.bash
  python3 $REPO/snippets/openarm/bicep_pose_both_arms.py

All commands: $REPO/docs/HR-AVAYO-OPENARM-PROGRAMS-v0.1.md
Use A or B, not both at the same time.

Optional, so the robot can answer free questions: install Ollama from
https://ollama.com and run  ollama pull qwen2.5:1.5b
END
