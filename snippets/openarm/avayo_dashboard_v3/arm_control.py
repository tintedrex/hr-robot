"""Moves both arms smoothly to their targets, on ROS 2 or in the built-in simulation."""
import threading
import time

import numpy as np

import openarm_kinematics as kin
from openarm_kinematics import SIDES

RATE = 100.0            # commands per second
MAX_SPEED = np.radians(120)   # joint speed at 100 % on the speed slider
MAX_ACCEL = np.radians(400)
MAX_LEAD = 0.35         # rad: how far a command may run ahead of the real joint
GRIPPER_SPEED = 2.0      # full strokes per second at 100 % on the speed slider
TRACK_TIMEOUT = 0.4     # s: hold still if the camera loses the arm for this long
STATE_TIMEOUT = 0.5     # s: stop if joint feedback disappears


class SimLink:
    """Stands in for the robot when ROS 2 is not running."""
    name = "SIMULATION (no ROS)"

    def __init__(self):
        self._q = {s: np.zeros(7) for s in SIDES}
        self._grip = {s: 0.0 for s in SIDES}

    def grippers(self):
        return dict(self._grip)

    def send_gripper(self, side, opening):
        self._grip[side] = opening
        return True

    def joints(self):
        return {s: q.copy() for s, q in self._q.items()}

    def send(self, side, q):
        self._q[side] = q.copy()
        return True

    def status(self):
        return True, self.name

    def close(self):
        pass


class RosLink:
    """Reads /joint_states and streams to whichever OpenArm controller is running."""

    def __init__(self, namespace=""):
        import rclpy
        from rclpy.executors import SingleThreadedExecutor
        from sensor_msgs.msg import JointState
        from std_msgs.msg import Float64MultiArray
        from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
        from builtin_interfaces.msg import Duration
        self._rclpy = rclpy
        self._Array, self._Traj, self._Point = Float64MultiArray, JointTrajectory, JointTrajectoryPoint
        # Must be shorter than the gap between commands: OpenArm's controllers use
        # interpolation_method "none", which ignores a point until its time has come.
        self._step_time = Duration(nanosec=1_000_000)
        rclpy.init()
        self.node = rclpy.create_node("avayo_dashboard")
        ns = "/" + namespace.strip("/") if namespace.strip("/") else ""
        self._q, self._t, self._grip = {}, {}, {}
        self._grip_pubs = {s: self.node.create_publisher(
            JointTrajectory, f"{ns}/{s}_gripper_controller/joint_trajectory", 1) for s in SIDES}
        self._pubs = {
            s: [(self.node.create_publisher(kind, ns + topic.format(s), 1), kind)
                for topic, kind in (
                    ("/{}_joint_trajectory_controller/joint_trajectory", JointTrajectory),
                    ("/{}_arm_controller/joint_trajectory", JointTrajectory),
                    ("/{}_forward_position_controller/commands", Float64MultiArray))]
            for s in SIDES}
        self._active = {s: None for s in SIDES}
        self.node.create_subscription(JointState, ns + "/joint_states", self._on_state, 10)
        self.node.create_timer(0.5, self._find_controllers)
        self._executor = SingleThreadedExecutor()
        self._executor.add_node(self.node)
        self._thread = threading.Thread(target=self._spin, daemon=True)
        self._thread.start()

    def _spin(self):
        try:
            self._executor.spin()
        except Exception:  # raised by Ctrl+C or shutdown; feedback then times out
            pass

    def _on_state(self, msg):
        values = dict(zip(msg.name, msg.position))
        for s in SIDES:
            q = [values.get(n) for n in kin.JOINT_NAMES[s]]
            if None not in q:
                self._q[s], self._t[s] = np.array(q), time.monotonic()
            g = values.get(kin.GRIPPER_JOINT[s])
            if g is not None:
                self._grip[s] = min(1.0, max(0.0, g / kin.GRIPPER_OPEN[s]))

    def _find_controllers(self):
        for s in SIDES:
            self._active[s] = next(
                (p for p in self._pubs[s] if p[0].get_subscription_count() > 0), None)

    def joints(self):
        now = time.monotonic()
        return {s: self._q[s].copy() for s in list(self._q) if now - self._t[s] < STATE_TIMEOUT}

    def grippers(self):
        """How far each gripper is open, 0 to 1."""
        seen = self.joints()
        return {s: g for s, g in list(self._grip.items()) if s in seen}

    def send_gripper(self, side, opening):
        pub = self._grip_pubs[side]
        if pub.get_subscription_count() == 0:
            return False
        pub.publish(self._Traj(
            joint_names=[kin.GRIPPER_JOINT[side]],
            points=[self._Point(positions=[opening * kin.GRIPPER_OPEN[side]],
                                time_from_start=self._step_time)]))
        return True

    def send(self, side, q):
        if self._active[side] is None:
            return False
        pub, kind = self._active[side]
        if kind is self._Array:
            pub.publish(self._Array(data=q.tolist()))
        else:
            pub.publish(self._Traj(
                joint_names=kin.JOINT_NAMES[side],
                points=[self._Point(positions=q.tolist(), time_from_start=self._step_time)]))
        return True

    def status(self):
        seen = self.joints()
        no_joints = [s for s in SIDES if s not in seen]
        no_controller = [s for s in SIDES if self._active[s] is None]
        if no_joints:
            return False, "ROS: no joint_states for " + " + ".join(no_joints)
        if no_controller:
            return False, "ROS: no controller for " + " + ".join(no_controller)
        return True, "ROS: joints OK | controllers OK"

    def close(self):
        self._executor.shutdown(timeout_sec=1.0)
        self._thread.join(1.0)
        self.node.destroy_node()
        self._rclpy.try_shutdown()


class ArmControl(threading.Thread):
    """IDLE sends nothing. POSE and DEMO run waypoints. MIMIC follows the camera."""

    def __init__(self, link):
        super().__init__(daemon=True)
        self.link = link
        self.lock = threading.Lock()
        self.mode = "IDLE"
        self.label = ""
        self.sides = SIDES
        self.speed = 0.5
        self.tracker = None
        self.note = ""
        self.actual = {}
        self.grip = {}         # measured opening, 0 to 1
        self.grip_cmd = {}
        self.following = {}    # side -> which of joints 1 to 7 and gripper the camera drives
        self.cmd = {s: np.zeros(7) for s in SIDES}
        self._vel = {s: np.zeros(7) for s in SIDES}
        self._way = {}
        self._halt = threading.Event()

    # Called from the window.
    def stop_moving(self, note="Stopped"):
        with self.lock:
            self._idle(note)

    def go(self, name, sides):
        self._start("POSE", name, sides, {s: [(kin.pose(name, s), None)] for s in sides})

    def move_gripper(self, opening, sides):
        """The arm holds still (None) while the gripper moves."""
        self._start("POSE", "Open gripper" if opening else "Close gripper", sides,
                    {s: [(None, opening)] for s in sides})

    def demo(self, sides):
        self._start("DEMO", "Demo: joints 1 to 7", sides, {s: kin.demo_poses(s) for s in sides})

    def mimic(self, tracker, sides):
        self.tracker = tracker
        self._start("MIMIC", "Mimic me", sides, {})

    def _start(self, mode, label, sides, way):
        with self.lock:
            missing = [s for s in sides if s not in self.actual]
            if missing:
                self._idle("Cannot move: no joint feedback for " + " + ".join(missing))
                return
            if self.mode == "IDLE":  # start from where the arms really are
                for s in self.actual:
                    self.cmd[s] = self.actual[s].copy()
                    self._vel[s][:] = 0
                self.grip_cmd = dict(self.grip)
            self.mode, self.label, self.sides, self._way, self.note = mode, label, tuple(sides), way, ""

    def _idle(self, note):
        self.mode, self.label, self.note, self._way = "IDLE", "", note, {}
        self.following = {}

    def close(self):
        self._halt.set()
        self.join(1.0)
        self.link.close()

    def run(self):
        period = 1 / RATE
        due = time.monotonic()
        while not self._halt.is_set():
            try:
                with self.lock:
                    self._step(period)
            except Exception as e:
                with self.lock:
                    self._idle(f"Stopped: {e}")
            due = max(due + period, time.monotonic())
            time.sleep(max(0.0, due - time.monotonic()))

    def _arrived(self, side, step):
        q, opening = step
        return ((q is None or np.abs(q - self.cmd[side]).max() < 0.02)
                and (opening is None or side not in self.grip
                     or abs(self.grip_cmd.get(side, self.grip[side]) - opening) < 0.01))

    def _targets(self):
        """{side: (joint angles, gripper opening)}; None means leave that alone."""
        if self.mode == "MIMIC":
            now = time.monotonic()
            found = dict(self.tracker.targets) if self.tracker else {}
            out, self.following = {}, {}
            for s, t in found.items():
                if s in self.sides and now - t.time < TRACK_TIMEOUT:
                    # Joints the camera cannot see keep their last command.
                    out[s] = (np.where(t.following[:7], t.q, self.cmd[s]), t.gripper)
                    self.following[s] = t.following
            return out
        if self._way and all(self._arrived(s, w[0]) for s, w in self._way.items()):
            if len(next(iter(self._way.values()))) > 1:
                for w in self._way.values():
                    w.pop(0)
            else:
                self._idle(f"{self.label} finished")
                return {}
        return {s: w[0] for s, w in self._way.items()}

    def _step(self, dt):
        self.actual = self.link.joints()
        self.grip = self.link.grippers()
        if self.mode == "IDLE":
            for s, q in self.actual.items():
                self.cmd[s] = q.copy()
                self._vel[s][:] = 0
            return
        if any(s not in self.actual for s in self.sides):
            self._idle("Stopped: joint feedback lost")
            return
        targets = self._targets()
        if self.mode == "IDLE":
            return
        # An arm that is not being driven is where the robot says it is.
        now = {s: self.cmd[s] if s in self.sides else self.actual.get(s, self.cmd[s])
               for s in SIDES}
        wanted = {s: q.copy() for s, q in now.items()}
        top = MAX_SPEED * self.speed
        for s in self.sides:
            goal = targets.get(s, (None, None))[0]
            err = np.zeros(7) if goal is None else goal - now[s]
            v = np.sign(err) * np.minimum(top, np.minimum(6 * np.abs(err),
                                                          np.sqrt(MAX_ACCEL * np.abs(err))))
            v = np.clip(v, self._vel[s] - MAX_ACCEL * dt, self._vel[s] + MAX_ACCEL * dt)
            q = now[s] + v * dt
            q = np.clip(q, self.actual[s] - MAX_LEAD, self.actual[s] + MAX_LEAD)
            wanted[s] = np.clip(q, kin.LIMITS[s][:, 0], kin.LIMITS[s][:, 1])
        new, limited = kin.guarded_step(now, wanted)
        for s in self.sides:
            self._vel[s] = (new[s] - now[s]) / dt
            self.cmd[s] = new[s]
            if not self.link.send(s, new[s]):
                self._idle(f"Stopped: no controller is listening for the {s} arm")
                return
        no_gripper = []
        for s, (_, opening) in targets.items():
            if opening is None:
                continue
            if s not in self.grip:
                no_gripper.append(s)
                continue
            step = GRIPPER_SPEED * self.speed * dt
            old = self.grip_cmd.get(s, self.grip[s])
            self.grip_cmd[s] = old + min(step, max(-step, opening - old))
            if not self.link.send_gripper(s, self.grip_cmd[s]):
                no_gripper.append(s)
        lost = [s for s in self.sides if s not in targets]
        self.note = ("Holding: arms too close together or to the column" if limited else
                     "Camera cannot see arm for robot " + " + ".join(lost) if lost else
                     "No gripper controller for " + " + ".join(no_gripper) if no_gripper else "")
