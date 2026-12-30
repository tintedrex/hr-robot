#!/bin/bash
# AVAYO: from a fresh Ubuntu 24.04 to the robot in RViz, with one command.
#   bash setup.sh
# Installs ROS 2 Jazzy, MoveIt 2 and the camera and voice libraries, then builds
# the robot packages in ~/avayo_ws. It is safe to run again.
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

echo "== 1/4 ROS 2 package source"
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

echo "== 2/4 ROS 2 Jazzy, MoveIt 2 and system libraries"
sudo apt-get install -y \
  ros-jazzy-desktop ros-jazzy-moveit ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-ros2controlcli ros-jazzy-joint-state-publisher-gui ros-jazzy-xacro \
  python3-colcon-common-extensions python3-pip python3-pytest python3-pyqt5 \
  libportaudio2 espeak-ng

echo "== 3/4 Camera and voice libraries"
# numpy stays at version 1, because ROS 2 Jazzy is built with it
python3 -m pip install --user --break-system-packages \
  "numpy<2" mediapipe sounddevice vosk faster-whisper

echo "== 4/4 Robot packages"
bash "$REPO/scripts/avayo_all_in_one.sh"

cat <<'END'

READY. Start the simulated robot with:

  source ~/avayo_ws/install/setup.bash
  ros2 launch avayo_dashboard torso_mimic.launch.py

Without a camera and microphone, add:  mimic:=false assistant:=false simulate_voice:=true

Optional, so the robot can answer free questions: install Ollama from
https://ollama.com and run  ollama pull qwen2.5:1.5b
END
