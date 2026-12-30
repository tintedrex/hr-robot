"""OpenArm 2.0 kinematics: human arm directions in, 7 joint angles out.

Joint axes, limits and link lengths are the ones in enactic/openarm_description
(assets/arm/openarm_v2.0 and assets/robot/openarm_v2.0).

Robot frame: x forward, y to the robot's left, z up. With all joints at zero the
arm hangs straight down, palm facing the body, thumb side forward.

  joint1  shoulder pitch    raise the arm forward / backward
  joint2  shoulder roll     raise the arm sideways
  joint3  upper arm yaw     twist the upper arm
  joint4  elbow             bend the elbow
  joint5  forearm roll      twist the forearm (palm up / palm down)
  joint6  wrist side bend   tilt the hand towards thumb / little finger
  joint7  wrist flex        bend the hand towards palm / back of hand
"""
import math

import numpy as np

SIDES = ("left", "right")
JOINT_LABELS = ("shoulder pitch", "shoulder roll", "upper arm yaw", "elbow",
                "forearm roll", "wrist side bend", "wrist flex")
# Which part of the human arm each joint is worked out from.
JOINT_PART = ("upper", "upper", "fore", "fore", "hand", "hand", "hand")
GRIPPER_JOINT = {s: f"openarm_{s}_finger_joint1" for s in SIDES}
GRIPPER_OPEN = {"left": 0.7854, "right": -0.7854}  # rad when fully open; 0 is closed
JOINT_NAMES = {s: [f"openarm_{s}_joint{i}" for i in range(1, 8)] for s in SIDES}

AXES = {
    "right": np.array([[0, -1, 0], [-1, 0, 0], [0, 0, -1], [0, -1, 0],
                       [0, 0, -1], [0, 1, 0], [1, 0, 0]], float),
    "left": np.array([[0, 1, 0], [-1, 0, 0], [0, 0, -1], [0, -1, 0],
                      [0, 0, -1], [0, -1, 0], [1, 0, 0]], float),
}
LIMITS = {
    "right": np.array([[-1.3963, 3.4907], [-0.17453, 3.3161], [-1.5708, 1.5708],
                       [0.0, 2.4435], [-1.5708, 1.5708], [-0.7854, 0.7854],
                       [-1.5708, 1.5708]]),
    "left": np.array([[-3.4907, 1.3963], [-3.3161, 0.17453], [-1.5708, 1.5708],
                      [0.0, 2.4435], [-1.5708, 1.5708], [-0.7854, 0.7854],
                      [-1.5708, 1.5708]]),
}
# Multiply a right arm pose by this to get the same pose on the left arm.
MIRROR = np.array([-1, -1, -1, 1, -1, -1, -1], float)

SHOULDER = {"left": np.array([0, 0.1525, 0.697]), "right": np.array([0, -0.1525, 0.697])}
UPPER_ARM = 0.220
FOREARM = 0.216
HAND = 0.15
DOWN = np.array([0.0, 0.0, -1.0])


def rot(axis, angle):
    """Rotation matrix about a unit axis."""
    x, y, z = axis
    c, s = math.cos(angle), math.sin(angle)
    t = 1 - c
    return np.array([[t*x*x + c, t*x*y - s*z, t*x*z + s*y],
                     [t*x*y + s*z, t*y*y + c, t*y*z - s*x],
                     [t*x*z - s*y, t*y*z + s*x, t*z*z + c]])


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.zeros(3)


def forward(side, q):
    """Return (world joint axes, upper arm dir, forearm dir, hand rotation)."""
    R = np.eye(3)
    axes = np.empty((7, 3))
    upper = fore = None
    for i in range(7):
        axes[i] = R @ AXES[side][i]
        R = R @ rot(AXES[side][i], q[i])
        if i == 2:
            upper = -R[:, 2]
        elif i == 3:
            fore = -R[:, 2]
    return axes, upper, fore, R


def arm_points(side, q):
    """Shoulder, elbow, wrist and hand tip positions in metres."""
    _, u, f, R = forward(side, q)
    s = SHOULDER[side]
    e = s + UPPER_ARM * u
    w = e + FOREARM * f
    return s, e, w, w - HAND * R[:, 2]


def direction_word(side, q):
    """UP, DOWN, LEFT, RIGHT, FORWARD or BACKWARD: where the wrist is from the shoulder."""
    s, _, w, _ = arm_points(side, q)
    d = w - s
    k = int(np.argmax(np.abs(d)))
    return (("BACKWARD", "FORWARD"), ("RIGHT", "LEFT"), ("DOWN", "UP"))[k][int(d[k] > 0)]


# ---------------------------------------------------------------- retargeting

def hand_frame(fingers, thumb_side):
    """Hand rotation from the finger direction and the little-finger-to-index direction."""
    z = -unit(fingers)
    x = unit(thumb_side - np.dot(thumb_side, z) * z)
    if not z.any() or not x.any():
        return None
    return np.column_stack([x, np.cross(z, x), z])


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def _unwrap(q, lim):
    """joint1 and joint2 travel past 180 degrees, so use the wrapped angle if only it fits."""
    for i in (0, 1):
        for alt in (q[i] + 2 * math.pi, q[i] - 2 * math.pi):
            if lim[i, 0] <= alt <= lim[i, 1] and not lim[i, 0] <= q[i] <= lim[i, 1]:
                q[i] = alt
    return q


def _seeds(side, u, f, H):
    """The two closed-form solutions, clipped to the joint limits."""
    sign = AXES[side].sum(axis=1)
    lim = LIMITS[side]
    s2 = math.asin(max(-1.0, min(1.0, u[1])))
    for a2 in (s2, _wrap(math.pi - s2)):
        c = 1.0 if math.cos(a2) >= 0 else -1.0
        a1 = math.atan2(-u[0] * c, -u[2] * c) if math.hypot(u[0], u[2]) > 1e-3 else 0.0
        R = rot((0, 1, 0), a1) @ rot((1, 0, 0), a2)
        if f is None:
            q = np.array([a1, a2, 0, 0, 0, 0, 0]) * sign
            yield np.clip(_unwrap(q, lim), lim[:, 0], lim[:, 1])
            continue
        g = R.T @ f
        a4 = -math.acos(max(-1.0, min(1.0, -g[2])))
        a3 = math.atan2(g[1], g[0]) if a4 < -0.1 else 0.0
        a5 = a6 = a7 = 0.0
        if H is not None:
            M = (R @ rot((0, 0, 1), a3) @ rot((0, 1, 0), a4)).T @ H
            a5 = math.atan2(M[1, 0], M[0, 0])
            a6 = -math.asin(max(-1.0, min(1.0, M[2, 0])))
            a7 = math.atan2(M[2, 1], M[2, 2])
        q = np.array([a1, a2, a3, a4, a5, a6, a7]) * sign
        yield np.clip(_unwrap(q, lim), lim[:, 0], lim[:, 1])


W_UPPER, W_FORE, W_HAND, W_STAY = 1.0, 1.0, 0.45, 0.05


def _task_error(side, q, u, f, H):
    axes, cu, cf, R = forward(side, q)
    if f is None:
        f = cf
    r = [W_UPPER * (u - cu), W_FORE * (f - cf)]
    if H is not None:
        r += [W_HAND * (H[:, k] - R[:, k]) for k in (0, 2)]
    return np.concatenate(r), axes, cu, cf, R


def _refine(side, q, prev, u, f, H, iterations):
    lim = LIMITS[side]
    for _ in range(iterations):
        r, axes, cu, cf, R = _task_error(side, q, u, f, H)
        J = np.zeros((r.size, 7))
        J[0:3, :3] = W_UPPER * np.cross(axes[:3], cu).T
        if f is not None:
            J[3:6, :4] = W_FORE * np.cross(axes[:4], cf).T
        if H is not None:
            J[6:9] = W_HAND * np.cross(axes, R[:, 0]).T
            J[9:12] = W_HAND * np.cross(axes, R[:, 2]).T
        g = J.T @ r + W_STAY**2 * (prev - q)
        # Joints pushed into a limit are left out, so the others can compensate.
        free = ~(((q <= lim[:, 0] + 1e-6) & (g < 0)) | ((q >= lim[:, 1] - 1e-6) & (g > 0)))
        if not free.any():
            break
        A = (J.T @ J)[np.ix_(free, free)] + (W_STAY**2 + 1e-4) * np.eye(free.sum())
        step = np.zeros(7)
        step[free] = np.linalg.solve(A, g[free])
        step *= min(1.0, 0.6 / max(1e-9, np.abs(step).max()))
        q = np.clip(q + step, lim[:, 0], lim[:, 1])
        if np.abs(step).max() < 1e-3:
            break
    r = _task_error(side, q, u, f, H)[0]
    return q, float(r @ r)


def retarget(side, upper, fore=None, hand=None, prev=None):
    """All 7 joint angles that point the robot arm like the human arm.

    upper, fore: shoulder-to-elbow and elbow-to-wrist directions in the robot frame.
          fore may be None when the wrist is not visible (joints 3 to 7 then stay).
    hand: rotation from hand_frame(), or None when the hand is not visible (the
          wrist joints then stay where they are).
    prev: the previous answer, which keeps the motion continuous.
    """
    u = unit(np.asarray(upper, float))
    f = None if fore is None else unit(np.asarray(fore, float))
    if f is None:
        hand = None
    prev = np.zeros(7) if prev is None else np.asarray(prev, float)
    best, cost = _refine(side, prev.copy(), prev, u, f, hand, 8)
    if cost > 0.02:  # following on from the last pose is not good enough: try afresh
        for seed in _seeds(side, u, f, hand):
            if f is None:
                seed[2:] = prev[2:]
            elif hand is None:
                seed[4:] = prev[4:]
            q, c = _refine(side, seed, seed, u, f, hand, 12)
            if c < cost - 0.02:
                best, cost = q, c
    return best


def _ramp(value, closed, opened):
    return min(1.0, max(0.0, (value - closed) / (opened - closed)))


def gripper_opening(points):
    """0.0 (closed) to 1.0 (open) from the 21 hand points.

    Two tests, and the more closed one wins: are the four fingers curled into a fist,
    and does the thumb tip touch the index fingertip? If your fist does not reach 0,
    raise FIST_CLOSED. If your open hand does not reach 100 %, lower FIST_OPEN.
    """
    d = lambda a, b: float(np.linalg.norm(points[a] - points[b]))
    if min(d(0, 5), d(0, 9), d(0, 13), d(0, 17)) < 1e-6:
        return None
    curl = float(np.median([d(0, tip) / d(0, knuckle)
                            for tip, knuckle in ((8, 5), (12, 9), (16, 13), (20, 17))]))
    pinch = d(4, 8) / d(0, 9)
    opening = min(_ramp(curl, FIST_CLOSED, FIST_OPEN), _ramp(pinch, PINCH_CLOSED, PINCH_OPEN))
    return 0.0 if opening < 0.15 else 1.0 if opening > 0.85 else opening


FIST_CLOSED, FIST_OPEN = 1.10, 1.50    # fingertip distance / knuckle distance from the wrist
PINCH_CLOSED, PINCH_OPEN = 0.20, 0.38  # thumb-to-index gap / palm length


# ------------------------------------------------------------ collision guard

COLUMN = (np.array([0, 0, 0.0]), np.array([0, 0, 0.75]))
MIN_ARM_ARM = 0.12
MIN_ARM_COLUMN = 0.11


def _segment_distance(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    c, b = d1 @ r, d1 @ d2
    den = a * e - b * b
    s = min(1.0, max(0.0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
    t = (b * s + f) / e
    if t < 0 or t > 1:
        t = min(1.0, max(0.0, t))
        s = min(1.0, max(0.0, (b * t - c) / a))
    return float(np.linalg.norm(r + s * d1 - t * d2))


def clearance(q):
    """Smallest spare distance (m) between the arms, and between arms and column.

    Below zero is too close. The arms are treated as straight segments, so this is a
    rough check. It knows nothing about tables, tools, cables or people.
    """
    L, R = arm_points("left", q["left"]), arm_points("right", q["right"])
    best = 1.0
    for i in range(1, 3):  # forearm and hand against the column
        for P in (L, R):
            best = min(best, _segment_distance(P[i], P[i+1], *COLUMN) - MIN_ARM_COLUMN)
    for i in range(3):
        for j in range(3):
            best = min(best, _segment_distance(L[i], L[i+1], R[j], R[j+1]) - MIN_ARM_ARM)
    return best


def guarded_step(q, wanted):
    """Move from q to wanted without getting too close. Returns (new q, was limited)."""
    c = clearance(wanted)
    if c >= 0:
        return wanted, False
    now = clearance(q)
    if c > now:  # still too close, but moving apart
        return wanted, False
    out = {s: q[s].copy() for s in SIDES}
    for s in SIDES:  # keep the joints that can move safely, hold the others
        for i in range(7):
            old = out[s][i]
            if wanted[s][i] == old:
                continue
            out[s][i] = wanted[s][i]
            c = clearance(out)
            if c < 0 and c < now:
                out[s][i] = old
            else:
                now = c
    return out, True


# ---------------------------------------------------------------- ready poses

def _pose(*deg):
    return np.radians(np.array(deg, float))


_OUT = _pose(20, 80, 0, 10, 0, 0, 0)
_IN = _pose(45, 0, -75, 95, 0, 0, 0)
_RIGHT_ARM_POSES = {
    "Up": _pose(170, 8, 0, 5, 0, 0, 0),
    "Down": _pose(0, 0, 0, 0, 0, 0, 0),
    "Forward": _pose(90, 0, 0, 5, 0, 0, 0),
    "Backward": _pose(-65, 5, 0, 0, 0, 0, 0),
    "Side": _pose(0, 90, 0, 0, 0, 0, 0),
    "Reach": _pose(50, 0, 0, 40, 90, 0, 0),
}
POSES = ("Up", "Down", "Left", "Right", "Forward", "Backward", "Side", "Reach")


def pose(name, side):
    if name in ("Left", "Right"):
        p = _OUT if name.lower() == side else _IN
    else:
        p = _RIGHT_ARM_POSES[name]
    return p * MIRROR if side == "left" else p.copy()


def demo_poses(side):
    """Moves joint 1, then joint 2, up to joint 7, one at a time, then the gripper.

    Returns (joint angles, gripper opening) steps. None leaves the gripper as it is.
    """
    base = _pose(20, 25, 0, 60, 0, 0, 0)
    out = [base]
    for i, (a, b) in enumerate(((60, -10), (60, 15), (45, -30), (110, 20),
                                (70, -70), (35, -35), (60, -60))):
        for v in (a, b):
            p = base.copy()
            p[i] = math.radians(v)
            out.append(p)
        out.append(base)
    out.append(np.zeros(7))
    steps = [(p * MIRROR if side == "left" else p, None) for p in out]
    return steps + [(steps[-1][0], 1.0), (steps[-1][0], 0.0)]
