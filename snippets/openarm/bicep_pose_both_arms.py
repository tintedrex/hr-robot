import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class BothArmsBicepPose(Node):
    def __init__(self):
        super().__init__("both_arms_bicep_pose")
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

    def _make_traj(self, prefix: str, points: list[tuple[list[float], int]]) -> JointTrajectory:
        traj = JointTrajectory()
        traj.joint_names = [f"{prefix}_joint{i}" for i in range(1, 8)]
        for positions, sec in points:
            pt = JointTrajectoryPoint()
            pt.positions = positions
            pt.time_from_start = Duration(sec=sec, nanosec=0)
            traj.points.append(pt)
        return traj

    def _send_goal(self, client: ActionClient, name: str, traj: JointTrajectory):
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
        res_fut.add_done_callback(lambda f: self._on_result(f, name))

    def _on_result(self, fut, name: str):
        code = fut.result().result.error_code
        self.get_logger().info(f"{name} finished (error_code={code})")
        self._finish()

    def _finish(self):
        self._done += 1
        if self._done >= 2:
            rclpy.shutdown()

    def run(self):
        self.get_logger().info("Waiting for left and right trajectory action servers...")
        self._left_client.wait_for_server()
        self._right_client.wait_for_server()

        # [joint1, joint2, joint3, joint4 (elbow), joint5, joint6, joint7]
        LEFT_BICEP = [0.0, -0.5, 0.0, 1.5, 0.0, 0.0, 0.0]
        RIGHT_BICEP = [0.0, 0.5, 0.0, 1.5, 0.0, 0.0, 0.0]
        ZERO_POSE = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        left_points = [
            (LEFT_BICEP, 3),
            (LEFT_BICEP, 5),
            (ZERO_POSE, 8),
        ]
        right_points = [
            (RIGHT_BICEP, 3),
            (RIGHT_BICEP, 5),
            (ZERO_POSE, 8),
        ]

        self._send_goal(self._left_client, "left", self._make_traj("openarm_left", left_points))
        self._send_goal(self._right_client, "right", self._make_traj("openarm_right", right_points))


def main():
    rclpy.init()
    node = BothArmsBicepPose()
    node.run()
    rclpy.spin(node)


if __name__ == "__main__":
    main()
