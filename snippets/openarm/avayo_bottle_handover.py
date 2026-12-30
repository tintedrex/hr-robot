#!/usr/bin/env python3
"""AVAYO bottle handover: one bottle, two arms, nothing else.

The webcam follows only your bottle, not your hands.
  - Lift the bottle: the robot arm on that side lifts its bottle too.
  - Move it over the middle to the other side: the robot gives the bottle from
    one arm to the other, once.
  - Put it down: the robot puts it down.
  - Or leave it on the desk and press T: the robot hands it over alone.

While the robot copies you, the bottle in RViz moves only when an arm carries it.

Keep this file in the same folder as the other avayo_*pick.py files.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_bottle_handover.py          (add  --camera 2  for another camera)

SIMULATION ONLY. Never use this on real arms: it has not been tested for that.
"""

import argparse
import os
import sys
import time

try:
    import avayo_handover_pick as give    # also switches to the right Python
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "Are all avayo_*pick.py files in the same folder as this file?")
import cv2
import numpy as np
import rclpy
from rclpy.signals import SignalHandlerOptions

dual, multi, mimic, base = give.dual, give.multi, give.mimic, give.base
THING, KINDS = give.THING, give.KINDS
for other in [k for k in KINDS if k != THING]:
    del KINDS[other]                      # only the bottle

# ---------------- Settings ----------------
MIDDLE = 0.07        # the bottle must be this far over the middle (part of width)
CROSS_TIME = 0.6     # ... for this many seconds, before the robot hands it over
LIFT = 0.20          # lifted = this part of its own height above the table
NEW_SCORE, KEEP_SCORE = 0.40, 0.18     # detector confidence: first time, later
# ------------------------------------------
multi.MIN_SCORE.clear()
multi.MIN_SCORE[THING] = KEEP_SCORE
WINDOW = "AVAYO bottle handover"
NAMES = dual.NAMES


# ============================ 1. Eye: the bottle ============================
class BottleEye:
    """Follows one bottle in the picture."""

    def __init__(self):
        self.box = None
        self.time = -99.0          # last time it was seen
        self.wish = None           # the person clicked here
        self.jumps = 0
        self.path = []             # (time, u, bottom)
        self.height = None         # height of the bottle in pixels
        self.table = None          # bottom of the bottle when it stands
        self.side = None           # 0 = robot's right arm, 1 = left arm
        self.cross = None          # since when it is over the middle

    def choose(self, point):
        self.__init__()
        self.wish = np.array(point, float)

    def see(self, results, now, width):
        found = [r for r in results if r[0] == THING]
        if self.wish is not None:
            found = [r for r in found if mimic.outside(self.wish, r[2]) < 40]
        fresh = self.box is None or now - self.time > 4.0
        if fresh:
            found = [r for r in found if r[1] > NEW_SCORE]
            if not found:
                return
            box = max(found, key=lambda r: r[1] * (r[2][3] - r[2][1]))[2]
        else:
            here = mimic.middle(self.box)
            tall = self.box[3] - self.box[1]

            def distance(r):
                return np.linalg.norm(mimic.middle(r[2]) - here)
            near = [r for r in found if distance(r) < 1.2 * tall]
            if near:
                self.jumps = 0
                box = min(near, key=lambda r: distance(r) - 0.5 * tall * r[1])[2]
            else:                          # seen far away: only believe it if
                found = [r for r in found if r[1] > NEW_SCORE]  # it stays there
                self.jumps = self.jumps + 1 if found else 0
                if self.jumps < 5:
                    return
                self.jumps = 0
                box = max(found, key=lambda r: r[1])[2]
        self.wish = None
        if not fresh and now - self.time < 1.0 and \
                np.linalg.norm(mimic.middle(box) - mimic.middle(self.box)) \
                < 0.10 * (box[3] - box[1]):
            box = 0.6 * self.box + 0.4 * box                    # less shaking
        self.box, self.time = box, now
        u, bottom = (box[0] + box[2]) / 2, box[3]
        self.path = [p for p in self.path if now - p[0] < 1.0] + [(now, u, bottom)]
        tall = box[3] - box[1]
        if self.height is None:
            self.height, self.table = tall, bottom
        if self.still():
            above = self.table - bottom
            if above < 0.35 * self.height or self.still(0.03, 4.0):
                # It stands on the desk (or on a book): this is the table now.
                self.table = 0.8 * self.table + 0.2 * bottom
                self.height = 0.8 * self.height + 0.2 * tall
        self.watch_side(u, now, width)

    def still(self, part=0.12, seconds=0.6):
        if seconds > 0.9:
            # A hand always shakes a little; a table does not.
            self.calm = getattr(self, "calm", None)
            if not self.still(part):
                self.calm = None
                return False
            self.calm = self.calm or self.path[-1][0]
            return self.path[-1][0] - self.calm > seconds
        if len(self.path) < 3 or self.path[-1][0] - self.path[0][0] < seconds:
            return False
        return np.ptp(np.array(self.path)[:, 1:], axis=0).max() < part * self.height

    def watch_side(self, u, now, width):
        over = u / width - 0.5
        if self.side is None:
            self.side = int(over > 0)
        elif over * (1 if self.side == 0 else -1) > MIDDLE:
            self.cross = self.cross or now
            if now - self.cross > CROSS_TIME:
                self.side, self.cross = 1 - self.side, None
        else:
            self.cross = None

    def lifted(self):
        return self.table - self.box[3] > LIFT * self.height

    def want(self, width):
        """What the robot should do: (side, y, height above table, lifted, still, u).
        y is always written as for the right arm (negative)."""
        metres = 2 * dual.OUTER / (dual.PICTURE_PART * width)
        u = (self.box[0] + self.box[2]) / 2
        y = (u - width / 2) * metres * (1 if self.side == 0 else -1)
        lift = max(0.0, float(self.table - self.box[3]) * metres * dual.UP)
        return (self.side, float(np.clip(y, -dual.OUTER, -dual.INNER)), lift,
                self.lifted(), self.still(), u)


# ========================= 2. Robot: one owner at a time =========================
class QuietPart(give.Part):
    """An arm that never moves the bottle without carrying it."""

    def update_table(self):
        pass

    follow_glass = update_table


class BottleArms(give.GivingArms):
    def __init__(self, arms):
        super().__init__(arms)
        self.parts = [QuietPart(arm) for arm in arms]
        self.wanted = None         # written by the camera thread
        self.seen_time = -99.0
        self.ignore = None         # after T: place of your real bottle
        self.apart = None          # since when real and simulated place differ
        self.down = None           # since when your bottle stands again
        self.width = 1280

    def owner(self):
        for part in self.parts:
            if part.in_hand or THING in part.spots:
                return part
        return None

    def stand(self, side, y):
        """Put the bottle on the table without an arm (only while not copying)."""
        for part in self.parts:
            part.spots.clear()
            part.pictured.clear()
        part = self.parts[side]
        part.arm.show(THING, y)
        part.spots[THING] = part.pictured[THING] = y

    def busy(self):
        return any(p.in_hand or p.stage != "FOLLOW" for p in self.parts)

    def round(self):
        if self.job is not None:
            try:
                next(self.job)
            except StopIteration:
                self.job, self.message = None, "Copying you"
                self.apart = self.down = None
            except base.Failed:
                self.job = None
                raise
            return
        want, owner = self.wanted, self.owner()
        if want is None:
            for part in self.parts:
                part.tick()
            return
        side, y, lift, lifted, still, u = want
        now = time.monotonic()
        lost = now - self.seen_time
        if owner is None:
            self.stand(side, y)
            return
        if self.ignore is not None:
            if self.ignore == "now":
                self.ignore = u
            if abs(u - self.ignore) < 0.04 * self.width and not lifted:
                for part in self.parts:      # your real bottle did not move
                    part.tick()
                return
            self.ignore = None
        here = self.parts.index(owner)
        if side == here:
            owner.things = {THING: (y, lift)}
        else:                                # wait at the middle for the handover
            owner.things = {THING: (-dual.INNER, lift)}
        if owner.in_hand:
            if side != here and owner.stage == "CARRY":
                self.job = self.handover(owner, self.parts[side])
                return
            standing = (not lifted and still) or lost > 6.0
            self.down = (self.down or now) if standing else None
            if self.down and now - self.down > 0.4:
                owner.held = None            # the arm puts it down
        elif owner.stage == "FOLLOW" and lost < 1.0:
            moved = lifted or side != here or \
                abs(y - owner.spots[THING]) > 0.035
            self.apart = (self.apart or now) if moved else None
            if self.apart and now - self.apart > 0.25:
                owner.held, self.down = THING, None
        for part in self.parts:
            part.tick()

    def alone(self, giver, taker):
        """T key: take the bottle, hand it over, put it down."""
        self.message = f"Taking the {THING} with the {self.name(giver)} arm"
        giver.things = {THING: (giver.spots[THING], 0.0)}
        giver.held = THING
        start = time.monotonic()
        while not giver.in_hand:
            if time.monotonic() - start > 12.0:
                raise base.Failed(f"The arm could not take the {THING}.")
            giver.tick()
            taker.tick()
            yield
        yield from self.handover(giver, taker)
        giver.held = taker.held = None
        taker.things = {THING: (-0.20, 0.0)}
        while taker.in_hand or taker.stage != "FOLLOW":
            giver.tick()
            taker.tick()
            yield
        self.ignore = "now"

    def handover(self, giver, taker):
        yield from super().handover(giver, taker)
        giver.held, taker.held = None, THING
        giver.things, taker.things = {}, {THING: (-0.20, 0.0)}

    def start_alone(self):
        self.note, owner = "", self.owner()
        if not self.active:
            self.note = "Press SPACE first, then T"
        elif owner is None:
            self.note = "Show me the bottle first"
        elif self.job is not None or self.busy():
            self.note = "The arms are busy. Try again in a moment"
        else:
            self.job = self.alone(owner, self.parts[1 - self.parts.index(owner)])

    def command(self, wish):
        super().command(wish)
        if wish in ("start", "home"):
            self.apart = self.down = None

    def run(self):
        for part in self.parts:
            part.held = None
            part.go("FOLLOW")
        while not self.quit:
            start = time.monotonic()
            wish, self.wish = self.wish, ""
            try:
                if wish:
                    self.command(wish)
                elif self.active and start - self.alive < 0.5:
                    self.round()
                elif not self.active and self.job is None and self.wanted \
                        and not self.busy() and start - self.seen_time < 0.5 \
                        and self.ignore is None:
                    side, y = self.wanted[:2]
                    part = self.owner()
                    if part is None or self.parts.index(part) != side or \
                            abs(part.spots[THING] - y) > 0.012:
                        self.stand(side, y)
            except base.Failed as problem:
                self.active = False
                self.message = f"PROBLEM: {problem}  H = home"
                print(self.message)
            time.sleep(max(0.0, mimic.MimicArm.STEP - (time.monotonic() - start)))


# ========================= 3. Window and main loop =========================
def draw(view, eye, robot, now):
    height, width = view.shape[:2]
    for part in (0.5 - MIDDLE, 0.5 + MIDDLE):
        x = int(part * width)
        cv2.line(view, (x, 130), (x, height - 60), (120, 255, 255), 1)
    seen = eye.box is not None and now - eye.time < 0.8
    if eye.box is not None and now - eye.time < 3.0:
        x1, y1, x2, y2 = eye.box.astype(int)
        colour = (0, 200, 0) if seen else (130, 130, 130)
        cv2.rectangle(view, (x1, y1), (x2, y2), colour, 5 if eye.lifted() else 2)
        mimic.write(view, "bottle - LIFTED" if eye.lifted() else "bottle",
                    max(x1, 8), max(y1 - 10, 160), 0.7)
    waiting = not robot.active and "SPACE" in robot.message
    mimic.write(view, ("ARMS ARE NOT COPYING.  " if waiting else "") + robot.message,
                14, 38, 0.9)
    owner = robot.owner()
    where = "nobody" if owner is None else \
        f"{NAMES[robot.parts.index(owner)]} arm" if owner.in_hand else \
        f"on the table, {NAMES[robot.parts.index(owner)]} side"
    mimic.write(view, f"Camera: {'bottle seen' if seen else 'BOTTLE NOT SEEN'}    "
                      f"Robot's bottle: {where}", 14, 80, 0.7)
    mimic.write(view, "ROBOT RIGHT ARM", 14, 118, 0.7, dual.HAND_COLOURS[0])
    mimic.write(view, "ROBOT LEFT ARM", width - 270, 118, 0.7, dual.HAND_COLOURS[1])
    if robot.note:
        mimic.write(view, robot.note, 14, height - 56, 0.8, (120, 255, 255))
    mimic.write(view, "SPACE start/stop   T = robot hands it over alone   H home   "
                      "Q quit", 14, height - 18, 0.7)


def main():
    parser = argparse.ArgumentParser(description="Hand over one bottle")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        finder = multi.Finder()
        camera = mimic.open_camera(options.camera)
        right = give.TurningArm(0)
        right.connect()
        left = give.TurningArm(1, partner=right)
        if not left.gripper_action.wait_for_server(timeout_sec=20.0):
            raise base.Failed("The left arm is not ready. Restart Terminal 1.")
        right.build()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Use the keys in the camera window.\n")
    eye, robot = BottleEye(), BottleArms([right, left])
    finder.start()
    robot.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    shrink = 1.0

    def on_mouse(event, u, v, *_):
        if event == cv2.EVENT_LBUTTONDOWN and not robot.active:
            eye.choose((u / shrink, v / shrink))

    cv2.setMouseCallback(WINDOW, on_mouse)
    missed, counted = 0, 0
    keys = {ord("h"): "home", ord("t"): "handover"}
    try:
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                width = frame.shape[1]
                shrink = min(1.0, mimic.WINDOW_WIDTH / width)
                now = time.monotonic()
                finder.picture = (frame.copy(), now)
                if finder.count != counted:
                    counted = finder.count
                    eye.see(finder.results, now, width)
                if eye.box is not None:
                    robot.width, robot.seen_time = width, eye.time
                    robot.wanted = eye.want(width)
                robot.alive = now
                draw(frame, eye, robot, now)
                cv2.imshow(WINDOW, cv2.resize(frame, None, fx=shrink, fy=shrink,
                                              interpolation=cv2.INTER_AREA))
            key = ord(chr(cv2.waitKey(1) & 0xFF).lower())
            if key == ord(" "):
                robot.wish = "stop" if robot.active else "start"
            elif key in keys:
                robot.wish = keys[key]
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
