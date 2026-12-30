"""Camera to human arm directions, using MediaPipe's holistic model (body + both hands)."""
import os
import threading
import time
import urllib.request
from collections import namedtuple

import cv2
import numpy as np

# The OpenCV wheel points Qt at its own plugins, which stops PyQt5 from starting.
os.environ.pop("QT_QPA_PLATFORM_PLUGIN_PATH", None)
os.environ.pop("QT_QPA_FONTDIR", None)

from openarm_kinematics import JOINT_PART, gripper_opening, hand_frame, retarget, unit

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/holistic_landmarker/"
             "holistic_landmarker/float16/latest/holistic_landmarker.task")
MODEL_PATH = os.path.expanduser("~/.cache/avayo_dashboard/holistic_landmarker.task")

# Body points: (shoulder, elbow, wrist) for each of the person's own arms.
ARM = {"left": (11, 13, 15), "right": (12, 14, 16)}
HIPS = (23, 24)
BODY_LINES = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16), (11, 23), (12, 24), (23, 24),
              (23, 25), (25, 27), (24, 26), (26, 28), (0, 2), (2, 7), (0, 5), (5, 8), (9, 10)]
HAND_LINES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9),
              (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16),
              (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)]
SEEN = 0.5      # how sure the model must be that a point is visible
GUESSED = 0.2   # enough for an elbow just outside the picture, if the wrist is visible
SETTLE_FRAMES = 6  # ignore the first frames of a new sighting, they can be far off

Target = namedtuple("Target", "q gripper time following")
Target.__doc__ = """What the camera asks of one robot arm.

q: 7 joint angles. gripper: 0 to 1, or None. following: 8 flags (joints 1 to 7, then the
gripper) for what the camera can really see.
"""


def get_model():
    if not os.path.exists(MODEL_PATH):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH + ".part")
        os.replace(MODEL_PATH + ".part", MODEL_PATH)
    return MODEL_PATH


class OneEuro:
    """Smooths jitter when still, follows closely when moving fast."""

    def __init__(self, min_cutoff=1.2, beta=0.6):
        self.min_cutoff, self.beta = min_cutoff, beta
        self.x = self.dx = self.t = None

    def __call__(self, x, t):
        if self.x is None or t - self.t > 0.5:
            self.x, self.dx, self.t = x.copy(), np.zeros_like(x), t
            return x
        dt = max(1e-3, t - self.t)
        a = lambda cutoff: 1 / (1 + 1 / (2 * np.pi * cutoff * dt))
        self.dx += a(1.0) * ((x - self.x) / dt - self.dx)
        self.x = self.x + a(self.min_cutoff + self.beta * np.abs(self.dx)) * (x - self.x)
        self.t = t
        return self.x.copy()


def _xyz(landmarks):
    return np.array([(p.x, p.y, p.z) for p in landmarks])


def seen_points(result):
    """{side: (elbow seen, wrist seen, hand seen)} for the person's own arms."""
    if not result.pose_landmarks:
        return {}
    P = result.pose_landmarks
    inside = lambda p, edge=0.0: -edge < p.x < 1 + edge and -edge < p.y < 1 + edge
    sure = lambda i: P[i].visibility or 0.0
    out = {}
    for side, (_, e, w) in ARM.items():
        hand = getattr(result, f"{side}_hand_landmarks")
        # A real hand sits on the end of its own arm.
        hand_ok = bool(hand) and abs(hand[0].x - P[w].x) + abs(hand[0].y - P[w].y) < 0.2
        wrist = hand_ok or (sure(w) > SEEN and inside(P[w]))
        elbow = (sure(e) > SEEN and inside(P[e])) or (
            wrist and sure(e) > GUESSED and inside(P[e], 0.35))
        out[side] = (elbow, wrist, hand_ok)
    return out


def person_arms(result):
    """Arm directions in the person's own body frame (x forward, y left, z up).

    Returns {side: (upper, fore, thumb_side, fingers, gripper)}. What cannot be seen is
    None, so the visible part of an arm can still be followed.
    """
    if not result.pose_world_landmarks:
        return {}
    marks = result.pose_world_landmarks
    vis = [p.visibility or 0.0 for p in marks]
    if min(vis[11], vis[12]) < SEEN:
        return {}
    P = _xyz(marks)
    # Camera axes: x right, y down, z away from the camera.
    up = np.array([0.0, -1.0, 0.0])
    if min(vis[h] for h in HIPS) > SEEN and all(result.pose_landmarks[h].y < 1 for h in HIPS):
        up = unit((P[11] + P[12]) / 2 - (P[23] + P[24]) / 2)
    left = P[11] - P[12]
    left = unit(left - (left @ up) * up)
    body = np.array([np.cross(left, up), left, up])

    out = {}
    for side, (elbow, wrist, hand_ok) in seen_points(result).items():
        if not elbow:
            continue
        s, e, w = ARM[side]
        fore = thumb_side = fingers = gripper = None
        if wrist:
            fore = body @ (P[w] - P[e])
        if hand_ok:
            H = _xyz(getattr(result, f"{side}_hand_world_landmarks"))
            fingers = body @ (H[9] - H[0])      # wrist to middle knuckle
            thumb_side = body @ (H[5] - H[17])  # little finger knuckle to index knuckle
            gripper = gripper_opening(H)
        out[side] = (body @ (P[e] - P[s]), fore, thumb_side, fingers, gripper)
    return out


def robot_targets(arms, mirror, previous, now=0.0):
    """Turn person_arms() into a Target for each robot arm.

    mirror=False: your left arm drives the robot's left arm.
    mirror=True: the robot acts like your mirror image.
    """
    out = {}
    for side, (*vectors, gripper) in arms.items():
        target = side
        if mirror:
            target = "right" if side == "left" else "left"
            vectors = [None if v is None else v * (1, -1, 1) for v in vectors]
        upper, fore, thumb_side, fingers = vectors
        hand = None if fingers is None else hand_frame(fingers, thumb_side)
        seen = {"upper": True, "fore": fore is not None, "hand": hand is not None}
        following = np.array([seen[p] for p in JOINT_PART] + [gripper is not None])
        q = retarget(target, upper, fore, hand, previous.get(target))
        out[target] = Target(q, gripper, now, following)
    return out


def advice(result):
    """One line that says what the camera is missing, or an empty string."""
    seen = seen_points(result)
    if not seen:
        return "Nobody found. Stand in front of the camera."
    P = result.pose_landmarks
    if min(P[11].visibility or 0, P[12].visibility or 0) < SEEN:
        return "Not seen: shoulders. Move back or tilt the camera."
    missing = [f"{side} {part}" for side, flags in seen.items()
               for part, ok in zip(("elbow", "wrist", "hand"), flags) if not ok]
    return "Not seen: " + ", ".join(missing) + ". Move back until it is in the picture." if missing else ""


CYAN, GREEN, ORANGE, GREY = (230, 220, 40), (113, 204, 46), (34, 126, 230), (170, 170, 170)  # BGR


def draw(frame, result):
    """Draw the whole skeleton and both hands. The frame is already flipped like a mirror."""
    h, w = frame.shape[:2]
    if not result.pose_landmarks:
        return
    P = result.pose_landmarks
    px = lambda p: (int((1 - p.x) * w), int(p.y * h))
    seen = seen_points(result)
    shown = [(p.visibility or 0) > SEEN for p in P]
    for side, (_, e, wr) in ARM.items():
        shown[e], shown[wr] = seen[side][:2]
    for a, b in BODY_LINES:
        if shown[a] and shown[b]:
            cv2.line(frame, px(P[a]), px(P[b]), GREEN, 3, cv2.LINE_AA)
    for i in sorted({i for line in BODY_LINES for i in line}):
        if shown[i]:
            cv2.circle(frame, px(P[i]), 5 if i > 10 else 2, ORANGE, -1, cv2.LINE_AA)
    for side in ARM:
        if seen[side][2]:
            hand = getattr(result, f"{side}_hand_landmarks")
            for a, b in HAND_LINES:
                cv2.line(frame, px(hand[a]), px(hand[b]), CYAN, 2, cv2.LINE_AA)
            for p in hand:
                cv2.circle(frame, px(p), 2, (255, 255, 255), -1, cv2.LINE_AA)
    for side, (s, e, wr) in ARM.items():
        elbow, wrist, hand_ok = seen[side]
        for i, text, ok in ((s, "J1 J2", elbow), (e, "J3 J4", elbow and wrist),
                            (wr, "J5 J6 J7", elbow and hand_ok)):
            if shown[i]:
                x, y = px(P[i])
                x, y = min(max(4, x + 9), w - 90), min(max(14, y - 9), h - 6)
                for color, width in (((20, 20, 20), 3), (GREEN if ok else GREY, 1)):
                    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                                color, width, cv2.LINE_AA)


class ArmTracker(threading.Thread):
    """Reads the camera and keeps the newest picture and joint targets ready."""

    def __init__(self, source=0):
        super().__init__(daemon=True)
        self.source = source
        self.mirror = False
        self.status = "Starting camera"
        self.frame = None      # RGB picture for the screen, already flipped like a mirror
        self.advice = ""       # what the person should change, if anything
        self.targets = {}      # robot side -> Target
        self.fps = 0.0
        self._halt = threading.Event()

    def stop(self):
        self._halt.set()

    def run(self):
        try:
            self._run()
        except Exception as e:  # shown in the dashboard instead of dying silently
            self.status = f"Camera error: {e}"
            self.targets = {}
            self.frame = None

    def _run(self):
        import mediapipe as mp
        vision = mp.tasks.vision
        self.status = "Loading tracking model (downloads once)"
        options = vision.HolisticLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=get_model()),
            running_mode=vision.RunningMode.VIDEO)
        cap = cv2.VideoCapture(self.source)
        if not cap.isOpened():
            raise RuntimeError(f"cannot open camera {self.source}")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        filters, last_q, last_mirror, steady = {}, {}, self.mirror, 0
        start = last = time.monotonic()
        stamp = -1
        try:
            with vision.HolisticLandmarker.create_from_options(options) as model:
                while not self._halt.is_set():
                    ok, bgr = cap.read()
                    if not ok:
                        raise RuntimeError("the camera stopped sending pictures")
                    now = time.monotonic()
                    stamp = max(stamp + 1, int((now - start) * 1000))
                    image = mp.Image(image_format=mp.ImageFormat.SRGB,
                                     data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
                    result = model.detect_for_video(image, stamp)

                    mirror = self.mirror
                    if mirror != last_mirror:
                        filters, last_q, last_mirror = {}, {}, mirror
                    arms = person_arms(result)
                    steady = steady + 1 if arms else 0
                    if steady < SETTLE_FRAMES:
                        arms = {}
                    targets = {}
                    for side, t in robot_targets(arms, mirror, last_q, now).items():
                        last_q[side] = t.q
                        targets[side] = t._replace(q=filters.setdefault(side, OneEuro())(t.q, now))
                    self.targets = {**self.targets, **targets} if mirror == self.mirror else {}

                    self.advice = advice(result)
                    picture = cv2.flip(bgr, 1)
                    draw(picture, result)
                    self.frame = cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)
                    self.fps = 0.9 * self.fps + 0.1 / max(1e-3, now - last)
                    last = now
                    self.status = ("Tracking " + " + ".join(sorted(targets)) if targets
                                   else "Show your shoulders, elbows and hands")
        finally:
            cap.release()
