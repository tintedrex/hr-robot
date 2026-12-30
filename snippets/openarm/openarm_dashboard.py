import math
import threading
import time
import tkinter as tk
from tkinter import ttk

import rclpy
from rclpy.action import ActionClient
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
ALL_ARM_JOINTS = set(LEFT_JOINTS + RIGHT_JOINTS)


def direction_label(joint_name: str, deg: float) -> str:
    if abs(deg) < 0.5:
        return "Center / 0°"
    side = "Left" if "left" in joint_name else "Right"
    sign_word = "+ (Pos)" if deg > 0 else "- (Neg)"
    if joint_name.endswith("joint4"):
        motion = "Bend / Flex" if deg > 0 else "Extend"
    elif joint_name.endswith("joint6"):
        motion = "Wave / Wrist +" if deg > 0 else "Wave / Wrist -"
    else:
        motion = f"{side} {sign_word}"
    return f"{motion} ({sign_word})"


class DashboardBridge(Node):
    def __init__(self, on_status):
        super().__init__("openarm_joint_dashboard")
        self.on_status = on_status

        self._lock = threading.Lock()
        self.latest_deg = {j: 0.0 for j in LEFT_JOINTS + RIGHT_JOINTS}
        self.baseline_deg = dict(self.latest_deg)
        self.msg_count = 0
        self.last_msg_time = 0.0
        self.hz = 0.0
        self.dirty = False

        qos = QoSProfile(
            depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
        )
        # Fallback to RELIABLE if publisher requires it
        try:
            self.create_subscription(JointState, "/joint_states", self._on_joint_states, qos)
        except Exception:
            self.create_subscription(JointState, "/joint_states", self._on_joint_states, 10)

        self._left_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_ac = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )

    def _on_joint_states(self, msg: JointState):
        if not msg.name or not msg.position:
            return
        now = time.monotonic()
        with self._lock:
            changed_any = False
            for name, pos in zip(msg.name, msg.position):
                if name in ALL_ARM_JOINTS and not math.isnan(pos):
                    deg = math.degrees(pos)
                    if abs(deg - self.latest_deg.get(name, 0.0)) > 1e-4:
                        changed_any = True
                    self.latest_deg[name] = deg

            if self.last_msg_time > 0.0:
                dt = now - self.last_msg_time
                if dt > 1e-4:
                    inst_hz = 1.0 / dt
                    self.hz = 0.85 * self.hz + 0.15 * inst_hz
            self.last_msg_time = now
            self.msg_count += 1
            if changed_any or self.msg_count == 1:
                self.dirty = True

    def snapshot(self):
        with self._lock:
            angles = dict(self.latest_deg)
            deltas = {j: angles[j] - self.baseline_deg.get(j, 0.0) for j in LEFT_JOINTS + RIGHT_JOINTS}
            # Roll baseline slowly when stationary so delta highlights active displacement
            max_step = max(
                (abs(angles[j] - self.baseline_deg.get(j, 0.0)) for j in LEFT_JOINTS + RIGHT_JOINTS),
                default=0.0,
            )
            if max_step < 0.05:
                self.baseline_deg = dict(angles)
            count = self.msg_count
            hz = self.hz
            age = (time.monotonic() - self.last_msg_time) if self.last_msg_time > 0 else 999.0
            dirty = self.dirty
            self.dirty = False
        return angles, deltas, count, hz, age, dirty

    def reset_baseline(self):
        with self._lock:
            self.baseline_deg = dict(self.latest_deg)
            self.dirty = True

    def send_pose(self, arm: str, deg_values: list[float], duration_sec: float = 1.5):
        client = self._left_ac if arm == "left" else self._right_ac
        names = LEFT_JOINTS if arm == "left" else RIGHT_JOINTS
        if not client.wait_for_server(timeout_sec=1.5):
            self.on_status(f"{arm.upper()} controller action server not ready")
            return

        traj = JointTrajectory()
        traj.joint_names = names
        pt = JointTrajectoryPoint()
        pt.positions = [math.radians(v) for v in deg_values]
        pt.time_from_start = Duration(
            sec=int(duration_sec),
            nanosec=int((duration_sec % 1.0) * 1e9),
        )
        traj.points = [pt]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        self.on_status(f"Sending {arm} arm goal...")
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal_sent(f, arm))

    def _on_goal_sent(self, fut, arm: str):
        try:
            handle = fut.result()
        except Exception as exc:
            self.on_status(f"{arm} goal error: {exc}")
            return
        if not handle.accepted:
            self.on_status(f"{arm} goal rejected")
            return
        self.on_status(f"{arm} arm executing...")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_goal_done(f, arm))

    def _on_goal_done(self, fut, arm: str):
        try:
            code = fut.result().result.error_code
            self.on_status(f"{arm} arm done (code={code})")
        except Exception as exc:
            self.on_status(f"{arm} result error: {exc}")


class DashboardGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("OpenArm 2.0 Live Dashboard & Controller")
        self.bridge = None
        self.rows = {}
        self.sliders = {"left": [], "right": []}
        self._override_status_until = 0.0
        self._override_status_text = ""

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        self.status_lbl = ttk.Label(top, text="Waiting for /joint_states...", font=("Sans", 10, "bold"))
        self.status_lbl.pack(side="left")

        btns = ttk.Frame(top)
        btns.pack(side="right")
        ttk.Button(btns, text="Zero Both", command=self.zero_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Wave Both", command=self.wave_both).pack(side="left", padx=3)
        ttk.Button(btns, text="Reset Δ", command=self.reset_delta).pack(side="left", padx=3)

        body = ttk.Frame(root, padding=(10, 0, 10, 10))
        body.pack(fill="both", expand=True)

        for col, (arm_key, title, joints) in enumerate(
            [("left", "LEFT ARM", LEFT_JOINTS), ("right", "RIGHT ARM", RIGHT_JOINTS)]
        ):
            box = ttk.LabelFrame(body, text=title, padding=8)
            box.grid(row=0, column=col, padx=6, sticky="nsew")
            body.columnconfigure(col, weight=1)

            for idx, text in enumerate(["Joint", "Angle", "Δ", "Direction", "Target (deg)"]):
                ttk.Label(box, text=text, font=("Sans", 9, "bold")).grid(row=0, column=idx, sticky="w", padx=3)

            for r, jname in enumerate(joints, start=1):
                lbl_j = ttk.Label(box, text=jname.replace("openarm_", ""))
                lbl_a = ttk.Label(box, text="+0.0°", width=8, anchor="e")
                lbl_d = ttk.Label(box, text="+0.0", width=7, anchor="e")
                lbl_dir = ttk.Label(box, text="Center / 0°", width=20)
                slider = tk.Scale(box, from_=-90, to=90, orient="horizontal", length=110, resolution=1, showvalue=False)

                lbl_j.grid(row=r, column=0, sticky="w", pady=1, padx=3)
                lbl_a.grid(row=r, column=1, sticky="e", pady=1, padx=3)
                lbl_d.grid(row=r, column=2, sticky="e", pady=1, padx=3)
                lbl_dir.grid(row=r, column=3, sticky="w", pady=1, padx=3)
                slider.grid(row=r, column=4, sticky="w", pady=1, padx=3)

                self.rows[jname] = (lbl_a, lbl_d, lbl_dir)
                self.sliders[arm_key].append(slider)

            ttk.Button(
                box,
                text=f"Move {title}",
                command=lambda k=arm_key: self.apply_arm(k),
            ).grid(row=len(joints) + 1, column=0, columnspan=5, pady=(6, 0), sticky="ew")

        self.root.after(50, self._poll_ui)

    def set_status(self, text: str):
        self._override_status_text = text
        self._override_status_until = time.monotonic() + 3.0

    def reset_delta(self):
        if self.bridge:
            self.bridge.reset_baseline()

    def apply_arm(self, arm_key: str):
        if not self.bridge:
            return
        vals = [float(s.get()) for s in self.sliders[arm_key]]
        threading.Thread(target=self.bridge.send_pose, args=(arm_key, vals, 1.5), daemon=True).start()

    def zero_both(self):
        if not self.bridge:
            return
        for k in ("left", "right"):
            for s in self.sliders[k]:
                s.set(0)
            threading.Thread(target=self.bridge.send_pose, args=(k, [0.0] * 7, 1.5), daemon=True).start()

    def wave_both(self):
        if not self.bridge:
            return
        left_wave = [17.0, 11.0, 0.0, -45.0, 0.0, 45.0, 0.0]
        right_wave = [-17.0, -11.0, 0.0, -45.0, 0.0, -45.0, 0.0]
        for s, v in zip(self.sliders["left"], left_wave):
            s.set(v)
        for s, v in zip(self.sliders["right"], right_wave):
            s.set(v)
        threading.Thread(target=self.bridge.send_pose, args=("left", left_wave, 1.5), daemon=True).start()
        threading.Thread(target=self.bridge.send_pose, args=("right", right_wave, 1.5), daemon=True).start()

    def _poll_ui(self):
        if self.bridge:
            angles, deltas, count, hz, age, dirty = self.bridge.snapshot()
            now = time.monotonic()
            if count == 0 or age > 2.0:
                status = f"Stale / Waiting (/joint_states age={age:.1f}s)"
            else:
                moving = any(abs(d) >= 0.5 for d in deltas.values())
                tag = " [MOVING]" if moving else ""
                status = f"Live{tag} | {hz:.0f} Hz | msgs: {count}"
            if now < self._override_status_until:
                status = f"{self._override_status_text}  ||  {status}"
            self.status_lbl.config(text=status)

            if dirty or count <= 2:
                for jname, (lbl_a, lbl_d, lbl_dir) in self.rows.items():
                    deg = angles.get(jname, 0.0)
                    delta = deltas.get(jname, 0.0)
                    lbl_a.config(text=f"{deg:+.1f}°")
                    lbl_d.config(text=f"{delta:+.1f}")
                    lbl_dir.config(text=direction_label(jname, deg))

        self.root.after(50, self._poll_ui)


def main():
    rclpy.init()
    root = tk.Tk()
    gui = DashboardGUI(root)
    bridge = DashboardBridge(gui.set_status)
    gui.bridge = bridge

    executor = SingleThreadedExecutor()
    executor.add_node(bridge)
    stop_event = threading.Event()

    def _spin():
        while not stop_event.is_set() and rclpy.ok():
            executor.spin_once(timeout_sec=0.05)

    t = threading.Thread(target=_spin, daemon=True)
    t.start()
    try:
        root.mainloop()
    finally:
        stop_event.set()
        t.join(timeout=1.0)
        executor.remove_node(bridge)
        bridge.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
