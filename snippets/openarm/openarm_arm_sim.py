import argparse
import math
import threading
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState

LEFT_JOINTS = [f"openarm_left_joint{i}" for i in range(1, 8)]
RIGHT_JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
ALL_JOINTS = (
    ["openarm_left_finger_joint1"]
    + LEFT_JOINTS
    + ["openarm_right_finger_joint1"]
    + RIGHT_JOINTS
)


def _dur_to_sec(d: Duration) -> float:
    return float(d.sec) + float(d.nanosec) * 1e-9


class OpenArmSimNode(Node):
    def __init__(self, rate_hz: float = 50.0):
        super().__init__("openarm_arm_sim")
        self._lock = threading.Lock()
        self._positions = {name: 0.0 for name in ALL_JOINTS}
        self._velocities = {name: 0.0 for name in ALL_JOINTS}

        self._pub = self.create_publisher(JointState, "/joint_states", 10)

        ActionServer(
            self,
            FollowJointTrajectory,
            "/left_joint_trajectory_controller/follow_joint_trajectory",
            execute_callback=self._exec_left,
            goal_callback=self._goal_cb,
            cancel_callback=self._cancel_cb,
        )
        ActionServer(
            self,
            FollowJointTrajectory,
            "/right_joint_trajectory_controller/follow_joint_trajectory",
            execute_callback=self._exec_right,
            goal_callback=self._goal_cb,
            cancel_callback=self._cancel_cb,
        )

        self._timer = self.create_timer(1.0 / rate_hz, self._publish_state)
        self.get_logger().info("OpenArm 2.0 arm simulator started (publishing /joint_states + action servers).")

    def _goal_cb(self, goal_request):
        return GoalResponse.ACCEPT

    def _cancel_cb(self, goal_handle):
        return CancelResponse.ACCEPT

    def set_joint_positions(self, updates: dict[str, float]):
        with self._lock:
            for k, v in updates.items():
                if k in self._positions:
                    prev = self._positions[k]
                    self._positions[k] = float(v)
                    self._velocities[k] = (float(v) - prev) * 20.0

    def _publish_state(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "base_link"
        with self._lock:
            msg.name = list(ALL_JOINTS)
            msg.position = [self._positions[n] for n in ALL_JOINTS]
            msg.velocity = [self._velocities[n] for n in ALL_JOINTS]
            msg.effort = [0.0 for _ in ALL_JOINTS]
        self._pub.publish(msg)

    async def _exec_left(self, goal_handle):
        return await self._execute_trajectory(goal_handle, "left")

    async def _exec_right(self, goal_handle):
        return await self._execute_trajectory(goal_handle, "right")

    async def _execute_trajectory(self, goal_handle, arm_label: str):
        traj = goal_handle.request.trajectory
        joint_names = list(traj.joint_names)
        points = list(traj.points)

        if not points:
            goal_handle.succeed()
            res = FollowJointTrajectory.Result()
            res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
            return res

        with self._lock:
            start_pos = [self._positions.get(n, 0.0) for n in joint_names]

        prev_t = 0.0
        prev_pos = start_pos

        for pt in points:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                res = FollowJointTrajectory.Result()
                res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
                return res

            target_t = max(prev_t + 0.05, _dur_to_sec(pt.time_from_start))
            target_pos = list(pt.positions)
            duration = target_t - prev_t
            steps = max(1, int(duration * 50.0))

            for s in range(1, steps + 1):
                alpha = s / steps
                # Smooth cosine ease-in/out
                smooth = 0.5 - 0.5 * math.cos(math.pi * alpha)
                updates = {}
                for idx, jname in enumerate(joint_names):
                    if idx < len(target_pos):
                        p0 = prev_pos[idx]
                        p1 = target_pos[idx]
                        updates[jname] = p0 + (p1 - p0) * smooth
                self.set_joint_positions(updates)
                time.sleep(duration / steps)

            prev_t = target_t
            prev_pos = target_pos

        with self._lock:
            for n in joint_names:
                self._velocities[n] = 0.0

        goal_handle.succeed()
        res = FollowJointTrajectory.Result()
        res.error_code = FollowJointTrajectory.Result.SUCCESSFUL
        self.get_logger().info(f"{arm_label} trajectory completed.")
        return res


def _demo_motion_loop(sim: OpenArmSimNode):
    time.sleep(1.5)
    poses = [
        # Bicep pose
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.0, -0.5, 0.0, 1.5, 0.0, 0.0, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([0.0, 0.5, 0.0, 1.5, 0.0, 0.0, 0.0], 1)},
            },
            2.0,
        ),
        # Wave 1
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.3, 0.2, 0.0, -0.8, 0.0, 0.8, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([-0.3, -0.2, 0.0, -0.8, 0.0, -0.8, 0.0], 1)},
            },
            2.0,
        ),
        # Wave 2
        (
            {
                **{f"openarm_left_joint{i}": v for i, v in enumerate([0.3, 0.2, 0.0, -0.8, 0.0, 0.0, 0.0], 1)},
                **{f"openarm_right_joint{i}": v for i, v in enumerate([-0.3, -0.2, 0.0, -0.8, 0.0, 0.0, 0.0], 1)},
            },
            1.5,
        ),
        # Zero
        ({n: 0.0 for n in LEFT_JOINTS + RIGHT_JOINTS}, 2.0),
    ]
    while rclpy.ok():
        for target, dur in poses:
            if not rclpy.ok():
                return
            with sim._lock:
                start = {k: sim._positions[k] for k in target}
            steps = max(1, int(dur * 50))
            for s in range(1, steps + 1):
                if not rclpy.ok():
                    return
                smooth = 0.5 - 0.5 * math.cos(math.pi * (s / steps))
                sim.set_joint_positions({k: start[k] + (v - start[k]) * smooth for k, v in target.items()})
                time.sleep(dur / steps)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Continuously displace both arms in a demo loop")
    args = parser.parse_args()

    rclpy.init()
    node = OpenArmSimNode()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    if args.demo:
        threading.Thread(target=_demo_motion_loop, args=(node,), daemon=True).start()

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.remove_node(node)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
