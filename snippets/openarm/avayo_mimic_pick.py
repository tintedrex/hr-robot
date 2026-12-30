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
