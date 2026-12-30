import json
import math
import socket
import time
import cv2
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]

# Full 7-DOF poses in radians: [j1, j2, j3, j4, j5, j6, j7]
# Tune j1/j2/j3/j5/j6/j7 signs against your RViz URDF readout if needed.
DIR_POSES_LEFT_7DOF = {
    "IDLE":     [0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00],
    "UP":       [0.10,  0.55,  0.15, -0.35,  0.00,  0.20,  0.00],
    "DOWN":     [0.00, -0.35,  0.00, -0.10,  0.00, -0.15,  0.00],
    "LEFT":     [0.45,  0.15,  0.25, -0.30,  0.20,  0.10,  0.00],
    "RIGHT":    [-0.25, 0.15, -0.25, -0.30, -0.20, -0.10,  0.00],
    "FORWARD":  [0.00,  0.30,  0.00, -0.95,  0.00,  0.35,  0.15],
    "BACKWARD": [0.00, -0.25, -0.15, -0.50, -0.15, -0.20, -0.10],
}

DIR_POSES_RIGHT_7DOF = {
    "IDLE":     [0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00],
    "UP":       [-0.10, -0.55, -0.15, -0.35,  0.00, -0.20,  0.00],
    "DOWN":     [0.00,  0.35,  0.00, -0.10,  0.00,  0.15,  0.00],
    "LEFT":     [0.25, -0.15,  0.25, -0.30,  0.20,  0.10,  0.00],
    "RIGHT":    [-0.45, -0.15, -0.25, -0.30, -0.20, -0.10,  0.00],
    "FORWARD":  [0.00, -0.30,  0.00, -0.95,  0.00, -0.35, -0.15],
    "BACKWARD": [0.00,  0.25,  0.15, -0.50,  0.15,  0.20,  0.10],
}

JOINT_CLAMP_RAD = 1.55


def classify_hand_direction(sh, wr, is_left: bool) -> str:
    dx = (wr.x - sh.x) if is_left else (sh.x - wr.x)
    dy = sh.y - wr.y
    dz = getattr(sh, "z", 0.0) - getattr(wr, "z", 0.0)

    if abs(dz) > 0.22 and abs(dz) > abs(dx) and abs(dz) > abs(dy):
        return "FORWARD" if dz > 0 else "BACKWARD"
    if abs(dy) > 0.16 and abs(dy) >= abs(dx):
        return "UP" if dy > 0 else "DOWN"
    if abs(dx) > 0.16:
        return "LEFT" if dx > 0 else "RIGHT"
    return "IDLE"


class HandDirection7DOFBridge(Node):
    def __init__(self):
        super().__init__("hand_direction_mimic_7dof")
        self.left_ac = ActionClient(
            self, FollowJointTrajectory, "/left_joint_trajectory_controller/follow_joint_trajectory"
        )
        self.right_ac = ActionClient(
            self, FollowJointTrajectory, "/right_joint_trajectory_controller/follow_joint_trajectory"
        )
        self.last_sent = 0.0
        self.last_pair = (None, None)

    @staticmethod
    def _clamp_vec(q: list[float]) -> list[float]:
        return [max(-JOINT_CLAMP_RAD, min(JOINT_CLAMP_RAD, float(v))) for v in q]

    def send_directions(self, l_dir: str, r_dir: str):
        now = time.monotonic()
        if (l_dir, r_dir) == self.last_pair and (now - self.last_sent) < 1.2:
            return
        if (now - self.last_sent) < 0.45:
            return
        if not (self.left_ac.server_is_ready() and self.right_ac.server_is_ready()):
            return

        q_left = self._clamp_vec(DIR_POSES_LEFT_7DOF.get(l_dir, DIR_POSES_LEFT_7DOF["IDLE"]))
        q_right = self._clamp_vec(DIR_POSES_RIGHT_7DOF.get(r_dir, DIR_POSES_RIGHT_7DOF["IDLE"]))

        for ac, names, q in (
            (self.left_ac, LEFT_JOINTS, q_left),
            (self.right_ac, RIGHT_JOINTS, q_right),
        ):
            traj = JointTrajectory()
            traj.joint_names = names
            pt = JointTrajectoryPoint()
            pt.positions = q
            pt.time_from_start = Duration(sec=0, nanosec=500_000_000)
            traj.points = [pt]
            goal = FollowJointTrajectory.Goal()
            goal.trajectory = traj
            ac.send_goal_async(goal)

        self.last_sent = now
        self.last_pair = (l_dir, r_dir)


def main():
    rclpy.init()
    node = HandDirection7DOFBridge()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cap = cv2.VideoCapture(0)

    pose_det = None
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "pose"):
            pose_det = mp.solutions.pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6)
    except Exception:
        pose_det = None

    l_dir, r_dir = "IDLE", "IDLE"
    try:
        while rclpy.ok() and cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)

            if pose_det is not None:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = pose_det.process(rgb)
                if res.pose_landmarks:
                    lm = res.pose_landmarks.landmark
                    l_dir = classify_hand_direction(lm[11], lm[15], is_left=True)
                    r_dir = classify_hand_direction(lm[12], lm[16], is_left=False)
                    node.send_directions(l_dir, r_dir)

            msg = json.dumps({"left_dir": l_dir, "right_dir": r_dir, "pose": f"L:{l_dir} R:{r_dir}"})
            sock.sendto(msg.encode("utf-8"), ("127.0.0.1", 5005))

            cv2.putText(
                frame,
                f"7-DOF L:{l_dir} | R:{r_dir} (1/2/3/4/0 test, q quit)",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2,
            )
            cv2.imshow("7-DOF Hand Direction Camera", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if pose_det is None:
                keymap = {ord("1"): "UP", ord("2"): "LEFT", ord("3"): "FORWARD", ord("4"): "BACKWARD", ord("0"): "IDLE"}
                if key in keymap:
                    l_dir = r_dir = keymap[key]
                    node.send_directions(l_dir, r_dir)

            rclpy.spin_once(node, timeout_sec=0.01)
    finally:
        if pose_det is not None:
            pose_det.close()
        cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
