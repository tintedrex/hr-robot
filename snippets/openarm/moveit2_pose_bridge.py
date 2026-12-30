import math
import time
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

LEFT = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT = [f"openarm_right_joint{i}" for i in range(1, 8)]


class Bridge(Node):
    def __init__(self):
        super().__init__("moveit2_pose_bridge")
        self.l_ac = ActionClient(self, FollowJointTrajectory, "/left_joint_trajectory_controller/follow_joint_trajectory")
        self.r_ac = ActionClient(self, FollowJointTrajectory, "/right_joint_trajectory_controller/follow_joint_trajectory")

    def send_both(self, l_deg, r_deg, dur=1.2):
        self.l_ac.wait_for_server(timeout_sec=5.0)
        self.r_ac.wait_for_server(timeout_sec=5.0)
        d = Duration(sec=int(dur), nanosec=int((dur % 1.0) * 1e9))
        for ac, names, degs in ((self.l_ac, LEFT, l_deg), (self.r_ac, RIGHT, r_deg)):
            traj = JointTrajectory(joint_names=names)
            traj.points = [JointTrajectoryPoint(positions=[math.radians(x) for x in degs], time_from_start=d)]
            ac.send_goal_async(FollowJointTrajectory.Goal(trajectory=traj))


def main():
    rclpy.init()
    node = Bridge()
    node.send_both([0, 20, 0, -40, 0, 0, 0], [0, -20, 0, -40, 0, 0, 0], 1.2)
    t0 = time.monotonic()
    while time.monotonic() - t0 < 2.0:
        rclpy.spin_once(node, timeout_sec=0.05)
    node.send_both([0] * 7, [0] * 7, 1.2)
    t0 = time.monotonic()
    while time.monotonic() - t0 < 2.0:
        rclpy.spin_once(node, timeout_sec=0.05)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
