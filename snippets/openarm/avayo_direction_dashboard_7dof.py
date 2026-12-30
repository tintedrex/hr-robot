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
