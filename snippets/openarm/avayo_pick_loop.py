#!/usr/bin/env python3
"""AVAYO pick loop for the simulated OpenArm 2.0 (ROS 2 + MoveIt 2).

Type "pick": the right arm picks the glass from where it is now, places it at
the other spot and goes back to its starting position. The next "pick" brings
the glass back, so it goes A -> B, B -> A, A -> B ...

Start the robot (RViz) in Terminal 1 first. Then in Terminal 2:
    source ~/openarm2_ws/install/setup.bash
    python3 avayo_pick_loop.py

SIMULATION ONLY. RViz has no physics: the glass is attached to the hand by
software. This program has never been tested on real arms.
"""

import math
import random
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.signals import SignalHandlerOptions
from control_msgs.action import FollowJointTrajectory
from geometry_msgs.msg import Pose
from moveit_msgs.action import ExecuteTrajectory, MoveGroup
from moveit_msgs.msg import (
    AttachedCollisionObject, CollisionObject, Constraints, JointConstraint,
    PlanningScene, PlanningSceneComponents, RobotState)
from moveit_msgs.srv import (
    ApplyPlanningScene, GetCartesianPath, GetPlanningScene, GetPositionIK)
from sensor_msgs.msg import JointState
from shape_msgs.msg import SolidPrimitive
from trajectory_msgs.msg import JointTrajectoryPoint

# ---------------- Settings you can change (metres) ----------------
# x = forward from the robot, y = left (+) or right (-), z = up
SPOT_A = (0.36, -0.10)        # starting place of the glass
SPOT_B = (0.36, -0.30)        # second place
TABLE_TOP = 0.38              # height of the table surface
TABLE_SIZE = (0.40, 0.80, 0.03)
TABLE_CENTRE = (0.44, -0.15)
GLASS_RADIUS = 0.025
GLASS_HEIGHT = 0.12
SPEED = 0.10                  # 0.05 = slow, 0.10 = normal, 0.30 = fast
# ------------------------------------------------------------------

GRIPPER_OPEN = -0.7854        # radians, right hand; 0 is fully closed
GRIPPER_HOLD = -0.15          # fingers just touch a glass of radius 0.025
FINGER_LENGTH = 0.138         # hand frame to the point between the fingertips
GAP = 0.08                    # stop this far in front of the glass
LIFT = 0.10                   # lift this much before carrying
AIR = 0.003                   # tiny gap so the glass does not "hit" the table

ARM = "right_arm"
HAND = "openarm_right_ee_base_link"
FINGERS = [HAND, "openarm_right_ee_link1", "openarm_right_ee_link2"]
JOINTS = [f"openarm_right_joint{i}" for i in range(1, 8)]
FINGER_JOINT = "openarm_right_finger_joint1"
HOME = [0.0] * 7
TABLE, GLASS = "avayo_table", "avayo_glass"
GLASS_Z = TABLE_TOP + AIR + GLASS_HEIGHT / 2
SUCCESS = 1


class Failed(Exception):
    """A step could not be done. The message is shown to the user."""


def hand_pose(x, y, z, angle):
    """Hand pose that puts the fingertips at (x, y, z), pointing forward.

    hand position = target - finger length x pointing direction
    """
    pose = Pose()
    pose.position.x = x - FINGER_LENGTH * math.cos(angle)
    pose.position.y = y - FINGER_LENGTH * math.sin(angle)
    pose.position.z = z
    # Turn the hand from pointing down to pointing forward, then by "angle".
    s = math.sqrt(0.5)
    pose.orientation.x = s * math.sin(angle / 2)
    pose.orientation.y = -s * math.cos(angle / 2)
    pose.orientation.z = s * math.sin(angle / 2)
    pose.orientation.w = s * math.cos(angle / 2)
    return pose


def shifted(pose, dx=0.0, dy=0.0, dz=0.0):
    new = Pose()
    new.position.x = pose.position.x + dx
    new.position.y = pose.position.y + dy
    new.position.z = pose.position.z + dz
    new.orientation = pose.orientation
    return new


class PickLoop:
    def __init__(self):
        self.node = rclpy.create_node("avayo_pick_loop")
        self.joints = {}
        self.goal = None          # the motion running now, so Ctrl+C can stop it
        self.angle = 0.0          # direction of the hand while it holds the glass
        self.target = None        # where the glass in the hand should go
        n = self.node
        n.create_subscription(JointState, "/joint_states", self.on_joints, 10)
        self.ik = n.create_client(GetPositionIK, "/compute_ik")
        self.line = n.create_client(GetCartesianPath, "/compute_cartesian_path")
        self.set_scene = n.create_client(ApplyPlanningScene, "/apply_planning_scene")
        self.get_scene = n.create_client(GetPlanningScene, "/get_planning_scene")
        self.move = ActionClient(n, MoveGroup, "/move_action")
        self.follow = ActionClient(n, ExecuteTrajectory, "/execute_trajectory")
        self.gripper_action = ActionClient(
            n, FollowJointTrajectory,
            "/right_gripper_controller/follow_joint_trajectory")

    # ---------- talking to ROS 2 ----------
    def on_joints(self, msg):
        self.joints.update(zip(msg.name, msg.position))

    def connect(self):
        print("Connecting to the robot ...")
        parts = [(c, c.wait_for_service) for c in
                 (self.ik, self.line, self.set_scene, self.get_scene)]
        parts += [(a, a.wait_for_server) for a in
                  (self.move, self.follow, self.gripper_action)]
        for _, wait in parts:
            if not wait(timeout_sec=20.0):
                raise Failed("The robot is not running. Start RViz in Terminal 1, "
                             "wait until the robot appears, then try again.")
        for _ in range(100):
            if all(j in self.joints for j in JOINTS):
                return
            rclpy.spin_once(self.node, timeout_sec=0.1)
        raise Failed("No joint positions from the robot. Restart Terminal 1.")

    def wait(self, future, seconds):
        rclpy.spin_until_future_complete(self.node, future, timeout_sec=seconds)
        if not future.done():
            raise Failed("MoveIt did not answer in time. Restart Terminal 1.")
        return future.result()

    def call(self, client, request):
        return self.wait(client.call_async(request), 30.0)

    def run(self, client, goal):
        handle = self.wait(client.send_goal_async(goal), 30.0)
        if not handle.accepted:
            raise Failed("The robot refused the motion.")
        self.goal = handle
        result = self.wait(handle.get_result_async(), 90.0).result
        self.goal = None
        return result

    def stop(self):
        if self.goal is not None:
            self.wait(self.goal.cancel_goal_async(), 5.0)
            self.goal = None

    def positions(self):
        for _ in range(5):        # read the newest values
            rclpy.spin_once(self.node, timeout_sec=0.05)
        return [self.joints[j] for j in JOINTS]

    # ---------- table and glass ----------
    def apply(self, scene):
        scene.is_diff = True
        scene.robot_state.is_diff = True
        request = ApplyPlanningScene.Request(scene=scene)
        if not self.call(self.set_scene, request).success:
            raise Failed("MoveIt did not accept the table and glass.")

    def read_scene(self):
        request = GetPlanningScene.Request()
        request.components.components = (
            PlanningSceneComponents.WORLD_OBJECT_GEOMETRY
            | PlanningSceneComponents.ROBOT_STATE_ATTACHED_OBJECTS)
        scene = self.call(self.get_scene, request).scene
        world = {o.id: o for o in scene.world.collision_objects}
        held = {a.object.id: a
                for a in scene.robot_state.attached_collision_objects}
        return world, held

    def solid(self, name, kind, size, x, y, z):
        obj = CollisionObject(id=name, operation=CollisionObject.ADD)
        obj.header.frame_id = "world"
        obj.pose.position.x, obj.pose.position.y, obj.pose.position.z = x, y, z
        obj.pose.orientation.w = 1.0
        obj.primitives = [SolidPrimitive(type=kind, dimensions=list(size))]
        part = Pose()
        part.orientation.w = 1.0
        obj.primitive_poses = [part]
        return obj

    def prepare(self, reset=False):
        """Add the table and glass. Keep the glass where it is if it exists."""
        world, held = self.read_scene()
        if GLASS in held and not reset:
            return
        scene = PlanningScene()
        for name, item in held.items():
            drop = AttachedCollisionObject(link_name=item.link_name)
            drop.object.id = name
            drop.object.operation = CollisionObject.REMOVE
            scene.robot_state.attached_collision_objects.append(drop)
        if held:
            self.apply(scene)
            world, _ = self.read_scene()
        scene = PlanningScene()
        for name in world:        # clear objects of the older program
            if name != GLASS or reset:
                scene.world.collision_objects.append(
                    CollisionObject(id=name, operation=CollisionObject.REMOVE))
        if scene.world.collision_objects:
            self.apply(scene)
        scene = PlanningScene()
        scene.world.collision_objects.append(self.solid(
            TABLE, SolidPrimitive.BOX, TABLE_SIZE,
            *TABLE_CENTRE, TABLE_TOP - TABLE_SIZE[2] / 2))
        if GLASS not in world or reset:
            scene.world.collision_objects.append(self.solid(
                GLASS, SolidPrimitive.CYLINDER, (GLASS_HEIGHT, GLASS_RADIUS),
                *SPOT_A, GLASS_Z))
        self.apply(scene)

    def glass_place(self):
        """Ask MoveIt where the glass is. This is the robot's memory."""
        world, _ = self.read_scene()
        if GLASS not in world:
            raise Failed("The glass is missing. Type  reset")
        p = world[GLASS].pose.position
        return p.x, p.y, p.z

    def attach(self):
        item = AttachedCollisionObject(link_name=HAND, touch_links=FINGERS)
        item.object.id = GLASS
        item.object.operation = CollisionObject.ADD
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.apply(scene)

    def detach(self):
        item = AttachedCollisionObject(link_name=HAND)
        item.object.id = GLASS
        item.object.operation = CollisionObject.REMOVE
        scene = PlanningScene()
        scene.robot_state.attached_collision_objects = [item]
        self.apply(scene)

    # ---------- motion ----------
    def gripper(self, value):
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [FINGER_JOINT]
        point = JointTrajectoryPoint(positions=[value])
        point.time_from_start.sec = 1
        goal.trajectory.points = [point]
        if self.run(self.gripper_action, goal).error_code != 0:
            raise Failed("The gripper did not move.")

    def state(self, joints):
        state = RobotState(is_diff=True)
        state.joint_state.name = list(JOINTS)
        state.joint_state.position = [float(v) for v in joints]
        return state

    def solve_ik(self, pose, seed):
        """Inverse kinematics: turn a hand pose into 7 joint angles."""
        request = GetPositionIK.Request()
        q = request.ik_request
        q.group_name = ARM
        q.ik_link_name = HAND
        q.avoid_collisions = True
        q.timeout.nanosec = 200_000_000
        q.robot_state = self.state(seed)
        q.pose_stamped.header.frame_id = "world"
        q.pose_stamped.pose = pose
        answer = self.call(self.ik, request)
        if answer.error_code.val != SUCCESS:
            return None
        found = dict(zip(answer.solution.joint_state.name,
                         answer.solution.joint_state.position))
        return [found[j] for j in JOINTS]

    def straight(self, start, poses):
        """Plan a straight-line hand path. Returns None if it is not possible."""
        request = GetCartesianPath.Request()
        request.header.frame_id = "world"
        request.start_state = self.state(start)
        request.group_name = ARM
        request.link_name = HAND
        request.waypoints = poses
        request.max_step = 0.005
        request.avoid_collisions = True
        request.max_velocity_scaling_factor = SPEED
        request.max_acceleration_scaling_factor = SPEED
        answer = self.call(self.line, request)
        if answer.error_code.val != SUCCESS or answer.fraction < 0.999:
            return None
        points = answer.solution.joint_trajectory.points
        for a, b in zip(points, points[1:]):      # no sudden arm flips
            if max(abs(u - v) for u, v in zip(a.positions, b.positions)) > 0.3:
                return None
        return answer.solution

    def end_of(self, path):
        traj = path.joint_trajectory
        last = dict(zip(traj.joint_names, traj.points[-1].positions))
        return [last[j] for j in JOINTS]

    def execute(self, path, name):
        goal = ExecuteTrajectory.Goal(trajectory=path)
        if self.run(self.follow, goal).error_code.val != SUCCESS:
            raise Failed(f"{name}: the motion stopped early.")

    def go_joints(self, joints, name):
        """Let MoveIt find a safe path to these joint angles."""
        goal = MoveGroup.Goal()
        r = goal.request
        r.group_name = ARM
        r.num_planning_attempts = 5
        r.allowed_planning_time = 5.0
        r.max_velocity_scaling_factor = SPEED
        r.max_acceleration_scaling_factor = SPEED
        r.start_state.is_diff = True
        r.goal_constraints = [Constraints(joint_constraints=[
            JointConstraint(joint_name=j, position=float(v), weight=1.0,
                            tolerance_above=0.001, tolerance_below=0.001)
            for j, v in zip(JOINTS, joints)])]
        for _ in range(10):       # the planner is random, so try again
            if self.run(self.move, goal).error_code.val == SUCCESS:
                return
        raise Failed(f"{name}: no safe path found.")

    def find_entry(self, first, second):
        """Find joint angles for pose "first" that allow a straight line to
        "second". Uses the solution that needs the least arm movement."""
        now = self.positions()
        found = []
        for i in range(12):
            seed = now if i == 0 else [
                v + random.uniform(-0.8, 0.8) for v in now]
            answer = self.solve_ik(first, seed)
            if answer:
                found.append(answer)
        found.sort(key=lambda q: sum(abs(a - b) for a, b in zip(q, now)))
        for q in found:
            if self.straight(q, [second]):
                return q
        return None

    # ---------- the task ----------
    def take(self, x, y, z):
        print("  1. Open the gripper")
        self.gripper(GRIPPER_OPEN)
        print("  2. Move in front of the glass")
        for degrees in (0, 15, -15, 30, -30, 45, -45):
            angle = math.radians(degrees)
            grasp = hand_pose(x, y, z, angle)
            front = shifted(grasp, -GAP * math.cos(angle), -GAP * math.sin(angle))
            entry = self.find_entry(front, grasp)
            if entry:
                break
        else:
            raise Failed("The glass is too far away or something is in the way.")
        self.go_joints(entry, "Move in front of the glass")
        print("  3. Go forward in a straight line")
        path = self.straight(self.positions(), [grasp])
        if not path:
            raise Failed("No straight path to the glass.")
        self.execute(path, "Go forward")
        print("  4. Close the gripper and hold the glass")
        self.attach()
        self.angle = angle
        self.gripper(GRIPPER_HOLD)

    def put(self, x, y):
        above = hand_pose(x, y, GLASS_Z + LIFT, self.angle)
        down = hand_pose(x, y, GLASS_Z, self.angle)
        print("  5. Lift the glass")
        path = self.straight(self.positions(), [self.lifted()])
        if path:
            self.execute(path, "Lift")
        print("  6. Carry it to the other place")
        path = self.straight(self.positions(), [above])
        if path and self.straight(self.end_of(path), [down]):
            self.execute(path, "Carry")            # keeps the glass upright
        else:
            entry = self.find_entry(above, down)
            if not entry:
                raise Failed("The new place cannot be reached.")
            self.go_joints(entry, "Carry")
        print("  7. Put it down")
        path = self.straight(self.positions(), [down])
        if not path:
            raise Failed("No straight path down to the table.")
        self.execute(path, "Put down")
        print("  8. Open the gripper and let go")
        self.gripper(GRIPPER_OPEN)
        self.detach()
        print("  9. Move back")
        back = shifted(down, -GAP * math.cos(self.angle),
                       -GAP * math.sin(self.angle))
        path = self.straight(self.positions(), [back])
        if path:
            self.execute(path, "Move back")

    def lifted(self):
        """The hand pose straight above the place where the glass was."""
        x, y = self.source
        return hand_pose(x, y, GLASS_Z + LIFT, self.angle)

    def go_home(self):
        print(" 10. Go back to the starting position")
        self.go_joints(HOME, "Go home")
        self.gripper(0.0)

    def pick(self):
        self.prepare()
        _, held = self.read_scene()
        if GLASS in held:
            if self.target is None:
                raise Failed("The glass is still in the hand from an earlier run. "
                             "Type  reset")
            print("The glass is still in the hand, so I will finish placing it.")
        else:
            x, y, z = self.glass_place()
            to_b = math.dist((x, y), SPOT_A) <= math.dist((x, y), SPOT_B)
            self.source = (x, y)
            self.target = SPOT_B if to_b else SPOT_A
            print("Moving the glass from " + ("A to B" if to_b else "B to A"))
            try:
                self.take(x, y, z)
            except Failed:
                if GLASS not in self.read_scene()[1]:
                    self.go_home()
                raise
        self.put(*self.target)
        self.go_home()
        x, y, _ = self.glass_place()
        name = "B" if self.target == SPOT_B else "A"
        print(f"DONE. The glass is now at {name} (x={x:.2f}, y={y:.2f}). "
              "The arm is at its starting position.\n")

    def reset(self):
        self.prepare(reset=True)
        self.target = None
        self.go_home()
        print("The glass is back at A.\n")


def main():
    # We handle Ctrl+C ourselves, so that the arm can be stopped first.
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    loop = PickLoop()
    try:
        loop.connect()
        loop.prepare()
    except Failed as problem:
        print(f"PROBLEM: {problem}")
        return 1
    except KeyboardInterrupt:
        return 1
    print("\nReady.  pick = move the glass   reset = glass back to A   "
          "exit = close   Ctrl+C = stop the arm\n")
    while True:
        try:
            word = input("command> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        try:
            if word == "pick":
                loop.pick()
            elif word == "reset":
                loop.reset()
            elif word in ("exit", "quit"):
                return 0
            elif word:
                print("Please type  pick,  reset  or  exit")
        except Failed as problem:
            print(f"PROBLEM: {problem}\n")
        except KeyboardInterrupt:
            loop.stop()
            print("\nSTOPPED. Type  pick  to continue or  reset  to start again.\n")


if __name__ == "__main__":
    sys.exit(main())
