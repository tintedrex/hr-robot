#!/usr/bin/env python3
"""AVAYO dual pick: both of your hands, both arms of the simulated OpenArm 2.0.

Your right hand moves the robot's right arm, your left hand its left arm, at
the same time. Example: phone in your right hand and bottle in your left hand:
the robot's right arm carries the phone and its left arm carries the bottle.

Keep this file in the same folder as avayo_pick_loop.py, avayo_mimic_pick.py
and avayo_multi_pick.py. Start the robot (RViz) in Terminal 1 first. Then:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_dual_pick.py                (add  --camera 2  for another camera)

The camera picture is NOT mirrored: your right hand is on the left side of the
picture, exactly where RViz shows the robot's right arm from the front.
Prefer a mirror?  Add  --mirror  (then your right hand moves the LEFT arm).

In the camera window:
    SPACE = start/stop copying    H = home    Q = quit
    drag the mouse around your bag  = teach the program how your bag looks
    click on an object              = ignore it, click again = use it

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import os
import sys
import threading
import time

try:
    import avayo_multi_pick as multi      # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Is avayo_multi_pick.py in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from control_msgs.action import FollowJointTrajectory
from mediapipe.tasks.python import BaseOptions, vision
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, Constraints, JointConstraint,
    PlanningScene, RobotState)
from moveit_msgs.srv import GetPositionIK, GetStateValidity
from rclpy.action import ActionClient
from rclpy.signals import SignalHandlerOptions
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

mimic, base, KINDS = multi.mimic, multi.base, multi.KINDS

# ---------------- Settings (metres) ----------------
OUTER, INNER = 0.37, 0.07      # each arm works between these distances from the
#                                middle of the table, so the arms never meet
PICTURE_PART = 0.85            # this much of the picture width = the whole table
UP = 0.7                       # how much of your lifting the robot copies
# ---------------------------------------------------
mimic.Y_RIGHT, mimic.Y_LEFT = -OUTER, -INNER
base.TABLE_SIZE = (0.46, 1.00, 0.03)
base.TABLE_CENTRE = (0.43, 0.0)
base.SPOT_A = (mimic.DEPTH, -0.22)
WINDOW = "AVAYO dual pick"
NAMES = ("right", "left")      # side 0 and side 1 of the robot


# ==================== 1. Eyes: two hands, many objects ====================
class HandEyes(multi.Eyes):
    """Watches one hand. The rules for gripping and letting go are the same as
    in avayo_multi_pick.py. New: it leaves the objects of the other hand alone."""

    def __init__(self, side):
        super().__init__()
        self.side = side
        self.other = None
        self.quiet = {}            # object -> time until it may be taken again
        self.floor = None          # height of the hand when it took the object
        self.lifted = False        # the hand has been clearly higher since then
        self.landing = None        # where the hand came down again

    def visible(self, now):
        return now - self.hand_time < 0.25

    def not_mine(self, kind, thing, now, width):
        if kind == self.other.held:
            self.quiet[kind] = now + 1.5     # also a short time after letting go
            return True
        if now < self.quiet.get(kind, 0.0):
            return True
        if not self.visible(now) and thing.box is not None:
            # My hand is not visible. I may still notice that an object on my
            # side moves, but not if the other hand is the one moving it.
            u = thing.middle()[0]
            if (u < width / 2) != (self.side == 0):
                return True
            if self.other.visible(now) and self.other.held is None and \
                    mimic.outside(self.other.hand.palm, thing.box) < 1.2 * self.size:
                return True
        return False

    def candidate(self, now, hand):
        saved = {}
        for kind, thing in self.things.items():
            if kind != self.held and self.not_mine(kind, thing, now, self.width):
                saved[kind] = thing.ignored
                thing.ignored = True
                if thing.box is not None:
                    thing.rest = thing.box.copy()
        try:
            return super().candidate(now, hand)
        finally:
            for kind, value in saved.items():
                self.things[kind].ignored = value

    def take(self, kind, sure):
        super().take(kind, sure)
        self.floor = self.landing = None
        self.lifted = False

    def think(self, now):
        """While the hand hides the object, the object cannot tell us that it
        was put down. Then the way of the hand tells it: up, down, and away."""
        if self.held is None or not self.visible(now):
            return super().think(now)
        palm = self.hand.palm
        if self.floor is None:
            self.floor = palm[1]
        self.floor = max(self.floor, palm[1])
        height = self.floor - palm[1]
        if height > 1.0 * self.size:
            self.lifted = True
        elif self.lifted and height < 0.5 * self.size:
            self.landing = palm
        thing = self.things[self.held]
        if thing.seen(now):
            return super().think(now)
        gone = self.landing is not None and self.hand.bend < 40 and \
            np.linalg.norm(palm - self.landing) > 1.3 * self.size
        slid = now - thing.time > 8.0 and self.hand.bend < 20
        if not (gone or slid):
            self.since_away = None
            return None
        self.since_away = self.since_away or now
        if now - self.since_away < 0.4:
            return None
        name = self.held
        self.drop()
        return f"let go {name}"

    def cost(self, hand, now, width):
        """How badly this hand fits to me (small = it is probably my hand)."""
        size = max(self.size, 30.0)
        if now - self.hand_time < 1.0:
            distance = np.linalg.norm(hand.palm - self.hand.palm) / size
        elif self.held and self.things[self.held].box is not None:
            distance = 0.5 + np.linalg.norm(
                hand.palm - self.things[self.held].middle()) / size
        else:
            distance = 1.5
        if self.held:
            return distance if distance < 4.0 else 1000.0
        # An empty hand belongs to the side where it is.
        over = (hand.palm[0] / width - 0.5) * (1 if self.side == 0 else -1)
        return distance + (3.0 if over > 0.03 else 0.0)


class TwoHands:
    """Gives each visible hand to the right pair of eyes."""

    def __init__(self):
        self.eyes = [HandEyes(0), HandEyes(1)]
        self.eyes[0].other, self.eyes[1].other = self.eyes[1], self.eyes[0]

    @property
    def things(self):
        return self.eyes[0].things

    @property
    def held(self):
        return self.eyes[0].held or self.eyes[1].held

    def of(self, kind):
        """The eyes that know best where this object is."""
        return self.eyes[1] if self.eyes[1].held == kind else self.eyes[0]

    def see_objects(self, results, taken, now):
        for eyes in self.eyes:
            eyes.see_objects(results, taken, now)

    def see_hands(self, hands, now, width):
        a, b = self.eyes
        a.width = b.width = width
        given = [[], []]
        if len(hands) == 1:
            costs = [e.cost(hands[0], now, width) for e in self.eyes]
            if min(costs) < 1000.0:
                given[int(costs[1] < costs[0])] = hands
        elif len(hands) >= 2:
            h, k = hands[:2]
            straight = a.cost(h, now, width) + b.cost(k, now, width)
            crossed = a.cost(k, now, width) + b.cost(h, now, width)
            pair = (h, k) if straight <= crossed else (k, h)
            for side, hand in enumerate(pair):
                if self.eyes[side].cost(hand, now, width) < 1000.0:
                    given[side] = [hand]
        for eyes, mine in zip(self.eyes, given):
            eyes.see_hands(mine, now)

    def think(self, now):
        return [e.think(now) for e in self.eyes]


# ======================= 2. Robot: a right and a left arm =======================
class SideArm(multi.MultiArm):
    """One arm. The left arm is an exact mirror of the right one, so all the
    maths is done for a right arm (y < 0), and only here it is mirrored:
        y -> -y,  and the joints 1, 2, 3, 5, 6, 7 turn the other way."""

    def __init__(self, side, partner=None):
        if partner is None:
            super().__init__()
        else:                      # use the same ROS 2 node and services
            self.__dict__.update(partner.__dict__)
            self.q = self.rest_pose = None
        name = NAMES[side]
        self.flip = 1.0 if side == 0 else -1.0
        self.signs = np.ones(7) if side == 0 else np.array([-1, -1, -1, 1, -1, -1, -1.0])
        self.group = f"{name}_arm"
        self.link = f"openarm_{name}_ee_base_link"
        self.touch = [self.link, f"openarm_{name}_ee_link1", f"openarm_{name}_ee_link2"]
        self.names = [f"openarm_{name}_joint{i}" for i in range(1, 8)]
        self.finger = f"openarm_{name}_finger_joint1"
        self.sibling_spots = {}
        self.arm_topic = self.node.create_publisher(
            JointTrajectory, f"/{name}_joint_trajectory_controller/joint_trajectory", 1)
        self.finger_topic = self.node.create_publisher(
            JointTrajectory, f"/{name}_gripper_controller/joint_trajectory", 1)
        self.gripper_action = ActionClient(
            self.node, FollowJointTrajectory,
            f"/{name}_gripper_controller/follow_joint_trajectory")

    # ---------- joints ----------
    def positions(self):
        for _ in range(5):
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return [float(s * self.joints[j]) for s, j in zip(self.signs, self.names)]

    def state(self, joints):
        state = RobotState(is_diff=True)
        state.joint_state.name = list(self.names)
        state.joint_state.position = [float(v) for v in self.signs * np.array(joints)]
        return state

    def is_safe(self, q):
        request = GetStateValidity.Request(robot_state=self.state(q),
                                           group_name=self.group)
        return self.call(self.check, request).valid

    def solve_ik(self, pose, seed):
        request = GetPositionIK.Request()
        q = request.ik_request
        q.group_name, q.ik_link_name = self.group, self.link
        q.avoid_collisions = True
        q.timeout.nanosec = 200_000_000
        q.robot_state = self.state(seed)
        q.pose_stamped.header.frame_id = "world"
        q.pose_stamped.pose = multi.base.shifted(pose)
        q.pose_stamped.pose.position.y *= self.flip
        answer = self.call(self.ik, request)
        if answer.error_code.val != base.SUCCESS:
            return None
        found = dict(zip(answer.solution.joint_state.name,
                         answer.solution.joint_state.position))
        return [float(s * found[j]) for s, j in zip(self.signs, self.names)]

    def go_joints(self, joints, name):
        goal = MoveGroup.Goal()
        r = goal.request
        r.group_name = self.group
        r.num_planning_attempts = 5
        r.allowed_planning_time = 5.0
        r.max_velocity_scaling_factor = r.max_acceleration_scaling_factor = base.SPEED
        r.start_state.is_diff = True
        r.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=j, position=float(v), weight=1.0,
                            tolerance_above=0.001, tolerance_below=0.001)
            for j, v in zip(self.names, self.signs * np.array(joints))])]
        for _ in range(10):
            if self.run(self.move, goal).error_code.val == base.SUCCESS:
                return
        raise base.Failed(f"{name}: no safe path found.")

    def send(self, topic, names, values, seconds):
        if topic is self.finger_topic:
            names, values = [self.finger], [self.flip * values[0]]
        else:
            names, values = list(self.names), self.signs * np.array(values)
        super().send(topic, names, values, seconds)

    def gripper(self, value):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [self.finger]
        point = JointTrajectoryPoint(positions=[self.flip * value])
        point.time_from_start.sec = 1
        goal.trajectory.points = [point]
        if self.run(self.gripper_action, goal).error_code != 0:
            raise base.Failed("The gripper did not move.")

    # ---------- objects ----------
    def show(self, kind, y):
        super().show(kind, self.flip * y)

    def hide(self, name):
        if name not in self.sibling_spots:   # the other arm may have it now
            super().hide(name)

    def hold(self, kind, on):
        item = AttachedCollisionObject(link_name=self.link)
        item.object.id = kind
        item.object.operation = CollisionObject.ADD if on else CollisionObject.REMOVE
        if on:
            item.touch_links = self.touch
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.paint(scene, kind)
        self.apply(scene)


class TwoArms(threading.Thread):
    """Moves both arms, 20 times per second."""

    def __init__(self, arms):
        super().__init__(daemon=True)
        self.parts = [multi.MultiRobot(arm) for arm in arms]
        for part, twin in zip(self.parts, reversed(self.parts)):
            part.arm.sibling_spots = twin.spots
        self.quit = self.active = False
        self.wish = ""
        self.alive = 0.0
        self.message = "Press SPACE to start copying"
        self.period = 0.05         # measured time per round

    def command(self, wish):
        self.active = False
        if wish == "start":
            self.message = "Getting ready ..."
            for part in self.parts:
                part.begin()
            self.message, self.active = "Copying you", True
        elif wish == "stop":
            self.message = "STOPPED. SPACE = continue, H = home"
        elif wish == "home":
            self.message = "Going home ..."
            for part in self.parts:
                part.home()
            self.message = "Press SPACE to start copying"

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
                    for part in self.parts:
                        part.tick()
                elif not self.active:
                    for part in self.parts:
                        if part.stage == "FOLLOW":
                            part.update_table()
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            used = time.monotonic() - start
            self.period = 0.95 * self.period + 0.05 * max(used, mimic.MimicArm.STEP)
            time.sleep(max(0.0, mimic.MimicArm.STEP - used))


# ========================= 3. Window and main loop =========================
class Sharer:
    """Turns picture places into robot places and gives them to the arms."""

    def __init__(self, hands, robot):
        self.hands, self.robot = hands, robot
        self.side = {}             # object -> 0 (right arm) or 1 (left arm)

    def choose_side(self, kind, u, width):
        for eyes in self.hands.eyes:
            if eyes.held == kind:
                return eyes.side
        old = self.side.get(kind)
        if old is not None:
            part = self.robot.parts[old]
            if part.kind == kind and part.stage != "FOLLOW":
                return old         # the arm is still busy with it
            if abs(u / width - 0.5) < 0.02:
                return old         # exactly in the middle: do not jump around
        return 0 if u < width / 2 else 1

    def share(self, now, width):
        metres = 2 * OUTER / (PICTURE_PART * width)

        def across(u, side):       # always as if it were the right arm
            y = (u - width / 2) * metres * (1 if side == 0 else -1)
            return float(np.clip(y, -OUTER, -INNER))

        things, levels = [{}, {}], []
        for kind in KINDS:
            eyes = self.hands.of(kind)
            thing = eyes.things[kind]
            held = kind == eyes.held
            if thing.ignored or thing.box is None or thing.rest is None or \
                    (now - thing.time > multi.FORGET and not held):
                self.side.pop(kind, None)
                continue
            u, v = eyes.place(kind, now)
            side = self.side[kind] = self.choose_side(kind, u, width)
            table = eyes.table if held else mimic.middle(thing.rest)[1]
            levels.append(table)
            things[side][kind] = (across(u, side),
                                  max(0.0, float((table - v) * metres * UP)))
        for part, eyes in zip(self.robot.parts, self.hands.eyes):
            part.things = things[eyes.side]
            part.held = eyes.held
            part.hand = None
            if eyes.visible(now):
                u, v = eyes.hand.palm
                level = np.mean(levels) if levels else v
                z = base.GLASS_Z + (level - v) * metres * UP
                part.hand = (across(u, eyes.side),
                             float(np.clip(z, base.GLASS_Z, mimic.Z_TOP)))
        self.robot.alive = time.monotonic()


HAND_COLOURS = ((255, 255, 0), (255, 0, 255))      # right arm, left arm


def draw(view, hands, robot, drag, taught, now):
    height, width = view.shape[:2]
    cv2.line(view, (width // 2, 130), (width // 2, height - 60), (200, 200, 200), 1)
    for kind in KINDS:
        eyes = hands.of(kind)
        thing = eyes.things[kind]
        held = kind == eyes.held
        if thing.box is None or not (thing.seen(now) or held):
            continue
        colour = (130, 130, 130) if thing.ignored else multi.bgr(kind)
        shift = eyes.place(kind, now) - thing.middle()
        x1, y1, x2, y2 = (thing.box + np.tile(shift, 2)).astype(int)
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 6 if held else 2)
        label = kind + (" - HELD" if held else " (ignored)" if thing.ignored else "")
        mimic.write(view, label, max(x1, 8), max(y1 - 10, 150), 0.7,
                    (255, 255, 255) if held else colour)
    for eyes in hands.eyes:
        if eyes.visible(now):
            dots = eyes.hand.dots.astype(int)
            for a, b in mimic.BONES:
                cv2.line(view, tuple(map(int, dots[a])), tuple(map(int, dots[b])),
                         HAND_COLOURS[eyes.side], 2, cv2.LINE_AA)
    if drag:
        cv2.rectangle(view, drag[0], drag[1], (255, 255, 255), 2)
    waiting = not robot.active and "SPACE" in robot.message
    mimic.write(view, ("ARMS ARE NOT COPYING.  " if waiting else "") + robot.message,
                14, 38, 0.9)
    there = [k for k in KINDS if hands.things[k].seen(now)
             and not hands.things[k].ignored]
    mimic.write(view, f"I see: {', '.join(there) or 'nothing'}", 14, 80, 0.7)
    for part, eyes, x in zip(robot.parts, hands.eyes, (14, width // 2 + 14)):
        work = mimic.STAGES[part.stage].replace("the glass", str(part.kind)) \
            if robot.active else "waiting"
        if robot.active and part.stage == "FOLLOW" and not eyes.visible(now):
            work = "no hand seen"
        mimic.write(view, f"ROBOT {NAMES[eyes.side].upper()} ARM: {work}", x, 118, 0.7,
                    HAND_COLOURS[eyes.side])
    if not taught and not hands.things["bag"].seen(now):
        mimic.write(view, "Bag not found? Drag the mouse around it",
                    14, height - 56, 0.7)
    mimic.write(view, "SPACE start/stop   H home   Q quit   click = ignore/use object",
                14, height - 18, 0.7)


class Mouse(multi.Mouse):
    def __call__(self, *event):
        before = self.eyes.things["bag"]
        super().__call__(*event)
        first, second = self.eyes.eyes
        if first.things["bag"] is not before:         # a new bag was taught
            second.things["bag"] = multi.Thing()
        for kind, thing in first.things.items():
            second.things[kind].ignored = thing.ignored


def main():
    parser = argparse.ArgumentParser(description="Copy both hands with both arms")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    parser.add_argument("--mirror", action="store_true",
                        help="mirror picture: your right hand moves the left arm")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = multi.Finder()
        tracker = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=BaseOptions(
                    model_asset_path=mimic.model_file(*mimic.HAND_MODEL)),
                running_mode=vision.RunningMode.VIDEO, num_hands=2,
                min_hand_detection_confidence=0.5, min_tracking_confidence=0.5))
        camera = mimic.open_camera(options.camera)
        right = SideArm(0)
        right.connect()
        left = SideArm(1, partner=right)
        if not left.gripper_action.wait_for_server(timeout_sec=20.0):
            raise base.Failed("The left arm is not ready. Restart Terminal 1.")
        right.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    hands, robot = TwoHands(), TwoArms([right, left])
    sharer, mouse = Sharer(hands, robot), Mouse(hands, finder)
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
                if options.mirror:
                    frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                mouse.shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                mouse.frame = frame.copy()
                picture = mimic.mp.Image(
                    image_format=mimic.mp.ImageFormat.SRGB,
                    data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                now = time.monotonic()
                finder.picture = (mouse.frame, now)
                last = max(last + 1, int((now - begin) * 1000))
                seen = tracker.detect_for_video(picture, last)
                if finder.count != counted:
                    counted = finder.count
                    hands.see_objects(finder.results, finder.taken, now)
                hands.see_hands([mimic.Hand(a, b, width, height) for a, b in zip(
                    seen.hand_landmarks, seen.hand_world_landmarks)], now, width)
                hands.think(now)
                sharer.share(now, width)
                draw(frame, hands, robot, mouse.drag, finder.lesson is not None, now)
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
