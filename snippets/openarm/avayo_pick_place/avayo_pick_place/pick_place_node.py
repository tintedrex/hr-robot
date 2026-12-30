#!/usr/bin/env python3
"""Pick an object from one place on a table and put it at another place.

Robot: OpenArm 2.0 (right arm), simulated. MoveIt 2 (move_group) must be running.

This node is the "manager". It does not calculate motion itself. It asks:
  /compute_ik              hand pose  -> joint angles            (inverse kinematics)
  /move_action             joint goal -> safe path, then execute (motion planning)
  /compute_cartesian_path  straight-line hand motion
  /execute_trajectory      run that straight line
  /apply_planning_scene    add table and object, attach / detach the object
"""
import math
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from geometry_msgs.msg import Point, Pose, Quaternion
from moveit_msgs.action import ExecuteTrajectory, MoveGroup
from moveit_msgs.msg import (AttachedCollisionObject, CollisionObject, Constraints,
                             JointConstraint, MoveItErrorCodes, PlanningScene)
from moveit_msgs.srv import ApplyPlanningScene, GetCartesianPath, GetPositionIK
from shape_msgs.msg import SolidPrimitive
from trajectory_msgs.msg import JointTrajectoryPoint

# ---------------- names, taken from the OpenArm 2.0 URDF / SRDF ----------------
ARM = 'right_arm'
ARM_JOINTS = [f'openarm_right_joint{i}' for i in range(1, 8)]
HAND = 'openarm_right_ee_base_link'
FINGERS = ['openarm_right_ee_link1', 'openarm_right_ee_link2']
GRIPPER_JOINT = 'openarm_right_finger_joint1'
GRIPPER_ACTION = '/right_gripper_controller/follow_joint_trajectory'
WORLD = 'world'

# ---------------- hand geometry ----------------
GRASP_DEPTH = 0.138    # m, from the hand frame to the point between the fingertips
GRIPPER_OPEN = -0.70   # rad (URDF limits: -0.7854 = fully open, 0 = closed)


class PickPlace(Node):

    def __init__(self):
        super().__init__('pick_place')

        # Parameters: change them from the command line with  -p name:=value
        self.declare_parameter('pick', [0.38, -0.15])    # object x, y (m)
        self.declare_parameter('place', [0.38, -0.32])   # target x, y (m)
        self.declare_parameter('table_height', 0.42)     # top surface z (m)
        self.declare_parameter('object_radius', 0.02)
        self.declare_parameter('object_height', 0.12)
        self.declare_parameter('gripper_closed', -0.08)  # rad, for a 4 cm wide object
        self.declare_parameter('approach', 0.08)         # straight approach distance (m)
        self.declare_parameter('lift', 0.08)             # lift distance (m)
        self.declare_parameter('speed', 0.3)             # 0..1

        def value(name):
            return self.get_parameter(name).value
        self.pick_xy, self.place_xy = list(value('pick')), list(value('place'))
        self.table_z = value('table_height')
        self.radius, self.height = value('object_radius'), value('object_height')
        self.closed = value('gripper_closed')
        self.approach, self.lift = value('approach'), value('lift')
        self.speed = value('speed')

        self.ik = self.create_client(GetPositionIK, '/compute_ik')
        self.cartesian = self.create_client(GetCartesianPath, '/compute_cartesian_path')
        self.scene = self.create_client(ApplyPlanningScene, '/apply_planning_scene')
        self.move = ActionClient(self, MoveGroup, '/move_action')
        self.execute = ActionClient(self, ExecuteTrajectory, '/execute_trajectory')
        self.gripper = ActionClient(self, FollowJointTrajectory, GRIPPER_ACTION)

    # ================= small helpers =================
    def wait_for_servers(self):
        for client in (self.ik, self.cartesian, self.scene):
            if not client.wait_for_service(timeout_sec=20.0):
                raise RuntimeError(f'{client.srv_name} not found. Is MoveIt running?')
        for client in (self.move, self.execute, self.gripper):
            if not client.wait_for_server(timeout_sec=20.0):
                raise RuntimeError('An action server is missing. Is MoveIt running?')

    def wait(self, future):
        rclpy.spin_until_future_complete(self, future)
        return future.result()

    def call(self, client, request):
        return self.wait(client.call_async(request))

    def run_action(self, client, goal):
        handle = self.wait(client.send_goal_async(goal))
        if not handle.accepted:
            raise RuntimeError('Goal was rejected')
        return self.wait(handle.get_result_async()).result

    @staticmethod
    def check(code, what):
        if code.val != MoveItErrorCodes.SUCCESS:
            raise RuntimeError(f'{what} failed (MoveIt error code {code.val})')

    # ================= planning scene: the robot's picture of the world =================
    def apply(self, scene):
        scene.is_diff = True             # "is_diff" = change only what I send
        scene.robot_state.is_diff = True
        if not self.call(self.scene, ApplyPlanningScene.Request(scene=scene)).success:
            raise RuntimeError('Could not update the planning scene')

    @staticmethod
    def shape(name, kind, dimensions, x, y, z):
        obj = CollisionObject(id=name, operation=CollisionObject.ADD)
        obj.header.frame_id = WORLD
        obj.pose.position = Point(x=x, y=y, z=z)
        obj.pose.orientation.w = 1.0
        obj.primitives = [SolidPrimitive(type=kind, dimensions=dimensions)]
        obj.primitive_poses = [Pose()]
        return obj

    def add_scene(self):
        # If an earlier run stopped half way, the object may still be in the hand.
        old = AttachedCollisionObject(link_name=HAND)
        old.object = CollisionObject(id='object', operation=CollisionObject.REMOVE)
        cleanup = PlanningScene()
        cleanup.robot_state.attached_collision_objects = [old]
        self.apply(cleanup)

        table = self.shape('table', SolidPrimitive.BOX, [0.40, 0.80, 0.02],
                           0.48, -0.20, self.table_z - 0.01)
        # 1 mm gap, so MoveIt does not report "object touches table"
        obj = self.shape('object', SolidPrimitive.CYLINDER, [self.height, self.radius],
                         *self.pick_xy, self.object_z())
        scene = PlanningScene()
        scene.world.collision_objects = [table, obj]
        self.apply(scene)

    def object_z(self):
        return self.table_z + self.height / 2 + 0.001

    def attach(self):
        """From now on the object moves together with the hand."""
        held = AttachedCollisionObject(link_name=HAND, touch_links=[HAND] + FINGERS)
        held.object = CollisionObject(id='object', operation=CollisionObject.ADD)
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [held]
        self.apply(scene)

    def detach(self):
        """The object stays where it is; the hand is free again."""
        held = AttachedCollisionObject(link_name=HAND)
        held.object = CollisionObject(id='object', operation=CollisionObject.REMOVE)
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [held]
        self.apply(scene)

    # ================= motion =================
    def move_gripper(self, angle):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [GRIPPER_JOINT]
        goal.trajectory.points = [JointTrajectoryPoint(
            positions=[angle], time_from_start=Duration(sec=1))]
        result = self.run_action(self.gripper, goal)
        if result.error_code != FollowJointTrajectory.Result.SUCCESSFUL:
            raise RuntimeError(f'Gripper failed: {result.error_string}')

    def move_joints(self, angles, what):
        """Plan a collision-free path to these joint angles and execute it."""
        goal = MoveGroup.Goal()
        request = goal.request
        request.group_name = ARM
        request.num_planning_attempts = 5
        request.allowed_planning_time = 5.0
        request.max_velocity_scaling_factor = self.speed
        request.max_acceleration_scaling_factor = self.speed
        request.start_state.is_diff = True     # start from the current state
        request.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=name, position=angle, tolerance_above=0.001,
                            tolerance_below=0.001, weight=1.0)
            for name, angle in zip(ARM_JOINTS, angles)])]
        goal.planning_options.planning_scene_diff.is_diff = True
        goal.planning_options.planning_scene_diff.robot_state.is_diff = True
        # The planner is random, so one attempt can fail. Ask again if no path was found.
        # (Execution errors are not repeated.)
        retry = (MoveItErrorCodes.PLANNING_FAILED, MoveItErrorCodes.INVALID_MOTION_PLAN,
                 MoveItErrorCodes.TIMED_OUT)
        for attempt in range(1, 11):
            code = self.run_action(self.move, goal).error_code
            if code.val not in retry:
                break
            self.get_logger().warn(f'{what}: no valid path, attempt {attempt} of 10')
        self.check(code, what)

    def cartesian_path(self, target, start=None):
        """Straight line of the hand. Returns the service response."""
        request = GetCartesianPath.Request()
        request.header.frame_id = WORLD
        request.group_name = ARM
        request.link_name = HAND
        request.waypoints = [target]
        request.max_step = 0.005               # check every 5 mm
        request.avoid_collisions = True
        request.max_velocity_scaling_factor = self.speed / 2
        request.max_acceleration_scaling_factor = self.speed / 2
        if start is None:
            request.start_state.is_diff = True
        else:
            request.start_state = start
        return self.call(self.cartesian, request)

    def move_straight(self, target, what):
        response = self.cartesian_path(target)
        if response.fraction < 0.99:
            raise RuntimeError(f'{what}: only {response.fraction:.0%} of the line is possible')
        goal = ExecuteTrajectory.Goal(trajectory=response.solution)
        self.check(self.run_action(self.execute, goal).error_code, what)

    # ================= grasp geometry =================
    def hand_pose(self, xy, z, yaw, back=0.0):
        """Hand pose that puts the fingertips at (x, y, z).

        In the hand frame the fingers point along -Z. A -90 degree pitch makes them
        point forward (+X of the world). 'yaw' then turns the hand left or right.
        'back' moves the hand backwards, away from the object.
        """
        half = yaw / 2
        c = math.sqrt(0.5)
        # quaternion = (rotation by yaw about Z) * (rotation by -90 degrees about Y)
        q = Quaternion(x=c * math.sin(half), y=-c * math.cos(half),
                       z=c * math.sin(half), w=c * math.cos(half))
        distance = GRASP_DEPTH + back
        return Pose(position=Point(x=xy[0] - distance * math.cos(yaw),
                                   y=xy[1] - distance * math.sin(yaw), z=z),
                    orientation=q)

    def solve_ik(self, pose):
        """Return (joint angles, full robot state), or None if not reachable."""
        request = GetPositionIK.Request()
        ik = request.ik_request
        ik.group_name = ARM
        ik.ik_link_name = HAND
        ik.avoid_collisions = True
        ik.robot_state.is_diff = True
        ik.pose_stamped.header.frame_id = WORLD
        ik.pose_stamped.pose = pose
        ik.timeout = Duration(nanosec=200_000_000)
        response = self.call(self.ik, request)
        if response.error_code.val != MoveItErrorCodes.SUCCESS:
            return None
        state = response.solution.joint_state
        angles = dict(zip(state.name, state.position))
        return [angles[j] for j in ARM_JOINTS], response.solution

    def find_start(self, first_pose, final_pose):
        """Find a hand direction where the start pose AND the straight line both work.

        The object is round, so the hand may come from many directions (yaw).
        """
        for degrees in (0, 15, -15, 30, -30, 45, -45, 60, -60):
            yaw = math.radians(degrees)
            for _ in range(3):                 # the IK solver starts from random guesses
                solution = self.solve_ik(first_pose(yaw))
                if solution is None:
                    continue
                angles, state = solution
                if self.cartesian_path(final_pose(yaw), state).fraction > 0.99:
                    self.get_logger().info(f'   hand direction: {degrees} degrees')
                    return angles, yaw
        raise RuntimeError('Not reachable. Try a closer position or another table height.')

    # ================= the task =================
    def run(self):
        log = self.get_logger().info
        self.wait_for_servers()
        z = self.object_z()

        log('0. Add table and object')
        self.add_scene()

        log('1. Open gripper')
        self.move_gripper(GRIPPER_OPEN)

        log('2. Move in front of the object (pre-grasp)')
        angles, yaw = self.find_start(
            lambda a: self.hand_pose(self.pick_xy, z, a, self.approach),
            lambda a: self.hand_pose(self.pick_xy, z, a))
        self.move_joints(angles, 'Pre-grasp')

        log('3. Approach in a straight line')
        self.move_straight(self.hand_pose(self.pick_xy, z, yaw), 'Approach')

        log('4. Close gripper and attach the object')
        self.attach()
        self.move_gripper(self.closed)

        log('5. Lift')
        self.move_straight(self.hand_pose(self.pick_xy, z + self.lift, yaw), 'Lift')

        log('6. Move above the target (pre-place)')
        angles, yaw = self.find_start(
            lambda a: self.hand_pose(self.place_xy, z + self.lift, a),
            lambda a: self.hand_pose(self.place_xy, z, a))
        self.move_joints(angles, 'Pre-place')

        log('7. Lower')
        self.move_straight(self.hand_pose(self.place_xy, z, yaw), 'Lower')

        log('8. Open gripper and release the object')
        self.move_gripper(GRIPPER_OPEN)
        self.detach()

        log('9. Move back')
        self.move_straight(self.hand_pose(self.place_xy, z, yaw, self.approach), 'Retreat')

        log('10. Go home')
        self.move_joints([0.0] * 7, 'Home')
        self.move_gripper(0.0)
        log('DONE: pick and place finished')


def main():
    rclpy.init()
    node = PickPlace()
    ok = False
    try:
        node.run()
        ok = True
    except RuntimeError as error:
        node.get_logger().error(str(error))
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
