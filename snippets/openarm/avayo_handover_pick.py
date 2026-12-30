#!/usr/bin/env python3
"""AVAYO handover: the robot gives the bottle from one arm to the other.

Everything of avayo_dual_pick.py works as before (your right hand moves the
robot's right arm, your left hand its left arm). New:

  1. Give the bottle from one of your hands to the other. The robot does it too.
  2. Or press T: the robot does it alone, without your hands.

Keep this file in the same folder as avayo_pick_loop.py, avayo_mimic_pick.py,
avayo_multi_pick.py and avayo_dual_pick.py. Start RViz in Terminal 1 first. Then:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_handover_pick.py            (add  --camera 2  for another camera)

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import math
import os
import sys
import time

try:
    import avayo_dual_pick as dual        # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_dual_pick.py in the same folder as this file?")
import cv2
import numpy as np
from geometry_msgs.msg import Pose
from moveit_msgs.msg import AttachedCollisionObject, CollisionObject, PlanningScene
from shape_msgs.msg import SolidPrimitive

multi, mimic, base, KINDS = dual.multi, dual.mimic, dual.base, dual.KINDS

# ---------------- Settings (metres) ----------------
THING = "bottle"               # what is handed over (one hand under the other)
LOW, UPPER = 0.038, 0.125      # the two places where a hand can hold the bottle
MEET_X = 0.34                  # where the hands meet: in front of the robot ...
MEET_BOTTOM = 0.52             # ... with the bottom of the bottle at this height
MEET_TURN = math.radians(75)   # each hand turns this much towards the middle
WIDE = -0.50                   # the hands open wider for the handover
BACK_OFF = 0.09                # distance of the second hand before it takes it
# ---------------------------------------------------
# A taller bottle, so that two hands fit on it. The bag is held a little lower,
# because it must still fit over the taller bottle.
KINDS["bottle"] = multi.Kind((39,), (0.10, 0.75, 0.15),
                             [(multi.CYLINDER, (0.16, 0.025), 0.080)],
                             0.16, 0.025, LOW, -0.14)
KINDS["bag"] = multi.Kind((24, 26, 28), (0.90, 0.15, 0.35),
                          [(multi.BOX, (0.05, 0.08, 0.044), 0.022),
                           (multi.BOX, (0.012, 0.016, 0.068), 0.078)],
                          0.112, 0.040, 0.085, -0.02)
multi.CLEAR = 0.015
dual.WINDOW = "AVAYO handover"
STRAIGHT = mimic.FORWARD.copy()
GOOD_ELBOW = np.array([-0.34, 0.08, 0.08, 1.92, 0.10, 0.01, 0.04])   # 7 joints


# ================ 1. Eyes: notice that you change the hand ================
class PassingHands(dual.TwoHands):
    def __init__(self):
        super().__init__()
        self.close_since = [None, None]      # since when the free hand is at it

    def think(self, now):
        passed = [None, None]
        for giver in self.eyes:
            taker, side = giver.other, giver.side
            kind = giver.held
            if kind is None or taker.held is not None:
                self.close_since[side] = None
                continue
            thing = taker.things[kind]
            if taker.visible(now) and thing.seen(now) and \
                    thing.gap is not None and thing.gap < 0.7 * taker.size:
                first = self.close_since[side][0] if self.close_since[side] else now
                self.close_since[side] = (first, now)
            elif self.close_since[side] and now - self.close_since[side][1] > 0.8:
                self.close_since[side] = None      # two hands hide each other
            near = self.close_since[side]          # often, so wait a little
            mine = giver.things[kind]
            gone = mine.seen(now) and mine.far_count >= 2
            hidden = giver.lifted and now - giver.hand_time > 0.8
            in_air = giver.table - mine.middle()[1] > 0.6 * giver.size
            # A bottle does not float: if you let go of it in the air, your
            # other hand has it, even if the camera cannot see that hand.
            if not (gone and in_air) and not (
                    near and near[1] - near[0] > 0.3 and (gone or hidden)):
                continue
            table, floor, rest = giver.table, giver.floor, giver.things[kind].rest
            giver.drop()
            thing.rest = rest.copy()         # where it stood on the table
            taker.take(kind, True)
            taker.table, taker.floor, taker.lifted = table, floor, True
            taker.quiet.pop(kind, None)
            self.close_since[side] = None
            passed[side] = f"gives {kind} to the other hand"
        return [p or e for p, e in zip(passed, super().think(now))]


class PassingEyes(dual.HandEyes):
    def cost(self, hand, now, width):
        # While the other hand holds something, this hand may cross the middle.
        cost = super().cost(hand, now, width)
        over = (hand.palm[0] / width - 0.5) * (1 if self.side == 0 else -1)
        if self.held is None and self.other.held and over > 0.03 and \
                now - self.hand_time < 1.0:
            cost -= 3.0
        return cost


# ====================== 2. Robot: hand it over in the air ======================
class TurningArm(dual.SideArm):
    """An arm that can also turn its hand to the side."""

    def __init__(self, side, partner=None):
        super().__init__(side, partner)
        self.turn = 0.0            # direction of the hand; + = to the middle

    def step_to(self, goal, turn=0.0):
        """Like before, but position and direction change together."""
        now = self.tip()
        way = np.asarray(goal, float) - now
        distance, angle = np.linalg.norm(way), turn - self.turn
        speed = min(mimic.HAND_SPEED, 6.0 * distance)
        spin = min(1.5, 6.0 * abs(angle))
        part = 1.0
        if distance > 1e-4:
            part = min(part, speed * self.STEP / distance)
        if abs(angle) > 1e-3:
            part = min(part, spin * self.STEP / abs(angle))
        new_turn = self.turn + part * angle
        c, s = math.cos(new_turn), math.sin(new_turn)
        mimic.FORWARD = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ STRAIGHT
        wrist = now + part * way - base.FINGER_LENGTH * np.array([c, s, 0])
        q = multi.inverse(wrist, self.q, self.rest_pose)
        mimic.FORWARD = STRAIGHT
        change = np.abs(q - self.q).max()
        if change > 0.12:
            q = self.q + (q - self.q) * 0.12 / change
            new_turn = self.turn + part * angle * 0.12 / change
        if not self.is_safe(q):
            return None
        self.q, self.turn = q, new_turn
        self.send(self.arm_topic, list(base.JOINTS), q, 2 * self.STEP)
        return distance + 0.05 * abs(angle)

    def get_ready(self):
        """Always start with the same elbow position. MoveIt alone would choose
        another one each time, and some of them cannot reach the middle."""
        self.gripper(base.GRIPPER_OPEN)
        goal = np.array([mimic.DEPTH - base.GAP - base.FINGER_LENGTH,
                         -0.22, base.GLASS_Z + 0.05])
        q = GOOD_ELBOW
        for _ in range(10):
            q = multi.inverse(goal, q, GOOD_ELBOW)
        self.go_joints(q.tolist(), "Get ready")
        self.q = np.array(self.positions())
        self.rest_pose, self.turn = GOOD_ELBOW.copy(), 0.0

    def hold(self, kind, on):
        """Take the object exactly in the middle of the fingers. Otherwise a
        small error would grow with every handover."""
        if not on:
            super().hold(kind, on)
            return
        info = KINDS[kind]
        item = AttachedCollisionObject(link_name=self.link, touch_links=self.touch)
        obj = item.object
        obj.id, obj.operation = kind, CollisionObject.ADD
        obj.header.frame_id = self.link
        # Seen from the hand: -z points to the fingertips and x points up.
        obj.pose.position.x = -info.grasp
        obj.pose.position.z = -base.FINGER_LENGTH
        obj.pose.orientation.y = obj.pose.orientation.w = math.sqrt(0.5)
        for shape, sizes, height in info.parts:
            part = Pose()
            part.position.z = height
            part.orientation.w = 1.0
            obj.primitives.append(SolidPrimitive(type=shape, dimensions=list(sizes)))
            obj.primitive_poses.append(part)
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


class Part(multi.MultiRobot):
    """One arm of the robot. "forced" = the T key told it to take something."""

    forced = None

    @property
    def held(self):
        return self.forced or self.seen_held

    @held.setter
    def held(self, kind):
        self.seen_held = kind

    def let_go(self):
        super().let_go()
        if self.kind == THING:
            KINDS[THING].grasp = LOW


class GivingArms(dual.TwoArms):
    def __init__(self, arms):
        super().__init__(arms)
        self.parts = [Part(arm) for arm in arms]
        for part, twin in zip(self.parts, reversed(self.parts)):
            part.arm.sibling_spots = twin.spots
        self.job = None            # the handover that is running now
        self.parked = {}           # object -> (side, y, picture u or None)
        self.note = ""

    # ---------- small steps, so the camera and the keys keep working ----------
    def move(self, *goals):
        """Move one or both arms: (part, fingertip place, turn), ..."""
        blocked, start = 0, time.monotonic()
        while True:
            left = [part.arm.step_to(tip, turn) for part, tip, turn in goals]
            if all(d is not None and d < 0.004 for d in left):
                return
            blocked = blocked + 1 if None in left else 0
            if blocked > 80 or time.monotonic() - start > 20.0:
                raise base.Failed("The arms cannot reach the handover place.")
            yield

    @staticmethod
    def pause(seconds):
        for _ in range(int(seconds / mimic.MimicArm.STEP)):
            yield

    def handover(self, giver, taker):
        """The whole handover. Both arms use "right arm" numbers here, so the
        middle of the table is y = 0 for both."""
        self.message = f"Giving the {THING} to the {self.name(taker)} arm"
        print(f"{self.message} ...")
        if taker.in_hand:                    # the other hand must be empty
            taker.choose_target()
            while not taker.put_down_step():
                yield
            taker.let_go()
        info = KINDS[THING]
        hold_1 = info.grasp
        hold_2 = UPPER if hold_1 < 0.5 * (LOW + UPPER) else LOW
        z_1, z_2 = MEET_BOTTOM + hold_1, MEET_BOTTOM + hold_2
        meet = np.array([MEET_X, 0.0, 0.0])
        ahead = np.array([math.cos(MEET_TURN), math.sin(MEET_TURN), 0.0])
        up = np.array([0.0, 0.0, 1.0])
        over = MEET_BOTTOM + LOW             # high enough to pass all objects
        # 1. Straight up, over all other objects. High AND close to the body is
        #    not possible for the arm, so the taker then goes outside first.
        taker_x, taker_y, _ = taker.arm.tip()
        yield from self.move(
            (giver, (mimic.DEPTH, giver.arm.tip()[1], z_1), 0.0),
            (taker, (taker_x, taker_y, over), 0.0))
        yield from self.move((taker, (MEET_X, -0.20, z_2), 0.0))
        # 2. Giver to the middle; taker waits beside it with an open hand
        taker.arm.fingers(WIDE)
        yield from self.move((giver, meet + z_1 * up, MEET_TURN),
                             (taker, meet + z_2 * up - BACK_OFF * ahead, MEET_TURN))
        # 3. Taker goes forward and closes. For a moment both hold it
        yield from self.move((taker, meet + z_2 * up, MEET_TURN))
        taker.arm.fingers(info.hold)
        yield from self.pause(0.5)
        # 4. Only now the giver opens
        giver.arm.fingers(WIDE)
        yield from self.pause(0.5)
        giver.arm.hold(THING, False)
        info.grasp = hold_2
        taker.arm.hold(THING, True)
        giver.in_hand, taker.in_hand, taker.kind = False, True, THING
        for table in (giver.spots, giver.pictured):
            table.pop(THING, None)
        taker.spots[THING] = taker.pictured[THING] = -0.5 * (dual.INNER + dual.OUTER)
        # 5. Apart again
        yield from self.move((giver, meet + z_1 * up - BACK_OFF * ahead, MEET_TURN))
        yield from self.move((giver, (MEET_X, -0.20, over), 0.0),
                             (taker, (mimic.DEPTH, -0.17, z_2), 0.0))
        giver.arm.fingers(base.GRIPPER_OPEN)
        giver.go("BACK")
        giver.goal = tuple(giver.arm.tip())
        taker.go("CARRY")
        taker.goal = tuple(taker.arm.tip())
        self.message = "Copying you"

    def alone(self, giver, taker):
        """T key: the robot takes the bottle itself, then hands it over."""
        self.message = f"Taking the {THING} with the {self.name(giver)} arm"
        giver.forced = THING
        try:
            start = time.monotonic()
            while not giver.in_hand:
                if time.monotonic() - start > 12.0:
                    raise base.Failed(f"The arm could not take the {THING}.")
                giver.tick()
                taker.tick()
                yield
            yield from self.handover(giver, taker)
        finally:
            giver.forced = None
        # Your real bottle did not move. Until you move it, RViz keeps the
        # simulated one on the new side.
        self.parked[THING] = (self.parts.index(taker), -0.20, None)
        yield from self.pause(0.5)

    def name(self, part):
        return dual.NAMES[self.parts.index(part)]

    # ---------- keys and main loop ----------
    def start_alone(self):
        self.note = ""
        owner = [p for p in self.parts if THING in p.spots]
        if not self.active:
            self.note = "Press SPACE first, then T"
        elif self.job is not None:
            pass
        elif any(p.seen_held == THING for p in self.parts):
            self.note = f"You hold the {THING}: give it to your other hand"
        elif not owner:
            self.note = f"I do not see a {THING}"
        elif any(p.in_hand or p.stage != "FOLLOW" for p in self.parts):
            self.note = "The arms are busy. Try again in a moment"
        else:
            taker = self.parts[1 - self.parts.index(owner[0])]
            self.job = self.alone(owner[0], taker)

    def command(self, wish):
        if wish == "handover":
            self.start_alone()
            return
        self.note = ""
        if self.job is not None and wish == "start":
            self.active, self.message = True, "Going on"
            return
        if self.job is not None and wish == "home":
            for _ in self.job:               # finish it, then go home
                time.sleep(mimic.MimicArm.STEP)
            self.job = None
        super().command(wish)

    def round(self):
        """One step of everything, 20 times per second."""
        if self.job is None:
            for giver, taker in zip(self.parts, reversed(self.parts)):
                if giver.in_hand and giver.kind == THING and \
                        taker.seen_held == THING:
                    self.job = self.handover(giver, taker)
        if self.job is not None:
            try:
                next(self.job)
            except StopIteration:
                self.job = None
                self.message = "Copying you"
            except base.Failed:
                self.job = None
                raise
        else:
            for part in self.parts:
                part.tick()

    def run(self):
        for part in self.parts:
            part.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish:
                    self.command(wish)
                elif self.active and start - self.alive < 0.5:
                    self.round()
                elif not self.active and self.job is None:
                    for part in self.parts:
                        if part.stage == "FOLLOW":
                            part.update_table()
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            time.sleep(max(0.0, mimic.MimicArm.STEP - (time.monotonic() - start)))


# ========================= 3. Small changes in the window =========================
class ParkingSharer(dual.Sharer):
    """Keeps the bottle on the new side after the robot moved it alone."""

    def share(self, now, width):
        parked = self.robot.parked.get(THING)
        if parked:
            side, y, first = parked
            thing = self.hands.things[THING]
            if self.hands.held == THING or thing.box is None:
                self.robot.parked.pop(THING, None)
                parked = None
            else:
                u = thing.middle()[0]
                if first is None:
                    self.robot.parked[THING] = (side, y, u)
                elif abs(u - first) > 0.04 * width:      # you moved the real one
                    self.robot.parked.pop(THING, None)
                    parked = None
        self.fixed = parked
        super().share(now, width)
        if parked and THING in self.robot.parts[side].things:
            self.robot.parts[side].things[THING] = (y, 0.0)

    fixed = None

    def choose_side(self, kind, u, width):
        if kind == THING and self.fixed:
            return self.fixed[0]
        return super().choose_side(kind, u, width)


def draw(view, hands, robot, *rest):
    old_draw(view, hands, robot, *rest)
    height = view.shape[0]
    mimic.write(view, f"T = robot gives the {THING} to its other arm",
                14, height - 94, 0.7, (120, 255, 255))
    if robot.note:
        mimic.write(view, robot.note, 14, 156, 0.8, (120, 255, 255))


def wait_key(delay):
    """The T key is handled here; all other keys go on to the main loop."""
    key = old_wait_key(delay)
    if key & 0xFF in (ord("t"), ord("T")) and GivingArms.now is not None:
        GivingArms.now.wish = "handover"
        return -1
    return key


GivingArms.now = None


def make_arms(arms):
    GivingArms.now = GivingArms(arms)
    return GivingArms.now


old_draw, old_wait_key = dual.draw, cv2.waitKey
dual.HandEyes = PassingEyes
dual.TwoHands = PassingHands
dual.SideArm = TurningArm
dual.TwoArms = make_arms
dual.Sharer = ParkingSharer
dual.draw = draw
cv2.waitKey = wait_key

if __name__ == "__main__":
    code = dual.main()
    sys.stdout.flush()
    os._exit(code)       # the camera models can hang on a normal exit
