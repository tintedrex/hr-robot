#!/usr/bin/env python3
"""AVAYO multi pick: several objects on the table, and the simulated arm copies you.

Bottle, cup/glass, phone and bag can lie on your desk at the same time. Pick up
any one of them: the right arm of the simulated OpenArm 2.0 picks the same one.

Keep this file in the same folder as avayo_pick_loop.py and avayo_mimic_pick.py.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_multi_pick.py               (add  --camera 2  for another camera)

In the camera window:
    SPACE = start/stop copying    H = home    Q = quit
    drag the mouse around your bag  = teach the program how your bag looks
    click on an object              = ignore it, click again = use it

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import math
import os
import sys
import time

try:
    import avayo_mimic_pick as mimic      # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_mimic_pick.py in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from geometry_msgs.msg import Pose
from mediapipe.tasks.python import BaseOptions, vision
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, ObjectColor, PlanningScene)
from rclpy.signals import SignalHandlerOptions
from shape_msgs.msg import SolidPrimitive

base = mimic.base
BOX, CYLINDER = SolidPrimitive.BOX, SolidPrimitive.CYLINDER


# ---------------- The objects. You can change these ----------------
class Kind:
    def __init__(self, numbers, colour, parts, height, half, grasp, hold):
        self.numbers = numbers  # what YOLOX may call it (COCO object numbers)
        self.colour = colour    # red, green, blue: same in RViz and the window
        self.parts = parts      # shapes: (type, sizes, height of its middle)
        self.height = height    # metres
        self.half = half        # half of its width
        self.grasp = grasp      # the fingers hold it this high above the table
        self.hold = hold        # finger angle when it is held (measured)


KINDS = {
    "bottle": Kind((39,), (0.10, 0.75, 0.15),
                   [(CYLINDER, (0.12, 0.025), 0.06)], 0.12, 0.025, 0.060, -0.14),
    "cup": Kind((40, 41), (1.00, 0.60, 0.05),
                [(CYLINDER, (0.10, 0.030), 0.05)], 0.10, 0.030, 0.060, -0.23),
    "phone": Kind((67,), (0.15, 0.45, 1.00),
                  [(BOX, (0.012, 0.036, 0.12), 0.06)], 0.12, 0.018, 0.060, -0.05),
    "bag": Kind((24, 26, 28), (0.90, 0.15, 0.35),
                [(BOX, (0.05, 0.08, 0.065), 0.0325),       # the body
                 (BOX, (0.012, 0.016, 0.055), 0.0925)],    # the handle
                0.12, 0.040, 0.100, -0.02),
}
MIN_SCORE = {"bag": 0.25}       # detector confidence; all others use 0.30
FORGET = 6.0                    # seconds unseen until it leaves RViz
# --------------------------------------------------------------------
mimic.Y_LEFT, mimic.Y_RIGHT = 0.00, -0.36
base.GRIPPER_OPEN = -0.35       # a smaller opening, to fit between objects
HAND_HALF = 0.053               # half width of the open hand (measured)
FLOOR = base.TABLE_TOP + base.AIR
CLEAR = 0.018                   # pass this high above other objects
WINDOW = "AVAYO multi pick"


def bgr(kind):
    r, g, b = KINDS[kind].colour
    return int(b * 255), int(g * 255), int(r * 255)


# ======================= 1. Eyes: many objects, one hand =======================
class Finder(mimic.ObjectFinder):
    """YOLOX, plus the bag that the person has shown to the program."""

    def __init__(self):
        mimic.OBJECTS.clear()
        for kind, info in KINDS.items():
            for number in info.numbers:
                mimic.OBJECTS[number] = kind
        mimic.MIN_SCORE = min(MIN_SCORE.values())
        super().__init__()
        self.lesson = None

    SMALL = 0.375                # look for the bag in a smaller picture: faster

    def teach(self, frame, box):
        """Remember how the thing in this box looks."""
        x1, y1, x2, y2 = [int(v) for v in box]
        part = cv2.resize(frame[y1:y2, x1:x2], None, fx=self.SMALL, fy=self.SMALL,
                          interpolation=cv2.INTER_AREA)
        self.lesson = [cv2.resize(part, None, fx=s, fy=s) for s in (0.85, 1.0, 1.18)]

    def find_lesson(self, frame):
        """Template matching: slide the remembered picture over the new one and
        take the place where they agree best (1.0 = exactly the same)."""
        small = cv2.resize(frame, None, fx=self.SMALL, fy=self.SMALL,
                           interpolation=cv2.INTER_AREA)
        best = (0.0, None)
        for part in self.lesson or []:
            h, w = part.shape[:2]
            if h >= small.shape[0] or w >= small.shape[1]:
                continue
            _, score, _, (x, y) = cv2.minMaxLoc(
                cv2.matchTemplate(small, part, cv2.TM_CCOEFF_NORMED))
            if score > best[0]:
                best = (score, np.array([x, y, x + w, y + h]) / self.SMALL)
        return best

    def find(self, frame):
        found = [r for r in super().find(frame) if r[1] >= MIN_SCORE.get(r[0], 0.30)]
        if self.lesson is None:
            return found
        score, box = self.find_lesson(frame)
        found = [r for r in found if r[0] != "bag"]
        if score > 0.55:
            # Whatever YOLOX calls the thing in this place, it is the bag.
            found = [r for r in found if overlap(r[2], box) < 0.5]
            found.append(("bag", float(score), box))
        return found


def overlap(a, b):
    """Shared area divided by the area of both together (1.0 = same box).
    A small bottle in front of a big bag gives a low value, so both stay."""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    both = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - w * h
    return w * h / both


class Thing:
    """One object in the camera picture."""

    period = 0.15                  # seconds between two results of the detector.
    #                                Measured, so a slow computer also works.

    def __init__(self):
        self.box = None
        self.time = -99.0          # when it was last seen
        self.rest = None           # its box when it last lay still
        self.path = []             # (time, middle), last 0.8 seconds
        self.hits = 0
        self.gap = None            # distance to the hand at the same moment
        self.palm = None           # the hand at that moment
        self.far_count = 0
        self.ignored = False
        self.missed = 0            # pictures in a row without it
        self.elsewhere = 0         # pictures in a row with it at a new place
        self.twins = []            # places of other things of the same kind
        self.cover = None          # (distance, hand place) nearest to it then
        self.visit = (0.0, 0.0)    # from when until when the hand was at it

    def seen(self, now):
        return self.box is not None and self.hits >= 2 and \
            now - self.time < max(0.6, 2.5 * Thing.period)

    def middle(self):
        return mimic.middle(self.box)

    def shift(self):
        """How far it really moved from its rest place. A hand in front of it
        hides one side, so only one edge jumps. When the object moves, both
        opposite edges move the same way."""
        if self.rest is None:
            return 0.0
        d = self.box - self.rest
        sideways = min(abs(d[0]), abs(d[2])) if d[0] * d[2] > 0 else 0.0
        up = min(abs(d[1]), abs(d[3])) if d[1] * d[3] > 0 else 0.0
        return math.hypot(sideways, up)

    def lies_still(self, now, size):
        if len(self.path) < 3 or self.path[-1][0] - self.path[0][0] < 0.5:
            return False
        return np.ptp(np.array([p[1] for p in self.path]), axis=0).max() < 0.25 * size


class Eyes:
    """Decides which object the person is holding."""

    def __init__(self):
        self.things = {kind: Thing() for kind in KINDS}
        self.hand = None
        self.hand_time = -99.0
        self.palms = []            # (time, place) of the hand, last second
        self.size = 60.0           # hand size in pixels
        self.held = None           # name of the held object
        self.sure = False          # True when the held object really moved
        self.grip = None           # from the palm to the middle of the object
        self.table = None          # height of the held object when it lay still
        self.maybe = None          # (object, since when)
        self.since_away = None
        self.last_result = time.monotonic()

    def guided(self, now):
        return self.grip is not None and now - self.hand_time < 0.25

    # ---------- new measurements ----------
    def see_objects(self, results, taken, now):
        step = min(now - self.last_result, 1.5)
        Thing.period, self.last_result = 0.8 * Thing.period + 0.2 * step, now
        for kind, thing in self.things.items():
            mine = [r for r in results if r[0] == kind]
            aim, width = None, 1.0
            if kind == self.held and self.guided(now):
                aim = self.hand.palm + self.grip
            elif thing.box is not None and now - thing.time < 3.0:
                aim = thing.middle()
            if aim is not None and mine:
                width = 2.5 * max(thing.box[2] - thing.box[0], thing.box[3] - thing.box[1])
                close = [r for r in mine
                         if np.linalg.norm(mimic.middle(r[2]) - aim) < width]
                # A second bottle in the room must not be mistaken for this one.
                new = [r for r in mine if not any(
                    np.linalg.norm(mimic.middle(r[2]) - t) < 0.3 * width
                    for t in thing.twins)]
                thing.elsewhere = thing.elsewhere + 1 if new and not close else 0
                # Seen several times at a new place: it really is there now.
                mine = new if thing.elsewhere >= 3 else close
            if not mine:
                thing.missed += 1
                if now - thing.time > max(1.0, 4 * Thing.period):
                    thing.hits = 0
                continue
            box = max(mine, key=lambda r: r[1] - (0 if aim is None else
                      np.linalg.norm(mimic.middle(r[2]) - aim) / width))[2]
            thing.elsewhere = 0
            if kind != self.held:
                thing.twins = [mimic.middle(r[2]) for r in results
                               if r[0] == kind and r[2] is not box]
            if thing.box is not None and now - thing.time < 1.0 and \
                    np.linalg.norm(mimic.middle(box) - thing.middle()) < 0.15 * self.size:
                box = 0.5 * thing.box + 0.5 * box           # less shaking
            thing.box, thing.time, thing.hits = box, now, thing.hits + 1
            thing.missed, thing.cover = 0, None
            thing.path = [p for p in thing.path if now - p[0] < max(0.8, 3.5 * Thing.period)] + \
                [(now, mimic.middle(box))]
            # Compare hand and object at the moment the picture was taken.
            thing.palm = thing.gap = None
            if self.palms:
                when, palm = min(self.palms, key=lambda p: abs(p[0] - taken))
                if abs(when - taken) < 0.12:
                    thing.palm, thing.gap = palm, mimic.outside(palm, box)
            away = thing.gap is not None and thing.gap > self.size
            thing.far_count = thing.far_count + 1 if away else 0

    def see_hands(self, hands, now):
        if not hands:
            return
        if self.held and self.hand is not None:
            def cost(h):
                return np.linalg.norm(h.palm - self.hand.palm)
        else:
            boxes = [t.box for t in self.things.values()
                     if t.seen(now) and not t.ignored]

            def cost(h):
                return min([mimic.outside(h.palm, b) for b in boxes], default=0.0)
        hand = min(hands, key=cost)
        if self.hand is not None and now - self.hand_time < 0.3 and \
                np.linalg.norm(hand.palm - self.hand.palm) < 2 * self.size:
            hand.palm = 0.4 * self.hand.palm + 0.6 * hand.palm
        self.size = 0.8 * self.size + 0.2 * hand.size
        self.hand, self.hand_time = hand, now
        self.palms = [p for p in self.palms if now - p[0] < 1.0] + [(now, hand.palm)]
        for thing in self.things.values():
            if thing.box is not None and now - thing.time < 5.0:
                distance = np.linalg.norm(hand.palm - thing.middle())
                if mimic.outside(hand.palm, thing.box) < 0.7 * self.size:
                    start = thing.visit[0] if now - thing.visit[1] < 0.5 else now
                    thing.visit = (start, now)
                if thing.cover is None or distance < thing.cover[0]:
                    thing.cover = (distance, hand.palm)

    def vanished(self, thing, now, hand):
        """A hand can hide a small object completely. If the hand stopped at
        the object, moved away, and the object is gone: the person took it."""
        if thing.rest is None or thing.missed < 3 or hand is None or \
                not 0.6 < now - thing.time < 5.0 or thing.cover is None:
            return False
        if thing.visit[1] - thing.visit[0] < 0.4 or now - thing.visit[1] > 3.5:
            return False                     # the hand only passed by
        return mimic.outside(thing.cover[1], thing.box) < 0.7 * self.size and \
            mimic.outside(hand.palm, thing.box) > 1.0 * self.size

    def hand_is_slow(self, now):
        recent = [p[1] for p in self.palms if now - p[0] < 0.3]
        return len(recent) >= 3 and \
            np.ptp(np.array(recent), axis=0).max() < 0.35 * self.size

    # ---------- what is the person doing? ----------
    def candidate(self, now, hand):
        """The object that is probably being picked up, or None."""
        moving, gripped = [], []
        for kind, thing in self.things.items():
            if thing.ignored or kind == self.held:
                continue
            if self.held is None and self.vanished(thing, now, hand):
                gripped.append((9.0, kind))
            if not thing.seen(now):
                continue
            far = hand is not None and thing.far_count >= 2
            near = hand is not None and thing.gap is not None and \
                thing.gap < 0.7 * self.size
            if thing.shift() > 0.4 * self.size and not far:
                moving.append((-thing.shift(), kind))
            elif near and hand.bend > 45 and self.hand_is_slow(now):
                size = np.linalg.norm(thing.box[2:] - thing.box[:2])
                gripped.append((np.linalg.norm(thing.palm - thing.middle())
                                / max(size, 1.0), kind))
            elif thing.lies_still(now, self.size) or far:
                thing.rest = thing.box.copy()
            if thing.rest is None:
                thing.rest = thing.box.copy()
        if moving:                 # a moving object is the best proof
            return min(moving)[1], True
        return (min(gripped)[1], False) if gripped else (None, False)

    def take(self, kind, sure):
        thing = self.things[kind]
        self.held, self.sure, self.since_away, self.maybe = kind, sure, None, None
        self.table = mimic.middle(thing.rest)[1]
        near = thing.palm is not None and thing.gap < 0.7 * self.size
        if thing.missed >= 3 and thing.cover is not None:
            self.grip = thing.middle() - thing.cover[1]
        else:
            self.grip = thing.middle() - thing.palm if near else None

    def drop(self):
        thing = self.things[self.held]
        thing.rest = None if thing.box is None else thing.box.copy()
        thing.visit, thing.cover = (0.0, 0.0), None
        self.held = self.grip = self.maybe = None

    def think(self, now):
        """Returns "grip <name>", "let go <name>" or None."""
        hand = self.hand if now - self.hand_time < 0.25 else None
        kind, moving = self.candidate(now, hand)
        if self.held is None:
            if kind is None:
                self.maybe = None
                return None
            if self.maybe is None or self.maybe[0] != kind:
                self.maybe = (kind, now)
            if now - self.maybe[1] < (0.15 if moving else 0.30):
                return None
            self.take(kind, moving)
            return f"grip {kind}"

        thing, name = self.things[self.held], self.held
        seen = thing.seen(now)
        if seen and thing.shift() > 0.4 * self.size:
            self.sure = True
        if not self.sure and moving:         # wrong guess: another one is moving
            self.drop()
            self.take(kind, True)
            return f"grip {kind}"
        near = seen and thing.gap is not None and thing.gap < 0.7 * self.size
        if hand is None:
            self.grip = None                 # measure it again when it is back
        elif self.grip is None and near:
            self.grip = thing.middle() - thing.palm
        on_table = seen and self.table - thing.middle()[1] < 0.6 * self.size
        if hand is not None and seen:
            leaving, patience = thing.far_count >= 2, 0.1
        elif hand is not None:               # only an open hand is visible
            leaving, patience = now - thing.time > 3.0 and hand.bend < 25, 0.7
        elif seen:
            leaving, patience = on_table and thing.lies_still(now, self.size), 0.3
        else:
            leaving, patience = True, 2.0
        if not leaving:
            self.since_away = None
            return None
        self.since_away = self.since_away or now
        if now - self.since_away < patience:
            return None
        self.drop()
        return f"let go {name}"

    def place(self, kind, now):
        """Middle of an object in the picture. A visible hand is the better
        measurement for the held object, because it covers part of it."""
        if kind == self.held and self.guided(now):
            return self.hand.palm + self.grip
        return self.things[kind].middle()


# =================== 2. Robot: choose, carry over, put down ===================
def inverse(goal, start, rest):
    """Inverse kinematics like in avayo_mimic_pick.py, but better at the edges:
    a joint that has reached its limit is taken out, and the others do the work."""
    q = np.array(start, float)
    for _ in range(12):
        place, rotation, jac = mimic.forward(q)
        twist = 0.5 * sum(np.cross(rotation[:, i], mimic.FORWARD[:, i])
                          for i in range(3))
        error = np.concatenate([goal - place, twist])
        if np.linalg.norm(error[:3]) < 5e-4 and np.linalg.norm(twist) < 2e-3:
            break
        free = np.ones(7, bool)
        for _ in range(4):
            part = jac * free
            pseudo = part.T @ np.linalg.inv(part @ part.T + 1e-4 * np.eye(6))
            step = pseudo @ error + \
                (np.diag(free.astype(float)) - pseudo @ part) @ (0.05 * (rest - q))
            stuck = free & (((q > mimic.HIGH - 0.01) & (step > 0))
                            | ((q < mimic.LOW + 0.01) & (step < 0)))
            if not stuck.any():
                break
            free &= ~stuck
        q = np.clip(q + np.clip(step * free, -0.2, 0.2), mimic.LOW, mimic.HIGH)
    return q


mimic.inverse = inverse          # the arm class uses this one from now on


class MultiArm(mimic.MimicArm):
    def show(self, kind, y):
        """Put an object on the simulated table."""
        info = KINDS[kind]
        obj = CollisionObject(id=kind, operation=CollisionObject.ADD)
        obj.header.frame_id = "world"
        obj.pose.position.x, obj.pose.position.y = mimic.DEPTH, y
        obj.pose.position.z = FLOOR
        obj.pose.orientation.w = 1.0
        for shape, sizes, height in info.parts:
            part = Pose()
            part.position.z = height
            part.orientation.w = 1.0
            obj.primitives.append(SolidPrimitive(type=shape, dimensions=list(sizes)))
            obj.primitive_poses.append(part)
        scene = PlanningScene()
        scene.world.collision_objects.append(obj)
        self.paint(scene, kind)
        self.apply(scene)

    @staticmethod
    def paint(scene, kind):
        paint = ObjectColor(id=kind)
        paint.color.r, paint.color.g, paint.color.b = KINDS[kind].colour
        paint.color.a = 1.0
        scene.object_colors.append(paint)

    def hide(self, name):
        scene = PlanningScene()
        scene.world.collision_objects.append(
            CollisionObject(id=name, operation=CollisionObject.REMOVE))
        self.apply(scene)

    def build(self):
        super().build()
        self.hide(base.GLASS)

    def hold(self, kind, on):
        """Attach the object to the hand, or put it back into the world."""
        item = AttachedCollisionObject(link_name=base.HAND)
        item.object.id = kind
        if on:
            item.touch_links = base.FINGERS
            item.object.operation = CollisionObject.ADD
        else:
            item.object.operation = CollisionObject.REMOVE
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


def room(a, b):
    """Smallest distance between two objects, so the open hand fits between."""
    return HAND_HALF + max(KINDS[a].half, KINDS[b].half) + 0.012


class MultiRobot(mimic.Robot):
    """Stages: FOLLOW -> REACH -> CARRY -> LOWER -> BACK -> FOLLOW ..."""

    def __init__(self, arm):
        super().__init__(arm)
        self.spots = {}            # object -> y on the simulated table
        self.pictured = {}         # object -> y in the picture at that time
        self.kind = None           # the object the arm works with
        self.in_hand = False
        # Written by the camera thread. held = name of the held object.
        self.held = None
        self.things = {}           # object -> (y, lift above the table)

    # ---------- where the objects stand in RViz ----------
    def layout(self, wishes):
        """Places for all objects: in the same order as in the picture, as near
        as possible to the wished places, and with room for the hand between."""
        order = sorted(wishes, key=wishes.get)
        if not order:
            return {}
        # Subtract the needed distances. Then "far enough apart" simply means
        # "not smaller than the one before", and groups can share an average.
        offset = np.cumsum([0.0] + [room(a, b) for a, b in zip(order, order[1:])])
        if offset[-1] > mimic.Y_LEFT - mimic.Y_RIGHT:
            raise base.Failed("Too many objects for the table.")
        groups = []
        for kind, off in zip(order, offset):
            groups.append([wishes[kind] - off, 1])
            while len(groups) > 1 and groups[-2][0] > groups[-1][0]:
                (v2, n2), (v1, n1) = groups.pop(), groups.pop()
                groups.append([(v1 * n1 + v2 * n2) / (n1 + n2), n1 + n2])
        values = np.concatenate([[v] * n for v, n in groups])
        values = np.clip(values, mimic.Y_RIGHT, mimic.Y_LEFT - offset[-1])
        return {k: float(v + off) for k, v, off in zip(order, values, offset)}

    def show_layout(self, places, but=None):
        for kind, y in places.items():
            if kind != but and abs(self.spots.get(kind, 9.0) - y) > 0.002:
                self.arm.show(kind, y)
                self.spots[kind] = y

    def update_table(self):
        """While the arm is free, the simulated objects follow the real ones."""
        things = dict(self.things)
        changed = False
        for kind in [k for k in self.spots if k not in things]:
            self.arm.hide(kind)
            del self.spots[kind], self.pictured[kind]
        for kind, (y, _) in things.items():
            if kind == self.held and kind in self.spots:
                continue
            if kind not in self.spots or abs(y - self.pictured[kind]) > 0.012:
                self.pictured[kind] = y
                changed = True
        if changed:
            self.show_layout(self.layout(self.pictured))

    follow_glass = update_table              # used while copying is stopped

    # ---------- the way over other objects ----------
    def route(self, y, z):
        """Next goal on the way to (y, z). If other objects stand in between,
        go up first, then across, and come down only behind them."""
        _, y_now, z_now = self.arm.tip()
        low, high = min(y, y_now), max(y, y_now)
        need, stop = 0.0, None
        for kind, spot in self.spots.items():
            if kind == self.kind:
                continue
            gap = HAND_HALF + KINDS[kind].half + 0.006
            if low < spot + gap and high > spot - gap:
                need = max(need, FLOOR + KINDS[kind].height + CLEAR
                           + KINDS[self.kind].grasp)
                edge = spot - gap if y > y_now else spot + gap
                before = (edge - y_now) * (1 if y > y_now else -1)
                if before >= 0 and (stop is None or before < abs(stop - y_now)):
                    stop = edge
                elif before < 0:
                    stop = y_now             # already above it
        if need == 0.0:
            return y, z
        if z_now < need - 0.004:
            return (stop if stop is not None else y_now), max(z, need)
        return y, max(z, need)

    def grasp_z(self):
        return FLOOR + KINDS[self.kind].grasp

    # ---------- keys ----------
    def begin(self):
        self.message = "Getting ready ..."
        if not self.in_hand:
            self.arm.get_ready()
            self.go("BACK")
        self.goal = self.arm.tip()
        self.active = True
        self.message = "Copying you"

    def let_go(self):
        self.arm.fingers(base.GRIPPER_OPEN)
        self.arm.hold(self.kind, False)
        self.in_hand = False
        self.spots[self.kind] = float(self.arm.tip()[1])
        self.go("BACK")

    def put_down_step(self):
        """One step towards the new place. True when the object stands there."""
        _, y, z = self.arm.tip()
        clear = FLOOR + max([KINDS[k].height for k in self.spots]) + CLEAR \
            + KINDS[self.kind].grasp
        if self.must_move and z < clear - 0.004:
            goal = (y, clear)                # go up, so the others can make room
        elif self.must_move:
            self.show_layout(self.plan, but=self.kind)
            self.must_move = False
            return False
        elif abs(y - self.target) > 0.006:
            goal = self.route(self.target, z)
        else:
            goal = (self.target, self.grasp_z())
        left = self.arm.step_to((mimic.DEPTH, *goal))
        self.blocked = self.blocked + 1 if left is None else 0
        if self.blocked > 60:
            raise base.Failed("Something is in the way of the arm.")
        return left is not None and left < 0.004 and goal[1] == self.grasp_z() \
            and abs(y - self.target) <= 0.006

    def choose_target(self):
        """Plan the new places of all objects, with this one at its new place."""
        if self.kind in self.things:
            self.pictured[self.kind] = self.things[self.kind][0]
        self.plan = self.layout(self.pictured)
        self.target = self.plan[self.kind]
        self.must_move = any(abs(self.spots[k] - y) > 0.002
                             for k, y in self.plan.items() if k != self.kind)

    def home(self):
        self.active = False
        self.message = "Going home ..."
        if self.in_hand:
            self.choose_target()
            self.go("LOWER")
            for _ in range(400):
                if self.put_down_step():
                    break
                time.sleep(self.arm.STEP)
            self.let_go()
            y, z = self.arm.tip()[1:]
            for _ in range(40):
                self.arm.step_to((mimic.DEPTH - base.GAP, y, z))
                time.sleep(self.arm.STEP)
        self.arm.go_home()
        self.go("FOLLOW")
        self.message = "Press SPACE to start copying"

    # ---------- one step, 20 times per second ----------
    def tick(self):
        arm, front = self.arm, mimic.DEPTH - base.GAP
        if self.stage == "FOLLOW":
            self.update_table()
            if self.held in self.spots:
                self.kind = self.held
                self.go("REACH")
            elif self.hand:
                self.goal = (front, *self.hand)
        if self.stage == "REACH":
            if self.held != self.kind and arm.tip()[0] < front + 0.02:
                self.go("FOLLOW")            # changed your mind: nothing taken
                return
            if time.monotonic() - self.since > 6.0:
                self.go("BACK")              # took too long: try again
                return
            spot, z = self.spots[self.kind], self.grasp_z()
            tip = arm.tip()
            lined_up = abs(tip[1] - spot) < 0.006 and abs(tip[2] - z) < 0.006
            self.goal = (mimic.DEPTH if lined_up or tip[0] > front + 0.01 else front,
                         spot, z)
        elif self.stage == "CARRY":
            if self.held == self.kind and self.kind in self.things:
                y, lift = self.things[self.kind]
                self.goal = (mimic.DEPTH, *self.route(
                    y, min(self.grasp_z() + lift, mimic.Z_TOP)))
            elif self.held != self.kind:
                self.choose_target()
                self.go("LOWER")
        elif self.stage == "BACK":
            self.goal = (front, *arm.tip()[1:])
        if self.stage == "LOWER":
            if self.put_down_step():
                self.let_go()
            return

        left = arm.step_to(self.goal)
        self.blocked = self.blocked + 1 if left is None else 0
        if self.blocked > 60 and self.stage in ("REACH", "BACK"):
            raise base.Failed("Something is in the way of the arm.")
        if left is None:
            return
        if self.stage == "REACH" and left < 0.006 and self.goal[0] == mimic.DEPTH:
            arm.hold(self.kind, True)
            arm.fingers(KINDS[self.kind].hold)
            self.in_hand = True
            self.go("CARRY")
        elif self.stage == "BACK" and (left < 0.01 or time.monotonic() - self.since > 2.0):
            self.go("FOLLOW")


# ========================= 3. Window and main loop =========================
def draw(view, eyes, robot, drag, taught, now):
    for kind, thing in eyes.things.items():
        if thing.box is None or not thing.seen(now):
            continue
        colour = (130, 130, 130) if thing.ignored else bgr(kind)
        shift = eyes.place(kind, now) - thing.middle()
        x1, y1, x2, y2 = (thing.box + np.tile(shift, 2)).astype(int)
        held = kind == eyes.held
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 6 if held else 2)
        label = kind + (" - HELD" if held else " (ignored)" if thing.ignored else "")
        mimic.write(view, label, max(x1, 8), max(y1 - 10, 130), 0.7,
                    (255, 255, 255) if held else colour)
    if now - eyes.hand_time < 0.3:
        dots = eyes.hand.dots.astype(int)
        for a, b in mimic.BONES:
            cv2.line(view, tuple(map(int, dots[a])), tuple(map(int, dots[b])),
                     (255, 255, 255), 2, cv2.LINE_AA)
    if drag:
        cv2.rectangle(view, drag[0], drag[1], (255, 255, 255), 2)
    mimic.write(view, robot.message if robot.active or "SPACE" not in robot.message
                else "ARM IS NOT COPYING.  " + robot.message, 14, 38, 0.9)
    there = [k for k, t in eyes.things.items() if t.seen(now) and not t.ignored]
    hand_ok = now - eyes.hand_time < 0.3
    working = mimic.STAGES[robot.stage].replace("the glass", str(robot.kind))
    mimic.write(view, f"I see: {', '.join(there) or 'nothing'}    "
                      f"Hand: {'seen' if hand_ok else 'NOT SEEN'}    "
                      f"Robot: {working if robot.active else 'waiting'}", 14, 80, 0.7)
    if not taught and not eyes.things["bag"].seen(now):
        mimic.write(view, "Bag not found? Drag the mouse around it", 14, 118, 0.7)
    mimic.write(view, "SPACE start/stop   H home   Q quit   click = ignore/use object",
                14, view.shape[0] - 18, 0.7)


def share(eyes, robot, area, now):
    """Give the robot thread the newest positions, in robot metres."""
    things, levels = {}, []
    for kind, thing in eyes.things.items():
        # Keep a hidden object for some seconds: a hand may be in front of it.
        if thing.ignored or thing.box is None or thing.rest is None or \
                (now - thing.time > FORGET and kind != eyes.held):
            continue
        place = eyes.place(kind, now)
        table = eyes.table if kind == eyes.held else mimic.middle(thing.rest)[1]
        levels.append(table)
        things[kind] = (area.y(place[0]),
                        max(0.0, float((table - place[1]) * area.metres)))
    robot.things = things
    if now - eyes.hand_time < 0.3:
        palm = eyes.hand.palm
        robot.hand = (area.y(palm[0]),
                      area.z(palm[1], np.mean(levels) if levels else palm[1]))
    else:
        robot.hand = None
    robot.held = eyes.held
    robot.alive = time.monotonic()


class Mouse:
    """Click = ignore or use an object. Drag = teach the bag."""

    def __init__(self, eyes, finder):
        self.eyes, self.finder = eyes, finder
        self.shrink, self.frame, self.start, self.drag = 1.0, None, None, None

    def __call__(self, event, u, v, *_):
        if self.frame is None or self.eyes.held:
            return
        height, width = self.frame.shape[:2]
        point = (int(np.clip(u / self.shrink, 0, width - 1)),
                 int(np.clip(v / self.shrink, 0, height - 1)))
        if event == cv2.EVENT_LBUTTONDOWN:
            self.start = point
        elif event == cv2.EVENT_MOUSEMOVE and self.start:
            self.drag = (self.start, point)
        elif event == cv2.EVENT_LBUTTONUP and self.start:
            (x1, y1), (x2, y2) = self.start, point
            self.start = self.drag = None
            if abs(x2 - x1) > 30 and abs(y2 - y1) > 30:
                self.finder.teach(self.frame, (min(x1, x2), min(y1, y2),
                                               max(x1, x2), max(y1, y2)))
                self.eyes.things["bag"] = Thing()
                print("I will remember this as the bag.")
            else:
                self.click(np.array(point, float))

    def click(self, point):
        now = time.monotonic()
        hit = [(np.prod(t.box[2:] - t.box[:2]), k) for k, t in self.eyes.things.items()
               if t.seen(now) and mimic.outside(point, t.box) == 0]
        if hit:                              # the smallest box under the mouse
            thing = self.eyes.things[min(hit)[1]]
            thing.ignored = not thing.ignored


def main():
    parser = argparse.ArgumentParser(description="Copy a person with several objects")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = Finder()
        hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=mimic.model_file(*mimic.HAND_MODEL)),
                running_mode=vision.RunningMode.VIDEO, num_hands=2,
                min_hand_detection_confidence=0.5, min_tracking_confidence=0.5))
        camera = mimic.open_camera(options.camera)
        arm = MultiArm()
        arm.connect()
        arm.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    eyes, robot = Eyes(), MultiRobot(arm)
    mouse = Mouse(eyes, finder)
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    cv2.setMouseCallback(WINDOW, mouse)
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
                mouse.shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                mouse.frame = frame.copy()
                picture = mimic.mp.Image(
                    image_format=mimic.mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                now = time.monotonic()
                finder.picture = (mouse.frame, now)
                last = max(last + 1, int((now - begin) * 1000))
                seen = hands.detect_for_video(picture, last)
                if finder.count != counted:
                    counted = finder.count
                    eyes.see_objects(finder.results, finder.taken, now)
                eyes.see_hands([mimic.Hand(a, b, width, height) for a, b in zip(
                    seen.hand_landmarks, seen.hand_world_landmarks)], now)
                eyes.think(now)
                share(eyes, robot, mimic.PictureMap(width), now)
                draw(frame, eyes, robot, mouse.drag, finder.lesson is not None, now)
                cv2.imshow(WINDOW, cv2.resize(
                    frame, None, fx=mouse.shrink, fy=mouse.shrink,
                    interpolation=cv2.INTER_AREA))
            key = ord(chr(cv2.waitKey(1) & 0xFF).lower())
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
