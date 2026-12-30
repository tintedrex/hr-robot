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


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


class MoveIt2BothArmsMimic(Node):
    def __init__(self):
        super().__init__("moveit2_both_arms_mimic")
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
        self._busy = False
        self._last_sent = 0.0
        self._l_sh = self._l_el = self._r_sh = self._r_el = 0.0

    def _send_arm(self, client, joints, q):
        if not client.server_is_ready():
            return False
        traj = JointTrajectory()
        traj.joint_names = joints
        pt = JointTrajectoryPoint()
        pt.positions = q
        pt.time_from_start = Duration(sec=0, nanosec=600_000_000)
        traj.points = [pt]

        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        fut = client.send_goal_async(goal)
        fut.add_done_callback(self._on_goal)
        return True

    def _on_goal(self, fut):
        handle = fut.result()
        if not handle or not handle.accepted:
            self._busy = False
            return
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda _: setattr(self, "_busy", False))

    def send_both(self, l_sh, l_el, r_sh, r_el):
        now = time.monotonic()
        if self._busy or (now - self._last_sent) < 0.75:
            return

        q_left = [0.0, clamp(l_sh, -0.4, 0.6), 0.0, clamp(l_el, -1.2, 0.2), 0.0, 0.0, 0.0]
        q_right = [0.0, clamp(-r_sh, -0.6, 0.4), 0.0, clamp(r_el, -1.2, 0.2), 0.0, 0.0, 0.0]

        self._busy = True
        self._last_sent = now
        ok_l = self._send_arm(self._left_ac, LEFT_JOINTS, q_left)
        ok_r = self._send_arm(self._right_ac, RIGHT_JOINTS, q_right)
        if not (ok_l or ok_r):
            self._busy = False


def get_pose_detector():
    try:
        import mediapipe as mp
        if hasattr(mp, "solutions") and hasattr(mp.solutions, "pose"):
            return ("solutions", mp.solutions.pose.Pose(min_detection_confidence=0.6, min_tracking_confidence=0.6))
    except Exception:
        pass
    return ("fallback", None)


def main():
    rclpy.init()
    node = MoveIt2BothArmsMimic()
    cap = cv2.VideoCapture(0)
    mode, detector = get_pose_detector()
    node.get_logger().info(f"Pose detector mode: {mode}")
    alpha = 0.25

    try:
        while rclpy.ok() and cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)

            if mode == "solutions":
                import mediapipe as mp
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                res = detector.process(rgb)
                if res.pose_landmarks:
                    lm = res.pose_landmarks.landmark
                    l_sh, l_el, l_wr = lm[11], lm[13], lm[15]
                    r_sh, r_el, r_wr = lm[12], lm[14], lm[16]

                    raw_l_sh = clamp((l_sh.y - l_wr.y) * 1.2, -0.4, 0.6)
                    raw_l_el = clamp(-(l_el.y - l_sh.y) * 2.0, -1.2, 0.2)
                    raw_r_sh = clamp((r_sh.y - r_wr.y) * 1.2, -0.4, 0.6)
                    raw_r_el = clamp(-(r_el.y - r_sh.y) * 2.0, -1.2, 0.2)

                    node._l_sh = alpha * raw_l_sh + (1 - alpha) * node._l_sh
                    node._l_el = alpha * raw_l_el + (1 - alpha) * node._l_el
                    node._r_sh = alpha * raw_r_sh + (1 - alpha) * node._r_sh
                    node._r_el = alpha * raw_r_el + (1 - alpha) * node._r_el
                    node.send_both(node._l_sh, node._l_el, node._r_sh, node._r_el)
            else:
                # Keyboard fallback so you can still test MoveIt2 both-arms mimic immediately
                k = cv2.waitKey(1) & 0xFF
                if k == ord("q"):
                    break
                if k == ord("w"):
                    node.send_both(0.35, -0.7, 0.35, -0.7)
                elif k == ord("z"):
                    node.send_both(0.0, 0.0, 0.0, 0.0)
                cv2.putText(frame, "Fallback: press w=wave, z=zero, q=quit", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                rclpy.spin_once(node, timeout_sec=0.01)
                cv2.imshow("MoveIt2 Both Arms Mimic", frame)
                continue

            rclpy.spin_once(node, timeout_sec=0.01)
            cv2.imshow("MoveIt2 Both Arms Mimic (q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        if mode == "solutions" and detector is not None:
            detector.close()
        cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
