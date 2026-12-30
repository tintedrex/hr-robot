# avayo_pick_place

Pick-and-place in simulation for the AVAYO robot (OpenArm 2.0, right arm).
ROS 2 Jazzy + MoveIt 2. No hardware needed.

## Requirements

`openarm_description` and `openarm_ros2` must already be built in the workspace.

    sudo apt install ros-jazzy-moveit ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-zed-description

## Build

Copy this folder into `~/avayo_ws/src`, then:

    cd ~/avayo_ws
    colcon build --packages-select avayo_pick_place
    source install/setup.bash

## Run

Terminal 1 (robot, MoveIt, RViz):

    ros2 launch openarm_bimanual_moveit_config demo.launch.py arm_type:=v2.0 use_fake_hardware:=true

Terminal 2 (the task):

    ros2 run avayo_pick_place pick_place

Other positions (metres, world frame; right side of the robot is negative y):

    ros2 run avayo_pick_place pick_place --ros-args -p pick:=[0.42,-0.10] -p place:=[0.36,-0.35]

## Parameters

| Name | Default | Meaning |
| --- | --- | --- |
| pick, place | [0.38, -0.15], [0.38, -0.32] | object position and target (x, y) |
| table_height | 0.42 | height of table top (m) |
| object_radius, object_height | 0.02, 0.12 | cylinder size (m) |
| gripper_closed | -0.08 | finger angle on the object (rad); more negative for a wider object |
| approach, lift | 0.08, 0.08 | straight-line distances (m) |
| speed | 0.3 | 0 to 1 |

## Limits

- RViz has no physics. The object is "attached" to the hand in software; grip force and slipping are not simulated.
- The object position is given by you. There is no camera detection yet.
- Do not run this on the real arm without a separate safety check.
