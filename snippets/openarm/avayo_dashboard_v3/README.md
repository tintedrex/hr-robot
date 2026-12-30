# AVAYO dashboard: 7-joint camera mimic for OpenArm 2.0

Your camera watches your arms and hands, and all 7 joints and the gripper of each robot arm follow.

## 1. Try it without the robot

```bash
cd avayo_dashboard
bash run.sh --sim
```

The first start installs MediaPipe and downloads the tracking model (about 14 MB). Press
**Demo J1–J7** to see each joint move in turn, then **Mimic me (camera)**.

## 2. Run it with RViz (still no real robot)

Terminal 1:

```bash
source ~/openarm2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

Terminal 2:

```bash
cd avayo_dashboard
bash run.sh
```

STATUS should say `ROS: joints OK | controllers OK`. If it is red:

- `no joint_states`: the launch in terminal 1 is not running yet.
- `no controller`: run `ros2 control list_controllers` in a terminal where the workspace is sourced.
  `left_joint_trajectory_controller` and `right_joint_trajectory_controller` should be `active`.

## 3. Real arms

Do step 2 first. Then launch the arms with `use_fake_hardware:=false` and, the first time:

- Keep one hand on the power switch or emergency stop, and keep people and objects out of reach.
- Choose one arm, set Speed to 10 %, and run **Demo J1–J7** before **Mimic me**.
- Do not run MoveIt motions at the same time. Both would command the same joints.

**STOP**, **Esc** or **Space** stops new commands and the arms hold their position. This is a
software stop. It does not cut the power.

## How your arm maps to the joints

| Joint | Robot | What you do |
|---|---|---|
| J1 | shoulder pitch | raise your arm forward or back |
| J2 | shoulder roll | raise your arm to the side |
| J3 | upper arm yaw | swing your forearm in or out with the elbow bent |
| J4 | elbow | bend your elbow |
| J5 | forearm roll | turn your palm up or down |
| J6 | wrist side bend | tilt your hand towards the thumb or little finger (robot limit ±45°) |
| J7 | wrist flex | bend your hand towards the palm or the back |
| Gripper | open / close | open your hand to open it; make a fist or pinch thumb and index to close it |

Each part is followed on its own. J1 and J2 need your elbow in the picture, J3 and J4 also need
your wrist, and J5 to J7 and the gripper also need your hand. In the table beside the camera, green
means it is following you and grey means it is holding because the camera cannot see that part.
The orange line under the picture says what is missing.

If a fist does not reach 0 %, raise `FIST_CLOSED` in `openarm_kinematics.py` a little.

Stand facing the camera, about 1.5 to 2 m away, with both shoulders, elbows and hands in the picture
and good light. **Mirror image** makes the robot move like your reflection.

## Built-in protection

- Joint limits are the official OpenArm 2.0 limits, and speed and acceleration are capped.
- If the camera loses an arm for 0.4 s, that robot arm holds still. If it loses only your hand, only
  the wrist joints and the gripper hold.
- If joint feedback stops for 0.5 s, all motion stops.
- A rough check keeps the arms away from each other and from the column. It does not know about
  tables, tools, grippers holding objects, or people.

## Options

| Option | Use |
|---|---|
| `--camera 2` | another camera number |
| `--namespace leader` | if you launch with `arm_prefix:=leader` |
| `--mic-spacing 0.065` | metres between your two microphones, needed for a correct voice angle |

## Files

- `openarm_kinematics.py`: the 7-joint maths, limits, ready poses, collision check
- `arm_tracker.py`: camera and MediaPipe tracking
- `arm_control.py`: smooth motion, safety stops, ROS 2 topics
- `voice.py`: loudness and voice direction
- `dashboard.py`: the window
