# HR-SAD — Software Architecture Document

| Field | Value |
| --- | --- |
| Document ID | HR-SAD |
| Version | 0.10 |
| Status | Final |
| Date | 2026-12-30 |
| Standard | ISO/IEC/IEEE 42010 |
| Parent | HR-SRS-SYS v0.7, HR-SRS-SW v0.10 |
| Related | HR-SDD v0.6, HR-ICD v0.8 |
| Google Doc | https://docs.google.com/document/d/1O3-OsfF2u27Pp6FItUq6Orj_Puhw_cUdam5QgSzka_g/edit |
| Classification | Internal engineering baseline |

Version 0.3 placed a Teensy 4.x on USB under a full-body balance stack, with MoveIt 2 and Nav2 drawn in. Build Plan v5 and the wiring diagram do not contain that computer or those stacks in Phase 1. This architecture supersedes v0.3.

---

## 1. Purpose

Show the Phase 1 software on the approved hardware, the decisions that follow from that hardware, and the place later phases attach without rewriting the head.

![Phase 1 architecture](images/phase1-architecture.png)

---

## 2. Stakeholders and concerns

| Stakeholder | Concern this architecture answers |
| --- | --- |
| Head and neck lead | Which motor, camera, and mic the software owns |
| Software | Node boundaries and the one CAN owner |
| Bench electrical | What stays alive when the e-stop opens, and where ground is tied |
| Phase 1 arms | OpenArm 2.0 and the pinch grippers run on the same Orin Nano Super as the head, on their own CAN-FD sockets |
| Phase 2 | Lower body and torso. The Thor replaces the Nano, and the whole Phase 1 graph moves there with the same topic names |
| V&V | Which nodes prove SYS-HD-006 |

---

## 3. Decisions

| ID | Decision | Why it is fixed |
| --- | --- | --- |
| AD-201 | The Orin Nano Super runs all of Phase 1: the head, the RobStride neck, and the OpenArm arms and hands. The AGX Thor replaces it in Phase 2 | SYS-CMP-001, SYS-P2-003 |
| AD-202 | The CANable is the runtime CAN port. SocketCAN `can0` at 1 Mbps, CAN FD off | SYS-CAN-001. The 40-pin CAN pins have no transceiver |
| AD-203 | `neck_controller` is the only transmitter on `can0` | One owner of enable, stop, and torque |
| AD-204 | The neck codec is the RobStride 01 manual. Yaw id 1, pitch id 2. Damiao frames are for the OpenArm buses only | SYS-CAN-002, SYS-HD-001 |
| AD-205 | Gemini 336 is on a root USB 3 port. Mid-360 is on Ethernet. Ear mics are analog leads to the torso | SYS-HD-002, SYS-HD-003, SYS-HD-005 |
| AD-206 | The 40-pin header stays empty. The plate is fixed 15° nose-down and is the extrinsic for both sensors | SYS-HD-004, SYS-CMP-004 |
| AD-207 | The contactor drops motor power. Software sends a stop frame and latches. Computer power stays up | SYS-SAF-001, SYS-PWR-004 |
| AD-208 | Computer 0 V joins the motor return only through the CANable GND. Lidar power is a separate 9–27 V rail | SYS-PWR-004 |
| AD-209 | Person tracking, dialogue, and CAN are separate nodes | A camera fault does not have to be the process that talks to the motors |
| AD-210 | MoveIt 2 plans the OpenArm arms in Phase 1. Nav2 and walking wait for Phase 2 | SYS-ARM-001, SYS-P2-001 |
| AD-211 | In Phase 2 the same topic names run on the Thor, with the lower body added. The Nano is removed | SYS-P2-003 |

---

## 4. Views

### 4.1 Context

```text
Base: computer (Nano in Phase 1, Thor in Phase 2), yaw actuator, motor supply through K1, 9–27 V lidar supply
        cable loop, yaw ±110°
Pitch actuator and 15° plate
        Mid-360 (Ethernet) and Gemini 336 (USB 3)
Shell: two ear microphones
```

### 4.2 Phase 1 nodes

| Node | Package | Owns | Does not own |
| --- | --- | --- | --- |
| camera | orbbec_camera | Gemini 336, images, camera IMU | Motors, lidar socket |
| lidar | livox_ros_driver2 | Mid-360 cloud, transformed by neck angles | CAN |
| audio_dialog | hr_head_audio | Ear pair, limiter, reply | Motors |
| person_tracker | hr_head_perception | Detections and angular error | CAN, audio device |
| neck_controller | hr_neck | `can0` transmit, type 1/3/4/24, `/joint_states` | Person model, speakers |
| safety_supervisor | hr_neck | Arm, clear, latch | Image pixels |
| head_bringup | hr_head_bringup | Launch and parameters | Runtime decisions |
| robot_state_publisher | robot_state_publisher | `/tf` from the head URDF | CAN |

### 4.3 Topics

| Topic | Type | Rate | From | To |
| --- | --- | --- | --- | --- |
| `/camera/color/image_raw` | sensor_msgs/Image | 30 Hz | camera | person_tracker |
| `/camera/depth/image_raw` | sensor_msgs/Image | 30 Hz | camera | person_tracker |
| `/camera/imu` | sensor_msgs/Imu | device rate | camera | logs |
| `/hr/person` | hr_msgs/PersonTrack | 15 Hz | person_tracker | neck_controller |
| `/hr/neck/command` | hr_msgs/NeckCommand | on change | person_tracker | neck_controller |
| `/joint_states` | sensor_msgs/JointState | ≥ 50 Hz | neck_controller | robot_state_publisher, logs |
| `/hr/neck/state` | hr_msgs/NeckState | 100 Hz | neck_controller | safety_supervisor, logs |
| `/hr/faults` | hr_msgs/HeadFault | on change and 10 Hz | safety_supervisor | logs |
| `/hr/audio/doa` | std_msgs/Float32 | when available | audio_dialog | logs |
| `/tf` | tf2 | with joint state | robot_state_publisher | tools |

`PersonTrack` carries `bool present` and `float32 yaw_error_rad`, `float32 pitch_error_rad`. `NeckCommand` carries the two target angles. `NeckState` carries measured angle, speed, torque, temperature, mode, and fault bits for each joint. `HeadFault` carries the latch reason as a string and a uint32 code. Field widths are in HR-SDD.

### 4.4 Packages

| Package | Phase | State |
| --- | --- | --- |
| `hr_msgs` | 1 | Extended with PersonTrack, NeckCommand, NeckState, HeadFault. Older balance messages stay in the repo and are not on this launch |
| `hr_neck` | 1 | New. CAN codec and supervisor |
| `hr_head_audio` | 1 | New |
| `hr_head_perception` | 1 | New |
| `hr_head_bringup` | 1 | New launch and parameter file |
| `hr_description` | 1 | Head URDF only |
| `orbbec_camera` | 1 | Upstream Gemini 330 launch |
| `hr_balance_jetson` | retired for Phase 1 | Not in `head_bringup` |

### 4.5 Deployment

| Computer | When | Software |
| --- | --- | --- |
| Jetson Orin Nano Super, 25 W | Phase 1: head, neck, OpenArm arms and hands | The graph in 4.2 plus the OpenArm bringup |
| Jetson AGX Thor | Phase 2: replaces the Nano for everything | The whole Phase 1 graph, plus the legs |
| Development PC | Now | Same Jazzy workspace, CAN and camera mocked |

### 4.6 Later attachment

```text
Phase 1: Nano runs head and neck on can0,
          and the OpenArm arms on their own CAN-FD
    |
    +-- Phase 2: the Thor replaces the Nano, runs that graph and adds the legs
                 Topic names do not change. Nav2 waits until the legs exist
```

High-level nodes still do not open vendor sockets. `neck_controller` owns `can0`. The OpenArm bringup owns the arm CAN-FD interfaces.

---

## 5. Timing

| Path | Budget | Requirement |
| --- | --- | --- |
| Color and depth | 30 Hz, pass at ≥ 25 Hz | SW-CAM-001 |
| Type 1 command | 100 Hz, period 10 ms ± 2 ms | SW-NCK-002 |
| Type 2 feedback | ≥ 80 Hz after type 24 enable | SW-NCK-003 |
| Feedback age that forces stop | 50 ms | SW-NCK-007 |
| Type 4 on the bus after the decision | ≤ 20 ms | SW-NCK-007 |
| Face the person | ≤ 2.0 s to ±0.087 rad, 8 of 10 | SW-TRK-002 |
| Spoken reply | ≤ 3.0 s after end of utterance | SW-AUD-003 |

There is no 1 kHz loop on this computer. The motors close current and position internally. The Jetson is the setpoint source.

---

## 6. Modes

| Mode | Meaning | CAN |
| --- | --- | --- |
| IDLE | Launch, motors not enabled | No type 1 |
| ARMED | Clear was accepted, feedback fresh, no fault | Type 3 may be sent |
| RUN | Type 3 accepted, feedback in motor-run mode | Type 1 at 100 Hz |
| STOP_LATCH | Fault, timeout, undervoltage, or operator stop | Type 4, then silence until clear |

`person_tracker` may publish errors in every mode. `neck_controller` applies them only in RUN, and only inside the angle limits.

---

## 7. Quality and risks

| Quality | How |
| --- | --- |
| Safety | Contactor drops 48 V even if the Jetson process is dead. Software latch covers the case where 48 V is still present |
| Integrability | Topic names survive the move to the Thor |
| Testability | Every budget maps to an SW id and a test in HR-TEST-SW |
| Modifiability | A new limb is a new adapter node. It does not edit `neck_controller` |

| Risk | What the architecture does |
| --- | --- |
| Both motors still at factory id 127 | Setup is outside this graph, one motor at a time, and SW-NCK-009 forbids type 7 here |
| Camera falls back to USB 2 | SW-CAM-001 fails the run. The hub is not in the path |
| Someone grounds the Jetson to the 48 V return a second time | AD-208. The bench card forbids the extra wire |
| Arm protocol is unknown | No frames are reserved for it |
| The retired Teensy diagram is reused by mistake | This document is the Phase 1 architecture. v0.3 is history |

---

## 8. Trace

| View | Requirements |
| --- | --- |
| Nodes and topics | SW-PLT-002, SW-USB-*, SW-CAM-*, SW-AUD-*, SW-TRK-* |
| CAN owner and modes | SW-NCK-*, SW-SAF-002 |
| Power independence | SYS-PWR-004, SW-SAF-001 |
| Later phases | SW-P2-*, SW-LID-001, SW-P4-* |

---

## 9. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-25 | Generic MCU balance stack |
| 0.2 | 2026-11-25 | Modular HAL |
| 0.3 | 2026-11-29 | Teensy, MoveIt, Nav2. Superseded for Phase 1 |
| 0.4 | 2026-12-05 | Orin Nano, CANable, two RobStride 00, Gemini 336L, reSpeaker |
| 0.5 | 2026-12-06 | Head build sheet. Mid-360, Gemini 336, 15° plate, G1+ stops |
| 0.6 | 2026-12-06 | Nano tests the head. Thor runs the whole robot. Arms and hands are OpenArm 2.0 |
| 0.7 | 2026-12-06 | Arms and hands are Phase 1. Phase 2 is the lower body. Neck is two RobStride 01 motors |
| 0.8 | 2026-12-06 | The Thor hosts the OpenArm arms in Phase 1. The Nano hosts the head |
| 0.9 | 2026-12-30 | ROS 2 Humble becomes ROS 2 Jazzy on every computer |
| 0.10 | 2026-12-30 | One Phase 1 computer, the Nano. The whole graph moves to the Thor in Phase 2 |
