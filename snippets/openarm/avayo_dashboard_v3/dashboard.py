#!/usr/bin/env python3
"""AVAYO robot dashboard for OpenArm 2.0: camera mimic on all 7 joints and grippers.

  python3 dashboard.py --sim      try it with no robot and no ROS
  python3 dashboard.py            drive the arms (or their RViz simulation) over ROS 2
"""
import argparse
import math
import signal
import sys

import numpy as np

import arm_tracker  # before PyQt5: it undoes a Qt setting made by OpenCV
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QPointF, QRectF, Qt

import openarm_kinematics as kin
from arm_control import ArmControl, RosLink, SimLink
from voice import Voice

BG, PANEL, FIELD, TEXT, MUTED = "#1f2430", "#262c38", "#323947", "#e6e9ef", "#8b94a5"
BLUE, GREEN, ORANGE, RED = "#3498db", "#2ecc71", "#e67e22", "#e74c3c"
STYLE = f"""
* {{ font-family: Ubuntu, 'DejaVu Sans', sans-serif; font-size: 13px; color: {TEXT}; }}
QMainWindow, QWidget#root {{ background: {BG}; }}
QGroupBox {{ background: {PANEL}; border: 1px solid #333b4a; border-radius: 6px;
  margin-top: 18px; padding: 8px; font-weight: bold; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 6px; color: {BLUE}; }}
QLabel {{ background: transparent; }}
QPushButton, QComboBox {{ background: {FIELD}; border: 1px solid transparent; border-radius: 4px;
  padding: 8px; font-weight: bold; }}
QPushButton:hover {{ background: #3d4658; }}
QPushButton:focus, QComboBox:focus {{ border-color: {BLUE}; }}
QPushButton#mimic {{ background: {ORANGE}; color: #1b1206; }}
QPushButton#mimic:checked {{ background: {GREEN}; color: #06210f; }}
QPushButton#stop {{ background: {RED}; color: white; }}
QComboBox QAbstractItemView {{ background: {FIELD}; selection-background-color: {BLUE}; }}
"""


def big_label(size=20):
    w = QtWidgets.QLabel("—")
    w.setAlignment(Qt.AlignCenter)
    w.setStyleSheet(f"background:{BG}; color:{GREEN}; font-size:{size}px; font-weight:bold;"
                    "border-radius:4px; padding:5px;")
    return w


class Bar(QtWidgets.QWidget):
    """One joint: filled from zero to the measured angle, with a mark at the command."""

    def __init__(self, low, high):
        super().__init__()
        self.low, self.high = low, high
        self.value = self.command = None
        self.color = BLUE
        self.setFixedHeight(22)

    def set(self, value, command=None, color=BLUE):
        self.value, self.command, self.color = value, command, color
        self.update()

    def _x(self, v):
        return (min(max(v, self.low), self.high) - self.low) / (self.high - self.low) * self.width()

    def text(self):
        return f"{self.value:+.0f}°" if abs(self.value) >= 0.5 else "0°"

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QtGui.QColor(FIELD))
        p.drawRoundedRect(self.rect(), 3, 3)
        if self.value is not None:
            zero, x = self._x(0), self._x(self.value)
            p.setBrush(QtGui.QColor(self.color))
            p.drawRect(QRectF(min(zero, x), 0, abs(x - zero), self.height()))
            p.setBrush(QtGui.QColor(MUTED))
            p.drawRect(QRectF(min(zero, self.width() - 1), 0, 1, self.height()))
            if self.command is not None:
                p.setBrush(QtGui.QColor(ORANGE))
                p.drawRect(QRectF(min(self._x(self.command), self.width() - 3), 0, 3, self.height()))
        p.setPen(QtGui.QColor(TEXT))
        p.drawText(self.rect(), Qt.AlignCenter, self.text() if self.value is not None else "no data")


class GripperBar(Bar):
    def text(self):
        return f"{self.value:.0f} % open"


class LevelBar(Bar):
    def text(self):
        return f"{self.value:.0f} dB"

    def _x(self, v):  # fills from the left
        return super()._x(self.low if v == 0 else v)


class ArmPanel(QtWidgets.QGroupBox):
    def __init__(self, side):
        super().__init__(f"{side.upper()} ARM")
        self.side = side
        grid = QtWidgets.QGridLayout(self)
        grid.setVerticalSpacing(6)
        self.word = big_label()
        self.word.setMaximumHeight(48)
        grid.addWidget(self.word, 0, 0, 1, 6)
        self.lights = {}
        for name, r, c in (("UP", 1, 2), ("LEFT", 2, 0), ("RIGHT", 2, 4), ("DOWN", 3, 2),
                           ("FORWARD", 4, 0), ("BACKWARD", 4, 4)):
            w = QtWidgets.QLabel(name)
            w.setAlignment(Qt.AlignCenter)
            w.setMaximumHeight(34)
            grid.addWidget(w, r, c, 1, 2)
            self.lights[name] = w
        self.dot = QtWidgets.QLabel("●")
        self.dot.setAlignment(Qt.AlignCenter)
        self.dot.setStyleSheet(f"color:{ORANGE}; font-size:18px;")
        grid.addWidget(self.dot, 2, 2, 1, 2)
        self.bars = []
        for i, label in enumerate(kin.JOINT_LABELS):
            text = QtWidgets.QLabel(f"J{i + 1}  {label}")
            grid.addWidget(text, 5 + i, 0, 1, 3)
            bar = Bar(*np.degrees(kin.LIMITS[side][i]))
            grid.addWidget(bar, 5 + i, 3, 1, 3)
            self.bars.append(bar)
        grid.addWidget(QtWidgets.QLabel("Gripper"), 12, 0, 1, 3)
        self.gripper = GripperBar(0, 100)
        grid.addWidget(self.gripper, 12, 3, 1, 3)
        for c in range(6):
            grid.setColumnStretch(c, 1)
        self._shown = "start"
        self.show_joints(None, None, None, None)

    def show_joints(self, q, command, gripper, following):
        """following: 8 flags in mimic mode (green = the camera drives it), otherwise None."""
        colors = [BLUE] * 8 if following is None else [
            "#239b56" if f else "#6b7486" for f in following]
        word = "NO DATA" if q is None else kin.direction_word(self.side, q)
        if word != self._shown:
            self._shown = word
            self.word.setText(word)
            for name, w in self.lights.items():
                on = name == word
                w.setStyleSheet(f"background:{GREEN if on else FIELD}; color:{'#06210f' if on else TEXT};"
                                "border-radius:4px; padding:6px 2px; font-size:12px; font-weight:bold;")
        for i, bar in enumerate(self.bars):
            bar.set(None if q is None else math.degrees(q[i]),
                    None if command is None else math.degrees(command[i]), colors[i])
        self.gripper.set(None if gripper is None else 100 * gripper, None, colors[7])


class Compass(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.angle, self.live = None, False
        self.setMinimumSize(270, 270)

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        c = QPointF(self.width() / 2, self.height() / 2)
        r = min(self.width(), self.height()) / 2 - 48
        at = lambda deg, k: QPointF(c.x() - k * math.sin(math.radians(deg)),
                                    c.y() - k * math.cos(math.radians(deg)))
        p.setPen(Qt.NoPen)
        p.setBrush(QtGui.QColor("#30363f"))
        p.drawPie(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), 180 * 16, 180 * 16)
        p.setBrush(Qt.NoBrush)
        p.setPen(QtGui.QPen(QtGui.QColor(MUTED), 2))
        p.drawEllipse(c, r, r)
        p.setPen(QtGui.QPen(QtGui.QColor("#3d4658"), 1))
        p.drawEllipse(c, r * .66, r * .66)
        p.setPen(QtGui.QColor(TEXT))
        for deg, text in ((0, "FRONT\n0°"), (45, "+45°"), (90, "LEFT\n+90°"), (135, "+135°"),
                          (180, "BACK\n180°"), (-135, "-135°"), (-90, "RIGHT\n-90°"), (-45, "-45°")):
            p.drawLine(at(deg, r - 7), at(deg, r))
            q = at(deg, r + 26)
            p.drawText(QRectF(q.x() - 30, q.y() - 18, 60, 36), Qt.AlignCenter, text)
        p.setPen(QtGui.QColor(MUTED))
        p.drawText(QRectF(c.x() - r, c.y() + r * .35, 2 * r, 20), Qt.AlignCenter,
                   "back = mirror of front")
        if self.angle is not None:
            color = QtGui.QColor(GREEN if self.live else MUTED)
            p.setPen(QtGui.QPen(QtGui.QColor(MUTED), 2, Qt.DashLine))
            p.drawLine(c, at(180 - self.angle, r * .8))
            p.setPen(QtGui.QPen(color, 4))
            p.drawLine(c, at(self.angle, r * .7))
            p.setPen(Qt.NoPen)
            p.setBrush(color)
            p.drawPolygon(at(self.angle, r * .9), at(self.angle + 8, r * .7), at(self.angle - 8, r * .7))
        p.setPen(QtGui.QPen(QtGui.QColor(TEXT), 1.5))
        p.setBrush(QtGui.QColor("#35506b"))
        p.drawEllipse(c, 14, 14)


class VoicePanel(QtWidgets.QGroupBox):
    def __init__(self, voice):
        super().__init__("VOICE")
        self.voice = voice
        box = QtWidgets.QVBoxLayout(self)
        self.banner = QtWidgets.QLabel()
        self.banner.setAlignment(Qt.AlignCenter)
        self.compass = Compass()
        self.where = big_label(18)
        self.hint = QtWidgets.QLabel()
        self.hint.setAlignment(Qt.AlignCenter)
        self.hint.setWordWrap(True)
        self.hint.setStyleSheet(f"color:{MUTED}; font-size:12px;")
        self.level = LevelBar(-80, -0.001)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Loudness"))
        row.addWidget(self.level, 1)
        box.addWidget(self.banner)
        box.addWidget(self.compass, 1)
        box.addWidget(self.where)
        box.addWidget(self.hint)
        box.addLayout(row)
        self._live = None

    def refresh(self):
        v = self.voice
        if v.error:
            self.hint.setText(v.error)
        elif not v.stereo:
            self.hint.setText("This microphone has 1 channel, so there is no direction")
        else:
            self.hint.setText("±90° (2 mics cannot tell front from back)")
        if v.detected != self._live:
            self._live = v.detected
            self.banner.setText("● VOICE DETECTED" if v.detected else "LISTENING" if not v.error else "NO MICROPHONE")
            self.banner.setStyleSheet(
                f"background:{GREEN if v.detected else FIELD}; color:{'#06210f' if v.detected else TEXT};"
                "border-radius:4px; padding:6px; font-weight:bold;")
        a = v.angle
        self.compass.angle, self.compass.live = a, v.detected
        self.compass.update()
        self.where.setText("—" if a is None else
                           ("FRONT/BACK" if abs(a) < 20 else "LEFT" if a > 0 else "RIGHT") + f"  {a:+.0f}°")
        self.level.set(None if v.error else v.level_db)


class JointTable(QtWidgets.QTableWidget):
    """Every joint angle the camera reads. Green follows you, grey is holding."""

    def __init__(self):
        super().__init__(8, 2)
        self.setHorizontalHeaderLabels(["Left", "Right"])
        self.setVerticalHeaderLabels([f"J{i}" for i in range(1, 8)] + ["Grip"])
        self.setEditTriggers(self.NoEditTriggers)
        self.setSelectionMode(self.NoSelection)
        self.setFocusPolicy(Qt.NoFocus)
        self.setShowGrid(False)
        for head in (self.horizontalHeader(), self.verticalHeader()):
            head.setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.setFixedWidth(168)
        self.setStyleSheet("QTableWidget, QHeaderView, QHeaderView::section, "
                           f"QTableCornerButton::section {{ background:{BG}; border:none; font-weight:bold; }}")
        for r in range(8):
            for c in range(2):
                item = QtWidgets.QTableWidgetItem("—")
                item.setTextAlignment(Qt.AlignCenter)
                self.setItem(r, c, item)
        self.setToolTip("Green: following you. Grey: holding, the camera cannot see that part.")

    def show_values(self, actual, grippers, targets, following):
        for c, side in enumerate(kin.SIDES):
            t, on, q = targets.get(side), following.get(side), actual.get(side)
            for r in range(8):
                live = t is not None and on is not None and on[r] and t.following[r]
                if r < 7:
                    v = t.q[r] if live else None if q is None else q[r]
                    text = "—" if v is None else f"{round(math.degrees(v))}°"
                else:
                    v = t.gripper if live else grippers.get(side)
                    text = "—" if v is None else f"{100 * v:.0f} %"
                item = self.item(r, c)
                item.setText(text)
                item.setForeground(QtGui.QColor(GREEN if live else MUTED))


class CameraView(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(400, 300)
        self.setStyleSheet(f"background:{BG}; color:{MUTED}; border-radius:4px;")
        self.off()

    def off(self, text="Camera off\nPress “Mimic me (camera)” to start"):
        self.setPixmap(QtGui.QPixmap())
        self.setText(text)

    def show_frame(self, rgb):
        h, w = rgb.shape[:2]
        image = QtGui.QImage(rgb.data, w, h, 3 * w, QtGui.QImage.Format_RGB888)
        self.setPixmap(QtGui.QPixmap.fromImage(image).scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))


class Window(QtWidgets.QMainWindow):
    def __init__(self, control, voice, camera, on_robot):
        super().__init__()
        self.control, self.voice, self.camera_source, self.on_robot = control, voice, camera, on_robot
        self.tracker = None
        self.mimic_started = False
        self.setWindowTitle("AVAYO Robot Dashboard")
        root = QtWidgets.QWidget(objectName="root")
        self.setCentralWidget(root)
        page = QtWidgets.QVBoxLayout(root)

        head = QtWidgets.QHBoxLayout()
        title = QtWidgets.QLabel("AVAYO ROBOT DASHBOARD")
        title.setStyleSheet(f"color:{BLUE}; font-size:18px; font-weight:bold;")
        head.addWidget(title)
        head.addStretch()
        head.addWidget(QtWidgets.QLabel("Robot: OpenArm 2.0 (2 × 7 joints)"))
        page.addLayout(head)

        columns = QtWidgets.QHBoxLayout()
        page.addLayout(columns, 1)
        self.voice_panel = VoicePanel(voice)
        columns.addWidget(self.voice_panel, 3)

        middle = QtWidgets.QVBoxLayout()
        columns.addLayout(middle, 5)
        box = QtWidgets.QGroupBox("CAMERA")
        inner = QtWidgets.QVBoxLayout(box)
        self.camera_view = CameraView()
        self.camera_text = QtWidgets.QLabel("Off")
        self.table = JointTable()
        row = QtWidgets.QHBoxLayout()
        row.addWidget(self.camera_view, 1)
        row.addWidget(self.table)
        inner.addLayout(row, 1)
        inner.addWidget(self.camera_text)
        self.advice_text = QtWidgets.QLabel()
        self.advice_text.setWordWrap(True)
        self.advice_text.setStyleSheet(f"color:{ORANGE}; font-weight:bold;")
        inner.addWidget(self.advice_text)
        middle.addWidget(box, 1)
        middle.addWidget(self._controls())

        right = QtWidgets.QVBoxLayout()
        columns.addLayout(right, 5)
        arms = QtWidgets.QHBoxLayout()
        self.arm_panels = {s: ArmPanel(s) for s in kin.SIDES}
        for panel in self.arm_panels.values():
            arms.addWidget(panel)
        right.addLayout(arms, 1)
        box = QtWidgets.QGroupBox("STATUS")
        inner = QtWidgets.QVBoxLayout(box)
        self.mode_text = QtWidgets.QLabel()
        self.link_text = QtWidgets.QLabel()
        self.note_text = QtWidgets.QLabel()
        self.note_text.setStyleSheet(f"color:{ORANGE};")
        for w in (self.mode_text, self.link_text, self.note_text):
            w.setWordWrap(True)
            inner.addWidget(w)
        right.addWidget(box)

        QtWidgets.QShortcut(Qt.Key_Escape, self, self.stop)
        QtWidgets.QShortcut(Qt.Key_Space, self, self.stop)
        self.timer = QtCore.QTimer(self, interval=40, timeout=self.refresh)
        self.timer.start()
        self.resize(1440, 840)

    def _controls(self):
        box = QtWidgets.QGroupBox("ARM CONTROL")
        grid = QtWidgets.QGridLayout(box)

        def button(text, slot, r, c, span=1, name=""):
            b = QtWidgets.QPushButton(text, objectName=name)
            b.setFocusPolicy(Qt.TabFocus)
            b.clicked.connect(slot)
            grid.addWidget(b, r, c, 1, span)
            return b

        self.which = QtWidgets.QComboBox()
        self.which.addItems(["Both arms", "Left arm", "Right arm"])
        self.which.currentIndexChanged.connect(lambda _: self.stop("Stopped: arm choice changed"))
        grid.addWidget(self.which, 0, 0, 1, 2)
        self.mirror = QtWidgets.QCheckBox("Mirror image")
        self.mirror.setToolTip("Off: your left arm moves the robot's left arm.\n"
                               "On: the robot moves like your reflection.")
        self.mirror.toggled.connect(self._mirror_changed)
        grid.addWidget(self.mirror, 0, 2, 1, 2)
        self.mimic_button = button("Mimic me (camera)", self.toggle_mimic, 1, 0, 2, "mimic")
        self.mimic_button.setCheckable(True)
        button("Demo J1–J7", lambda: self.run_task(lambda: self.control.demo(self.sides())), 1, 2)
        button("STOP", lambda: self.stop(), 1, 3, 1, "stop")
        for i, name in enumerate(kin.POSES):
            button(name, lambda _, n=name: self.run_task(lambda: self.control.go(n, self.sides())),
                   2 + i // 4, i % 4)
        button("Open gripper", lambda: self.run_task(
            lambda: self.control.move_gripper(1.0, self.sides())), 4, 0, 2)
        button("Close gripper", lambda: self.run_task(
            lambda: self.control.move_gripper(0.0, self.sides())), 4, 2, 2)
        self.speed = QtWidgets.QSlider(Qt.Horizontal)
        self.speed.setRange(10, 100)
        self.speed_text = QtWidgets.QLabel()
        self.speed.valueChanged.connect(self._speed_changed)
        grid.addWidget(QtWidgets.QLabel("Speed"), 5, 0)
        grid.addWidget(self.speed, 5, 1, 1, 2)
        grid.addWidget(self.speed_text, 5, 3)
        self.speed.setValue(25 if self.on_robot else 60)
        self._speed_changed(self.speed.value())
        return box

    def sides(self):
        return (kin.SIDES, ("left",), ("right",))[self.which.currentIndex()]

    def _speed_changed(self, value):
        self.control.speed = value / 100
        self.speed_text.setText(f"{value} %")

    def _mirror_changed(self, on):
        if self.tracker:
            self.tracker.mirror = on

    def run_task(self, start):
        self.close_camera()
        start()

    def toggle_mimic(self):
        if not self.mimic_button.isChecked():
            self.stop()
            return
        self.close_camera()
        self.tracker = arm_tracker.ArmTracker(self.camera_source)
        self.tracker.mirror = self.mirror.isChecked()
        self.mimic_started = False
        self.tracker.start()
        self.mimic_button.setChecked(True)
        self.camera_view.off("Starting camera")

    def stop(self, note="Stopped"):
        self.control.stop_moving(note)
        self.close_camera()

    def close_camera(self):
        if self.tracker:
            self.tracker.stop()
            self.tracker.join(2.0)
            self.tracker = None
        self.mimic_button.setChecked(False)
        self.camera_view.off()
        self.camera_text.setText("Off")
        self.advice_text.setText("")

    def refresh(self):
        c = self.control
        with c.lock:
            mode, label, note, sides = c.mode, c.label, c.note, c.sides
            actual = dict(c.actual)
            grippers, following = dict(c.grip), dict(c.following)
            command = {s: c.cmd[s].copy() for s in sides} if mode != "IDLE" else {}
        for s, panel in self.arm_panels.items():
            flags = following.get(s, [False] * 8) if mode == "MIMIC" and s in sides else None
            panel.show_joints(actual.get(s), command.get(s), grippers.get(s), flags)
        good, text = c.link.status()
        self.link_text.setText(text)
        self.link_text.setStyleSheet(f"color:{GREEN if good else RED};")
        self.mode_text.setText("Doing: " + (label or "nothing, arms hold their position"))
        self.note_text.setText(note)
        self.voice_panel.refresh()
        t = self.tracker
        self.table.show_values(actual, grippers, dict(t.targets) if t else {}, following)
        if t:
            if t.frame is not None:
                self.camera_view.show_frame(t.frame)
                if not self.mimic_started:
                    # Only now: loading the model can delay the robot feedback for a moment.
                    self.mimic_started = True
                    c.mimic(t, self.sides())
                    return
            count = sum(int(np.sum(f)) for f in following.values())
            self.camera_text.setText(f"{t.status}   |   {t.fps:.0f} fps   |   following {count} of "
                                     f"{8 * len(sides)}")
            self.advice_text.setText(t.advice)
            if not t.is_alive():
                failed = t.status
                self.stop(failed)
                self.camera_view.off(failed)
            elif self.mimic_started and mode == "IDLE":  # the controller stopped for safety, so close the camera too
                self.close_camera()

    def closeEvent(self, event):
        self.timer.stop()
        self.stop()
        self.control.close()
        self.voice.close()
        event.accept()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sim", action="store_true", help="no ROS: the arms are simulated in the window")
    ap.add_argument("--camera", default="0", help="camera number, or a video file (default 0)")
    ap.add_argument("--namespace", default="", help="same value as arm_prefix in the OpenArm launch")
    ap.add_argument("--mic-spacing", type=float, default=0.10, help="metres between the 2 microphones")
    args = ap.parse_args()

    if args.sim:
        link = SimLink()
    else:
        try:
            link = RosLink(args.namespace)
        except ImportError as e:
            sys.exit(f"ROS 2 was not found ({e}).\nSwitch ROS 2 on in this terminal first:\n"
                     "  source /opt/ros/<your ROS version>/setup.bash\n"
                     "or try the dashboard without a robot:\n  python3 dashboard.py --sim")
    app = QtWidgets.QApplication(sys.argv[:1])
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    control = ArmControl(link)
    control.start()
    camera = int(args.camera) if args.camera.isdigit() else args.camera
    window = Window(control, Voice(args.mic_spacing), camera, not args.sim)
    window.show()
    signal.signal(signal.SIGINT, lambda *_: window.close())
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
