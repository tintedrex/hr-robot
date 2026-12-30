#!/usr/bin/env python3
"""AVAYO camera pick: the webcam finds a real object, the simulated arm picks it.

Put a white A4 sheet in front of the webcam, long side left to right, and a
small bright flat object on it (a bottle cap is good). The sheet is the robot's
table. Where the object lies on the sheet is where the robot picks.

Keep this file in the same folder as avayo_pick_loop.py.
Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_camera_pick.py              (add  --camera 2  for another camera)

SIMULATION ONLY. The real object does not move. Never tested on real arms.
"""

import argparse
import math
import sys
import threading
import time
from collections import deque

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit("OpenCV is missing. Run:  sudo apt install -y python3-opencv")
try:
    import avayo_pick_loop as base
except ImportError as problem:
    sys.exit(f"Cannot start: {problem}\n"
             "1. Is avayo_pick_loop.py in the same folder as this file?\n"
             "2. Did you run:  source ~/openarm2_ws/install/setup.bash")
import rclpy
from moveit_msgs.msg import ObjectColor, PlanningScene
from rclpy.signals import SignalHandlerOptions
from shape_msgs.msg import SolidPrimitive

# ---------------- Settings (metres, in the robot's world) ----------------
# The A4 sheet on the robot's table. x = forward, y = left (+) or right (-)
SHEET_NEAR, SHEET_FAR = 0.24, 0.45        # 0.21 m deep
SHEET_LEFT, SHEET_RIGHT = -0.02, -0.317   # 0.297 m wide
DROP = (0.30, -0.40)                      # place beside the sheet
base.TABLE_SIZE = (0.46, 0.75, 0.03)
base.TABLE_CENTRE = (0.43, -0.17)
# Colour search: raise these if the object is lost, lower if it finds too much
HUE_RANGE = 12
# -------------------------------------------------------------------------

SHEET = "avayo_sheet"
WINDOW = "AVAYO camera pick"
WINDOW_WIDTH = 900            # pixels; small enough to see RViz beside it


# ======================= 1. Camera: find the object =======================
def order_corners(points):
    """Sort 4 clicks: near-left, near-right, far-right, far-left.
    Near = low in the picture = close to the camera = close to the robot."""
    by_height = sorted(points, key=lambda p: -p[1])
    near = sorted(by_height[:2])
    far = sorted(by_height[2:])
    return np.array([near[0], near[1], far[1], far[0]], np.float32)


def sheet_map(corners):
    """Homography: a 3x3 matrix H that turns a picture point (u, v) into a
    robot point:  [X, Y, W] = H * [u, v, 1],   x = X / W,   y = Y / W"""
    robot = np.array([[SHEET_NEAR, SHEET_LEFT], [SHEET_NEAR, SHEET_RIGHT],
                      [SHEET_FAR, SHEET_RIGHT], [SHEET_FAR, SHEET_LEFT]],
                     np.float32)
    return cv2.getPerspectiveTransform(corners, robot)


def to_robot(matrix, u, v):
    x, y = cv2.perspectiveTransform(np.array([[[u, v]]], np.float32), matrix)[0][0]
    return float(x), float(y)


def corners_ok(corners, shape):
    area = cv2.contourArea(corners)
    return cv2.isContourConvex(corners.astype(np.int32)) and \
        area > 0.03 * shape[0] * shape[1]


def learn_colour(frame, u, v):
    """Read the colour at the click. None = not bright enough."""
    patch = frame[max(0, v - 4):v + 5, max(0, u - 4):u + 5]
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(int)
    first = hsv[len(hsv) // 2][0]
    # Hue is a circle (0 = 180 = red), so average the differences.
    hue = (first + np.median((hsv[:, 0] - first + 90) % 180 - 90)) % 180
    sat, val = np.median(hsv[:, 1]), np.median(hsv[:, 2])
    if sat < 80 or val < 50:
        return None
    bgr = np.median(patch.reshape(-1, 3), axis=0) / 255.0
    return int(hue), int(sat), int(val), tuple(float(c) for c in bgr)


def find_object(frame, colour, corners):
    """Return the middle (u, v) and outline of the object, or None."""
    hue, sat, val, _ = colour
    hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (5, 5), 0), cv2.COLOR_BGR2HSV)
    h, s, v = [c.astype(np.int16) for c in cv2.split(hsv)]
    near_hue = np.abs((h - hue + 90) % 180 - 90) <= HUE_RANGE
    mask = (near_hue & (s > max(60, sat * 0.5)) & (v > max(40, val * 0.35)))
    mask = mask.astype(np.uint8) * 255
    sheet = np.zeros_like(mask)
    cv2.fillConvexPoly(sheet, corners.astype(np.int32), 255)
    mask &= sheet                                  # look only on the paper
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    outlines = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                cv2.CHAIN_APPROX_SIMPLE)[-2]
    if not outlines:
        return None
    biggest = max(outlines, key=cv2.contourArea)
    if cv2.contourArea(biggest) < 0.002 * cv2.contourArea(corners):
        return None
    m = cv2.moments(biggest)
    return m["m10"] / m["m00"], m["m01"] / m["m00"], biggest


# ========================= 2. Robot: move the arm =========================
class Stopped(Exception):
    pass


class CameraArm(base.PickLoop):
    """The arm from avayo_pick_loop.py, with a stop button and a glass that
    can be put at any place."""

    def __init__(self):
        super().__init__()
        self.stop_now = threading.Event()
        self.colour = (0.1, 0.8, 0.1)

    def wait(self, future, seconds, can_stop=True):
        end = time.monotonic() + seconds
        while not future.done():
            if can_stop and self.stop_now.is_set():
                raise Stopped
            if time.monotonic() > end:
                raise base.Failed("MoveIt did not answer. Restart Terminal 1.")
            rclpy.spin_until_future_complete(self.node, future, timeout_sec=0.05)
        return future.result()

    def run(self, client, goal):
        handle = self.wait(client.send_goal_async(goal), 30.0, can_stop=False)
        if not handle.accepted:
            raise base.Failed("The robot refused the motion.")
        self.goal = handle
        result = self.wait(handle.get_result_async(), 90.0).result
        self.goal = None
        return result

    def paint(self, scene, name, rgb):
        item = ObjectColor(id=name)
        item.color.r, item.color.g, item.color.b = rgb
        item.color.a = 1.0
        scene.object_colors.append(item)

    def build_table(self):
        base.SPOT_A = DROP
        self.prepare(reset=True)
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            SHEET, SolidPrimitive.BOX,
            (SHEET_FAR - SHEET_NEAR, SHEET_LEFT - SHEET_RIGHT, 0.001),
            (SHEET_NEAR + SHEET_FAR) / 2, (SHEET_LEFT + SHEET_RIGHT) / 2,
            base.TABLE_TOP + 0.0005))
        self.paint(scene, SHEET, (1.0, 1.0, 1.0))
        self.paint(scene, base.TABLE, (0.45, 0.32, 0.2))
        self.apply(scene)

    def show_glass(self, x, y):
        """Move the simulated glass to the place the camera sees."""
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            base.GLASS, SolidPrimitive.CYLINDER,
            (base.GLASS_HEIGHT, base.GLASS_RADIUS), x, y, base.GLASS_Z))
        self.paint(scene, base.GLASS, self.colour)
        self.apply(scene)

    def holding(self):
        return base.GLASS in self.read_scene()[1]

    def pick_at(self, place):
        if self.holding():
            print("The glass is still in the hand, so I will finish placing it.")
        elif place is None:
            raise base.Failed("I cannot see a still object yet.")
        else:
            x, y = place
            print(f"Camera sees the object at x={x:.3f}, y={y:.3f}")
            self.show_glass(x, y)
            self.source = place
            try:
                self.take(x, y, base.GLASS_Z)
            except base.Failed:
                if not self.holding():
                    self.go_home()
                raise
        self.put(*DROP)
        self.go_home()
        print("DONE. The arm is at its starting position.\n")


class Worker(threading.Thread):
    """Moves the arm in the background, so the camera picture never freezes."""

    def __init__(self, arm):
        super().__init__(daemon=True)
        self.arm = arm
        self.seen = None          # newest (x, y) from the camera
        self.wanted = False       # True when P is pressed
        self.job = None           # place to pick
        self.in_hand = False      # the arm was stopped while holding the glass
        self.busy = False
        self.quit = False
        self.message = "Ready"

    def pick(self, place):
        if not self.busy and not self.wanted:
            self.arm.stop_now.clear()
            self.job = place
            self.wanted = True

    def stop_arm(self):
        self.arm.stop_now.set()

    def run(self):
        shown = None              # where the simulated glass stands now
        waiting = False           # after a pick, until the object is moved
        while not self.quit:
            try:
                if self.wanted:
                    self.busy, place = True, self.job or shown
                    self.message = "Arm is moving"
                    self.arm.pick_at(self.job)
                    self.in_hand = False
                    shown, waiting = place, True
                    self.message = "DONE. Move the object, then press P"
                elif self.seen is not None and not self.in_hand:
                    limit = 0.02 if waiting else 0.004
                    if shown is None or math.dist(self.seen, shown) > limit:
                        place = self.seen
                        self.arm.show_glass(*place)
                        shown, waiting = place, False
                        self.message = "Ready"
            except Stopped:
                self.arm.stop_now.clear()
                shown, waiting = place, True
                try:
                    self.arm.stop()
                    self.in_hand = self.arm.holding()
                except base.Failed:
                    pass
                self.message = "STOPPED. Press P to continue"
                print("STOPPED. Press P to continue.\n")
            except base.Failed as problem:
                shown, waiting = place, True
                self.message = f"PROBLEM: {problem}"
                print(self.message + "\n")
                try:
                    self.in_hand = self.arm.holding()
                except base.Failed:
                    pass             # MoveIt is gone; the message says so
                time.sleep(1.0)
            finally:
                if self.busy:
                    self.busy, self.wanted, self.job = False, False, None
            time.sleep(0.05)


# ======================== 3. Window: show and click ========================
class Screen:
    def __init__(self, worker):
        self.worker = worker
        self.restart()

    def restart(self):
        self.clicks = []
        self.corners = self.matrix = self.colour = None
        self.places = deque(maxlen=12)
        self.note = ""
        self.worker.seen = None

    def on_mouse(self, event, u, v, *_):
        if event != cv2.EVENT_LBUTTONDOWN or self.frame is None:
            return
        shrink = min(1.0, WINDOW_WIDTH / self.frame.shape[1])
        u, v = int(u / shrink), int(v / shrink)     # window -> camera pixels
        self.note = ""
        if self.corners is None:
            self.clicks.append((u, v))
            if len(self.clicks) == 4:
                corners = order_corners(self.clicks)
                if corners_ok(corners, self.frame.shape):
                    self.corners, self.matrix = corners, sheet_map(corners)
                else:
                    self.note = "Those 4 points are not a sheet. Click again."
                self.clicks = []
        else:
            colour = learn_colour(self.frame, u, v)
            if colour is None:
                self.note = "Colour too weak. Use a brighter object or more light."
            else:
                self.colour = colour
                self.places.clear()
                self.worker.arm.colour = tuple(reversed(colour[3]))

    def steady(self):
        """The middle of the last places, if the object is lying still."""
        if len(self.places) < self.places.maxlen:
            return None
        pts = np.array(self.places)
        if np.ptp(pts, axis=0).max() > 0.01:
            return None
        return tuple(float(c) for c in np.median(pts, axis=0))

    def update(self, frame):
        self.frame = frame
        view = frame.copy()
        place = None
        for p in self.clicks:
            cv2.circle(view, p, 6, (0, 200, 255), -1)
        if self.corners is None:
            top = f"STEP 1: click the 4 corners of the A4 sheet ({len(self.clicks)} of 4)"
        else:
            cv2.polylines(view, [self.corners.astype(np.int32)], True, (0, 200, 255), 2)
            if self.colour is None:
                top = "STEP 2: click on the object"
            else:
                found = find_object(frame, self.colour, self.corners)
                if found:
                    u, v, outline = found
                    self.places.append(to_robot(self.matrix, u, v))
                    place = self.steady()
                    x, y = self.places[-1]
                    cv2.drawContours(view, [outline], -1, (0, 255, 0), 2)
                    cv2.drawMarker(view, (int(u), int(v)), (0, 0, 255),
                                   cv2.MARKER_CROSS, 24, 2)
                    self.text(view, f"x={x:.3f} y={y:.3f} m",
                              (int(u) + 50, int(v) - 34), 0.8)
                    top = "P = pick" if place else "Hold still ..."
                else:
                    self.places.clear()
                    top = "Object not seen. Put it on the paper, or click on it again"
        self.worker.seen = place
        self.text(view, top, (14, 38), 1.0)
        self.text(view, self.note or self.worker.message, (14, 82), 0.85)
        self.text(view, "P pick   SPACE stop   R new corners   Q quit",
                  (14, view.shape[0] - 18), 0.8)
        return view

    @staticmethod
    def text(view, words, where, size):
        font = cv2.FONT_HERSHEY_SIMPLEX
        (w, h), _ = cv2.getTextSize(words, font, size, 1)
        x, y = where
        cv2.rectangle(view, (x - 5, y - h - 6), (x + w + 5, y + 7), (40, 40, 40), -1)
        cv2.putText(view, words, where, font, size, (255, 255, 255), 1, cv2.LINE_AA)

    def on_key(self, key):
        """Returns False when the program should close."""
        if key in (ord("q"), 27):
            return False
        if key == ord(" "):
            if self.worker.busy:
                self.worker.stop_arm()
        elif key == ord("r"):
            self.restart()
        elif key == ord("p"):
            place = self.worker.seen
            if self.worker.busy:
                self.note = ""
            elif place or self.worker.in_hand:
                self.note = ""
                self.worker.pick(place)
            else:
                self.note = "I cannot see a still object yet."
        return True


def open_camera(number):
    camera = cv2.VideoCapture(number)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    for _ in range(20):
        good, _ = camera.read()
        if good:
            return camera
        time.sleep(0.1)
    raise base.Failed(f"Camera {number} did not open. Close other camera programs "
                      "(also the AVAYO dashboard), or try  --camera 2")


def main():
    parser = argparse.ArgumentParser(description="Webcam pick and place (simulation)")
    parser.add_argument("--camera", type=int, default=0, help="camera number")
    options = parser.parse_args()
    camera = None
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        camera = open_camera(options.camera)
        arm = CameraArm()
        arm.connect()
        arm.build_table()
    except base.Failed as problem:
        if camera:
            camera.release()
        print(f"PROBLEM: {problem}")
        return 1
    print("Ready. Follow the steps in the camera window.\n")
    worker = Worker(arm)
    screen = Screen(worker)
    screen.frame = None
    worker.start()
    cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE | cv2.WINDOW_GUI_NORMAL)
    cv2.setMouseCallback(WINDOW, screen.on_mouse)
    try:
        missed = 0
        while True:
            good, frame = camera.read()
            missed = 0 if good else missed + 1
            if missed > 50:
                print("PROBLEM: The camera stopped.")
                break
            if good:
                view = screen.update(frame)
                shrink = min(1.0, WINDOW_WIDTH / view.shape[1])
                cv2.imshow(WINDOW, cv2.resize(view, None, fx=shrink, fy=shrink,
                                              interpolation=cv2.INTER_AREA))
            key = cv2.waitKey(15) & 0xFF
            if key != 255 and not screen.on_key(ord(chr(key).lower())):
                break
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    except KeyboardInterrupt:
        pass
    worker.quit = True
    worker.stop_arm()
    worker.join(timeout=5.0)
    camera.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    sys.exit(main())
