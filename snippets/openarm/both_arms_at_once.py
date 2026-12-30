import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class BothArmsSimultaneous(Node):
    def __init__(self):
        super().__init__("both_arms_simultaneous")
        self._left_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._right_client = ActionClient(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
        )
        self._done = 0

    def _build_traj(self, prefix: str, points_sec: list[tuple[list[float], int]]) -> JointTrajectory:
        traj = JointTrajectory()
        traj.joint_names = [f"{prefix}_joint{i}" for i in range(1, 8)]
        for pos, sec in points_sec:
            pt = JointTrajectoryPoint()
            pt.positions = pos
            pt.time_from_start = Duration(sec=sec, nanosec=0)
            traj.points.append(pt)
        return traj

    def _send(self, client: ActionClient, name: str, traj: JointTrajectory):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory = traj
        fut = client.send_goal_async(goal)
        fut.add_done_callback(lambda f: self._on_goal(f, name))

    def _on_goal(self, fut, name: str):
        handle = fut.result()
        if not handle.accepted:
            self.get_logger().error(f"{name} goal rejected")
            self._finish()
            return
        self.get_logger().info(f"{name} goal accepted")
        res_fut = handle.get_result_async()
        res_fut.add_done_callback(lambda f: self._on_done(f, name))

    def _on_done(self, fut, name: str):
        code = fut.result().result.error_code
        self.get_logger().info(f"{name} finished (error_code={code})")
        self._finish()

    def _finish(self):
        self._done += 1
        if self._done >= 2:
            rclpy.shutdown()

    def run(self):
        self.get_logger().info("Waiting for both arm action servers...")
        self._left_client.wait_for_server()
        self._right_client.wait_for_server()

        left_pts = [
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.6, 0.0], 2),
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.1, 0.0], 3),
            ([0.25, 0.2, 0.0, -0.7, 0.0, 0.6, 0.0], 4),
            ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 6),
        ]

        right_pts = [
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.6, 0.0], 2),
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.1, 0.0], 3),
            ([-0.25, -0.2, 0.0, -0.7, 0.0, -0.6, 0.0], 4),
            ([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 6),
        ]

        self._send(self._left_client, "left", self._build_traj("openarm_left", left_pts))
        self._send(self._right_client, "right", self._build_traj("openarm_right", right_pts))


def main():
    rclpy.init()
    node = BothArmsSimultaneous()
    node.run()
    rclpy.spin(node)


if __name__ == "__main__":
    main()
