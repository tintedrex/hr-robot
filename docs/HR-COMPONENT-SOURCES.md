# HR component sources

| Field | Value |
| --- | --- |
| Document ID | HR-COMPONENT-SOURCES |
| Date | 2026-12-08 |
| Parent | HR-SRS-SYS v0.7, HR-BOM v0.6 |
| Purpose | Official docs, GitHub repos, CAD, and URDF for the parts the project has selected |

This file is a map to vendor material. It does not replace the requirements. Phase 1 is the head, two RobStride 01 neck motors, and two OpenArm 2.0 arms with their hands, all on a Jetson Orin Nano Super. Phase 2 adds the lower body and the torso, and a Jetson AGX Thor replaces the Nano for everything. Damiao motors appear only inside the OpenArm arms. They are not the neck.

Clone ROS packages into the `src` folder of a ROS 2 Jazzy workspace, then `colcon build`. Some upstream READMEs still show a Humble command. The package may still build on Jazzy. Read that repo’s README before assuming the distro.

---

## 1. OpenArm 2.0 arms and hands

Selected quantity: two arms and two hands. The published OpenArm 2.0 hand is the compact pinch gripper. OpenArm does not publish a separate multi-finger dexterous hand. Each arm is 7 DOF. Payload, including the hand, is 4.1 kg nominal (held 1 minute in the worst posture) and 6.0 kg peak (3 s move into that posture and 1 s hold). The arm is sized for a person about 160–165 cm. The arm has no onboard computer. The host for the arms is the Jetson Orin Nano Super in Phase 1 and the Jetson AGX Thor in Phase 2, Linux, SocketCAN, CAN-FD.

The money in this section is Japanese yen (¥) from the published bimanual bill of materials. Each yen amount is followed by a US dollar figure written `(USD …)`. The dollar column uses **150 yen = 1 USD**, rounded to the nearest dollar. A different bank rate changes only the dollar column. The live order file is `OpenArm 2.0 BOM.xlsx` on the Drive linked from the general page. The yen sums below are the public table, not a shop checkout.

![One OpenArm 2.0 arm, eight motors](images/openarm-joints.png)

![Parts cost against a bought pair](images/openarm-cost.png)

### 1.1 Docs and site

| Item | Link |
| --- | --- |
| Project home | https://openarm.dev/ |
| Documentation home | https://docs.openarm.dev/ |
| What changed in 2.0 | https://docs.openarm.dev/overview/whats-new-in-2.0/ |
| Dimensions and payload definition | https://docs.openarm.dev/hardware/openarm-2.0/general/ |
| Motor table | https://docs.openarm.dev/hardware/openarm-2.0/motor/ |
| Hand / gripper | https://docs.openarm.dev/hardware/openarm-2.0/gripper/ |
| URDF package docs | https://docs.openarm.dev/api-reference/description/ |
| Upgrade path from 1.0 hardware | https://docs.openarm.dev/hardware/openarm-2.0/upgrade-from-1.0/ |

### 1.2 GitHub

The index repository lists the others: https://github.com/enactic/openarm

| Repository | What it holds | Link |
| --- | --- | --- |
| `openarm_description` | URDF/xacro, joint limits, meshes. Covers 1.0, 2.0, and the Cell. Apache-2.0 | https://github.com/enactic/openarm_description |
| `openarm_hardware` | CAD, STL, BOM, assembly notes. CERN-OHL-S-2.0. Google Drive is the source of truth. GitHub releases are a `.tar.gz` mirror | https://github.com/enactic/openarm_hardware |
| `openarm_can` | C++ CAN library and `openarm-can-cli`. Damiao motors over CAN and CAN-FD. Apache-2.0 | https://github.com/enactic/openarm_can |
| `openarm_ros2` | ROS 2 Control and MoveIt packages. Apache-2.0 | https://github.com/enactic/openarm_ros2 |

`openarm_ros2` pulls `openarm_can` through `openarm.repos`: https://github.com/enactic/openarm_ros2/blob/main/openarm.repos

### 1.3 URDF

Install and preview, from the description README:

```bash
cd ~/ros2_ws/src
git clone https://github.com/enactic/openarm_description.git
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y
colcon build --packages-select openarm_description
source install/setup.bash
ros2 launch openarm_description display_openarm.launch.py robot_preset:=v2/default_bimanual
```

Write a URDF file:

```bash
xacro $(ros2 pkg prefix openarm_description)/share/openarm_description/urdf/openarm.urdf.xacro \
  robot_preset:=v2/default_bimanual > openarm.urdf
```

Presets that match this project:

| Preset | Use |
| --- | --- |
| `v2/default_bimanual` | Both 2.0 arms, a pinch gripper on each, and the body camera |
| `v2/left_arm_with_pinch_gripper` | Left arm and its hand |
| `v2/right_arm_with_pinch_gripper` | Right arm and its hand |
| `v2/left_arm`, `v2/right_arm` | Arm only, no hand |

The docs page also lists the short names `default_bimanual` and `left_arm_with_pinch_gripper`. If one form fails, try the other. The v2 assets live under `assets/robot/openarm_v2.0/` and the gripper mesh under `assets/end_effector/pinch_gripper/`.

Joint names in the bimanual URDF use the prefix `openarm_left_` or `openarm_right_`. Arm joints are `joint1` through `joint7`. The gripper is `finger_joint1`, and `finger_joint2` mimics it. `emit_grasp_frame:=true` adds a grasp frame. Real hardware uses `use_fake_hardware:=false`. Default CAN in the xacro is FD on, left arm `can1`, right arm `can0`.

### 1.4 CAD

https://github.com/enactic/openarm_hardware

The v2 Drive folder contains the full 2.0 assembly STEP, the BOM, and options such as the head camera. Also in that Drive: OpenArm Cell and OpenArm KER. KER is a motorless leader arm and is not released. Do not order KER as part of this robot.

### 1.5 Motors, both arms

Specs are from the motor page, updated 8 Dec 2026. Every motor has dual 14-bit single-turn magnetic encoders and a CAN port. Prices are the published line for the quantity shown, for both arms together.

| Joints | Motor | Qty | Rated / peak | Supply | Size | Price |
| --- | --- | --- | --- | --- | --- | --- |
| J1, J2 | DM-J8009P-2EC | 4 | 20 / 40 N·m, 9:1 | 24 V, also 24–48 V. 20 A rated, 50 A peak | 98 × 61.7 mm, 896 g | ¥205,790 (USD 1,372) |
| J3 | DM-J4340P-2EC | 2 | 9 / 27 N·m, 40:1 | 24 V, 2.5 A rated, 8 A peak | 57 × 53.3 mm, 362 g | ¥42,066 (USD 280) |
| J4 | DM-J4340-2EC | 2 | 9 / 27 N·m, 40:1 | 24 V, 2.5 A rated, 8 A peak | 57 × 53.3 mm, 362 g | ¥37,387 (USD 249) |
| J5, J6, J7, gripper | DM-J4310-2EC V1.1 | 8 | 3 / 7 N·m, 10:1 | 24 V, 2.5 A rated, 7.5 A peak | 56 × 46 mm, 300 g | ¥112,113 (USD 747) |
| **Both arms** | | **16** | | | | **¥397,356 (USD 2,649)** |

J3 is the cross-roller 4340P. J4 is the plain 4340. OpenArm says the 4340 joint is not quasi-direct-drive. The linked 8009 datasheet is the reference they give for the 8009P actually fitted on J1 and J2. One arm is half of the quantity column: 2 × 8009P, 1 × 4340P, 1 × 4340, 4 × 4310.

### 1.5.1 Rest of the published parts list

| Group | What it covers | Price |
| --- | --- | --- |
| Machined arm parts | Ordered from MISUMI meviy by the model number in the spreadsheet | ¥316,018 (USD 2,107) |
| Off-the-shelf arm hardware | Bearings, screws, and catalogue parts on the arm | ¥34,336 (USD 229) |
| Pedestal | Base the two arms bolt to | ¥20,222 (USD 135) |
| Gripper parts | Both hands, including the finger hardware | ¥107,942 (USD 720) |
| Electrical | 24 V supply, USB-CAN-FD adapter, e-stop, plus PCB and harness fabrication files | ¥84,564 (USD 564) |
| **Parts total** | Both arms, both hands, pedestal, and the electrical kit in that table | **¥960,438 (USD 6,403)** |

Cables called out for the pair: 4 of the J1–J2 cables, 2 of J3–J4, 2 of J4–J7, 2 of J7–J8, 2 communication cables, and 2 power extensions. The shells use 30 `CSPPNSB-STU-TP3-8` screws.

US shops have listed a DM-J4310 from about $235 and a DM-J8009 from about $780. At those shelf prices the motors alone can pass the whole ¥397,356 (USD 2,649) actuator line. A buy in Pakistan will not match the Japan sheet until the quotes come back.

### 1.5.2 Bought pair, and what self-build saves

| Seller on the OpenArm purchase page | Listed price | Lead time | Note |
| --- | --- | --- | --- |
| WowRobo, certified | $6,500 | 20–40 days | Project’s own “about $6,500” bimanual figure matches this |
| Anvil Robotics | $5,600 | Ships within 48 hours | Full 2.0 devkit, listed in stock on that page |
| Cereboto | $6,280 / $7,080 | 14–30 days | Second figure includes the in-hand camera |
| PowerZ | $4,999 | 7–28 days | Not marked certified |
| SVT Robotics | $5,800 | 5–10 business days | Not marked certified |
| MJTWO | $4,999–$5,399 | Not stated | Not marked certified |

The Japan parts total is ¥960,438 (USD 6,403). Against a $6,500 certified pair that is about $100 before tools, freight, duty, and a spare motor. Against a $4,999 listing, the finished arm costs less than the published parts sheet. Self-build does not create a large cash saving. It buys the CAD, the right to machine a replacement bracket, and a joint you can swap without shipping the arm back.

### 1.5.3 Time if the pair is built here

| Work | Time |
| --- | --- |
| meviy parts, motors, and MISUMI hardware shipped to Pakistan | Often 3–8 weeks of waiting |
| Assemble one arm from a kit that is already on the bench, including wiring and first power-on | About 1.5 hours, from a builder note on the project guides. Two arms are about 3 hours when no part is missing |
| CAN ids, mechanical zeros, CAN-FD, and a first ROS 2 motion | About 1–2 days when Ubuntu and SocketCAN are already familiar |
| Sourcing from many vendors, reprints, and missing screws | A seller’s claim for the older 1.1 kit is at least 180 hours and 2–3 months. That claim is a sales comparison, not an Enactic measurement of 2.0 |

### 1.5.4 Build order

1. Open the [general page](https://docs.openarm.dev/hardware/openarm-2.0/general/) and download `OpenArm_2.0.STEP` and `OpenArm 2.0 BOM.xlsx` from the v2 Drive. The same pointer is on [openarm_hardware](https://github.com/enactic/openarm_hardware).
2. Order every machined part from MISUMI meviy by the model number in that spreadsheet. Print the covers from the CAD. Buy the 16 Damiao motors.
3. Set each motor CAN id with the Damiao debug tool before the motor goes into a joint. One motor at a time.
4. Assemble J1–J2, then J2–J3, J3–J4, J4–J5, J5–J6–J7, then the 2.0 gripper, then bolt the arm to the pedestal. The 1.0 picture guide is the [final assembly](https://docs.openarm.dev/1.0/hardware/assembly-guide/final-assembly/) page. The 2.0 gripper and the J5 bracket are the parts that differ. The change list is [Upgrade from 1.0](https://docs.openarm.dev/hardware/openarm-2.0/upgrade-from-1.0/).
5. Fit the J1–J2, J3–J4, J4–J7, and J7–J8 looms, close the shells, fit the hub board, and feed power through the e-stop and the CAN-FD adapter.
6. Install [openarm_can](https://github.com/enactic/openarm_can), run `openarm-can-configure-socketcan can0 -fd`, discover the motors, set the zeros, then bring up [openarm_ros2](https://github.com/enactic/openarm_ros2). The description package defaults the left arm to `can1` and the right arm to `can0`.

OpenArm’s own CAN library enables FD by default at 1 Mbps nominal and 5 Mbps data:

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:openarm/main
sudo apt update
sudo apt install -y libopenarm-can-dev openarm-can-utils
openarm-can-configure-socketcan can0 -fd
openarm-can-cli -i can0 discover
```

Classic CAN, if FD is not available on that socket:

```bash
openarm-can-configure-socketcan can0
openarm-can-cli -i can0 can_configure -d 1000000 --no-fd
```

Damiao manuals and the debug tool are in section 4. Those motors are the joints inside OpenArm. The neck does not use them.

### 1.6 Hand

Docs: https://docs.openarm.dev/hardware/openarm-2.0/gripper/

| Item | Value |
| --- | --- |
| Mechanism | Compact parallel pinch gripper, one actuator |
| Jaw opening | 88 mm. Fully closed means the jaws touch |
| Rotor travel | 60° from closed to open. Motor zero is fully closed |
| Fingers | Replaceable. A different tool replaces interface part `J8_B` |
| Camera | Arducam B0495, one per arm, USB UVC, no extra driver |
| Sensor | AR0234 color global shutter, 1920×1200 |
| Rate | 1920×1200 at 50 fps on USB 3. On USB 2 the module drops to 960×600 at about 10 fps |
| Field | 95° diagonal, 82° horizontal, 66° vertical, before the fingers occlude it |
| Power | 5 V, 1.45 W max |
| Default focus | 2 m to infinity, manual |

The in-gripper field of view, after the fingers, is not published. Treat the datasheet field as the module, not as the view through the jaws.

---

## 2. Orbbec Gemini 336

This is the depth camera on the head plate. It is not the Gemini 336L and not the Astra 2 STEP file used as a layout stand-in.

| Item | Link |
| --- | --- |
| Product page | https://www.orbbec.com/products/stereo-vision-camera/gemini-336/ |
| Gemini 330 series datasheet V1.6 | https://www.orbbec.com/wp-content/uploads/2025/06/Gemini-330-series-Datasheet-V1.6.pdf |
| ROS 2 wrapper | https://github.com/orbbec/OrbbecSDK_ROS2 |
| Branch to use | `v2-main` |
| Wrapper docs | https://orbbec.github.io/OrbbecSDK_ROS2/en/source/camera_devices/1_overview/introduction.html |
| Frames and TF | https://orbbec.github.io/OrbbecSDK_ROS2/en/source/camera_devices/4_application_guide/coordinate_and_tf.html |

Gemini 336 is in the Gemini 330 series. Recommended firmware on that docs page is 1.8.10. Launch file is `gemini_330_series.launch.py`.

URDF file, shared by the 335 and the 336:

https://github.com/orbbec/OrbbecSDK_ROS2/blob/v2-main/orbbec_description/urdf/gemini_335_336.urdf.xacro

Do not use `gemini_335_L_336_L.urdf.xacro`. That is the long-body L models.

```bash
git clone -b v2-main https://github.com/orbbec/OrbbecSDK_ROS2.git
ros2 launch orbbec_description view_model.launch.py model:=gemini_335_336.urdf.xacro
ros2 launch orbbec_camera gemini_330_series.launch.py
```

Published images are in the camera optical frame (X right, Y down, Z forward). The wrapper also publishes the ROS frame (X forward, Y left, Z up). The URDF origin is `camera_link`.

China mirror, from Orbbec’s own docs: the Gitee copy of the same wrapper.

---

## 3. Livox Mid-360

The lidar is on the same 15° nose-down plate as the Gemini 336. Power is 9–27 V, not the motor bus. Average draw is 6.5 W. Self-heating can reach 14 W below 0 °C. Wavelength 905 nm, Class 1. Field is 360° horizontal and −7° to +52° vertical relative to the sensor. Body 65 × 65 × 60 mm, 265 g. Data port is 100BASE-TX Ethernet. Time sync is IEEE 1588 PTPv2. Built-in IMU is an ICM-40609.

| Item | Link |
| --- | --- |
| Specifications | https://www.livoxtech.com/mid-360/specs |
| Manual, quick start, STEP, FOV model, sample clouds, Viewer 2, firmware | https://www.livoxtech.com/mid-360/downloads |
| All Livox downloads | https://www.livoxtech.com/downloads |
| SDK 2 (C/C++, Mid-360 and HAP) | https://github.com/Livox-SDK/Livox-SDK2 |
| SDK 2 protocol documents | https://www.livoxtech.com/sdk/downloads |
| ROS 2 driver | https://github.com/Livox-SDK/livox_ros_driver2 |

The driver README says it is a test tool and should be adapted before production use. Jazzy build:

```bash
git clone https://github.com/Livox-SDK/Livox-SDK2.git
cd Livox-SDK2 && mkdir build && cd build && cmake .. && make -j && sudo make install

git clone https://github.com/Livox-SDK/livox_ros_driver2.git ws_livox/src/livox_ros_driver2
cd ws_livox/src/livox_ros_driver2
source /opt/ros/jazzy/setup.bash
./build.sh jazzy
```

Mid-360 ROS 2 launch files:

| Launch | Role |
| --- | --- |
| `launch_ROS2/msg_MID360_launch.py` | Livox custom cloud. Default `frame_id` is `livox_frame` |
| `launch_ROS2/rviz_MID360_launch.py` | PointCloud2 plus RViz |

Direct file: https://github.com/Livox-SDK/livox_ros_driver2/blob/master/launch_ROS2/msg_MID360_launch.py

Network settings are in `config/MID360_config.json`. The host IP and the lidar IP in that file have to match the cable. The driver does not include a robot URDF. Use the STEP and FOV model from the Livox downloads page, then put `livox_frame` on the head plate in the project URDF. The plate is fixed 15° nose-down, so that fixed joint is not zero.

Firmware listed on the downloads page at the time of writing: `LIVOX_MID360_FW_v13.18.0244`.

---

## 4. Actuators

The neck is two RobStride 01 motors. Damiao motors are only the ones OpenArm builds into the arm and the gripper.

### 4.1 Damiao motors inside OpenArm

OpenArm’s wrist and gripper use the DM-J4310-2EC V1.1 at 3 N·m rated and 7 N·m peak. The shoulder and elbow use the 8009P and 4340 parts in section 1.5. Damiao control is classic CAN, and OpenArm runs it as CAN-FD. Setup UART is 921600 bit/s. Do not fit a Damiao motor on the neck.

| Item | Link |
| --- | --- |
| Public index: manuals, SDK, USB-CAN, debug tool | https://github.com/dmBots/dmBot |
| J4310 repository and user manual | https://github.com/dmBots/DM-J4310-2EC |
| V1.1 manual PDF in that repo | https://github.com/dmBots/DM-J4310-2EC/blob/master/manual/DM-J4310-2EC%20V1.1%20Geared%20Motor%20User%20Manual%20V1.3%202026-09-14.pdf |
| Platform examples, including an Orin carrier CAN example | https://github.com/dmBots/motor-control-routine |
| OpenArm motor page, which uses this part on J5–J7 and the gripper | https://docs.openarm.dev/hardware/openarm-2.0/motor/ |

OpenArm does not publish a separate Damiao-only URDF. The arm URDF in section 1 already includes those motors. A third-party ROS 2 Control example exists at https://github.com/Yerik15/damiao_ros2. It speaks to Damiao’s own USB-CAN serial adapter, not to a CANable. Treat it as an example. The OpenArm CAN library in section 1 is the stack this project uses for the arms.

### 4.2 RobStride 01, both neck axes

Selected. Two motors: yaw and pitch. Rated 6 N·m on the specified heat sink, peak 17 N·m, about 380 g, one 14-bit encoder, 24–50 V. CAN is the vendor private protocol on 29-bit extended frames. Host id in that protocol is `0xFD`. RobStride’s ROS sample is for an RS02, not an RS01 URDF.

| Item | Link |
| --- | --- |
| Product information index | https://github.com/RobStride/Product_Information |
| Company site | https://www.robstride.com/ |
| RS01 folder: manual and STEP | https://github.com/RobStride/Product_Information/tree/main/Product%20Literature/RS01 |
| RS01 STEP | https://github.com/RobStride/Product_Information/blob/main/Product%20Literature/RS01/RS01.stp |
| RS01 user manual | https://github.com/RobStride/Product_Information/blob/main/Product%20Literature/RS01/RS01User%20Manual260713.pdf |
| RS01 CAN 2.0 manual | https://github.com/RobStride/Product_Information/blob/main/Product%20Literature/CAN2.0/RS01/RS01User%20Manual260713.pdf |
| Motor Studio (CH340 USB-CAN debugger) | https://github.com/RobStride/MotorStudio |
| ROS 2 sample (RS02, CANable, 1 Mbps) | https://github.com/RobStride/robstride_ros_sample |
| All public RobStride repos | https://github.com/RobStride |

Motor Studio is how ids and the mechanical zero are set, one motor at a time, before the runtime node starts. The runtime bus on the head test stand is still the CANable. RobStride’s own USB-CAN dongle is the setup tool.

---

## 5. Computers

No URDF. These are the hosts.

| Computer | Role | Link |
| --- | --- | --- |
| Jetson Orin Nano Super Developer Kit, 945-13766-0000-000 | Phase 1: head, neck, arms and hands | https://developer.nvidia.com/embedded/learn/get-started-jetson-orin-nano-devkit |
| Jetson AGX Thor, T5000 module | Phase 2: replaces the Nano for the whole robot | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/ |
| Thor developer kit listing | Purchase reference, 5,499 USD list | https://marketplace.nvidia.com/en-us/enterprise/robotics-edge/jetson-thor-developer-kit/ |

The head graph and the OpenArm CAN-FD arms start on the Nano in Phase 1. In Phase 2 the Thor replaces the Nano, all topics move onto it with the same names, and the legs are added.

---

## 6. What is deliberately not linked

| Item | Why |
| --- | --- |
| Gemini 336L URDF `gemini_335_L_336_L.urdf.xacro` | Different camera from the one on the head plate |
| Astra 2 URDF and the Astra 2 STEP | Layout stand-in only |
| OpenArm 1.0 presets `v1/...` | Previous arm. This project uses 2.0 |
| OpenArm KER | Not released |
| A multi-finger OpenArm hand | Not on the 2.0 page |
| A Livox robot URDF | They publish a sensor model and a driver, not a head |
| A RobStride neck URDF | They publish a STEP and a manual, not a neck description |
| Ear microphones | No product is selected. Two capsules at the ears, two empty pads |

---

## 7. Other humanoids

Selected parts stay in the sections above. A separate reference lists humanoids that publish SolidWorks, STEP, STL, URDF, or MuJoCo files, including Pioneer’s leg torques and the fact that Pioneer does not publish a leg payload:

[`HR-OPEN-HUMANOID-CAD-v0.2.md`](HR-OPEN-HUMANOID-CAD-v0.2.md)

That file is not a lower-body selection.
