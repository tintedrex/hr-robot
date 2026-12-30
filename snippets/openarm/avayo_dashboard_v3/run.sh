#!/bin/bash
# Installs what the dashboard needs the first time, then starts it.
#   ./run.sh --sim    without a robot
#   ./run.sh          with ROS 2 (start the OpenArm launch in another terminal first)
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-/usr/bin/python3}
VENV="$HOME/.avayo_dashboard_venv"
if [ ! -f "$VENV/ready" ]; then
  if ! "$PY" -c "import PyQt5.QtWidgets, ensurepip" 2>/dev/null || ! ldconfig -p | grep -q libportaudio; then
    sudo apt-get install -y python3-pyqt5 python3-venv libportaudio2
  fi
  # --system-site-packages lets the dashboard see ROS 2 and PyQt5.
  "$PY" -m venv --system-site-packages "$VENV"
  "$VENV/bin/pip" install -r requirements.txt
  touch "$VENV/ready"
fi
if [[ " $* " != *" --sim "* ]] && [ -z "$ROS_DISTRO" ]; then
  # ROS 2 is not active in this terminal, so switch it on.
  for setup in /opt/ros/*/setup.bash; do
    if [ -f "$setup" ]; then source "$setup"; fi
  done
fi
exec "$VENV/bin/python" dashboard.py "$@"
