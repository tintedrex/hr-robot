# HR-SAD — Software Architecture Document

| Field | Value |
| --- | --- |
| Document ID | HR-SAD |
| Version | 0.4 |
| Status | Final |
| Date | 2026-12-05 |
| Standard | ISO/IEC/IEEE 42010 |
| Parent | HR-SRS-SYS v0.2, HR-SRS-SW v0.4 |
| Related | HR-SDD v0.1, HR-ICD v0.3 |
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
| Phase 2 | How the same topics move onto the Thor, and where arms will plug in |
| V&V | Which nodes prove SYS-HD-006 |

---

## 3. Decisions

| ID | Decision | Why it is fixed |
| --- | --- | --- |
| AD-201 | ROS 2 Humble on the Jetson Orin Nano Super is the only Phase 1 computer | SYS-HD-005, SYS-CMP-001 |
| AD-202 | The CANable on USB-A3 is the runtime CAN port. SocketCAN `can0` at 1 Mbps, CAN FD off | SYS-CAN-001. The 40-pin CAN pins have no transceiver |
| AD-203 | `neck_controller` is the only transmitter on `can0` | One owner of enable, stop, and torque |
| AD-204 | Motors stay on the RobStride private protocol. Host id 0xFD, yaw id 1, pitch id 2 | SYS-CAN-002 and the RS00 manual |
| AD-205 | The Gemini 336L and both Flex boards sit on root USB ports. The hub is maintenance only | SYS-CMP-002, SYS-CMP-003 |
| AD-206 | The 40-pin header and the Teensy example in the pinout note are unused | The approved wiring has neither. The Orbbec IMU is the Phase 1 inertial sensor |
| AD-207 | Removing 48 V is the contactor’s job. Software sends a motor-stop frame and latches | SYS-SAF-001, SYS-SAF-002. The Jetson 19 V adapter stays up |
| AD-208 | Jetson 0 V joins the 48 V return only through the CANable GND | SYS-PWR-004 |
| AD-209 | Person tracking, dialogue, and CAN are separate nodes | A camera fault does not have to be the process that talks to the motors |
| AD-210 | MoveIt 2, Nav2, and walking are not in the Phase 1 graph. They attach in later phases behind new adapters | SYS-P2-001, SYS-LID-001, SYS-P4-001 |
| AD-211 | From Phase 2 the same topic names run on the Thor. The Nano remains able to launch the head | SYS-P2-002 |

---

## 4. Views

### 4.1 Context

```text
220 V -- MCB -- LRS-350-48 -- F1 -- K1 -- F3/F4 -- RobStride 00 yaw and pitch
                e-stop opens K1
Jetson 19 V adapter (stays on)
    USB-A1  Gemini 336L
    USB-A2  reSpeaker + speaker
    USB-A3  CANable -- CAN 1 Mbps -- M2 yaw -- M1 pitch
    USB-A4  reSpeaker + speaker
```

### 4.2 Phase 1 nodes

| Node | Package | Owns | Does not own |
| --- | --- | --- | --- |
| camera | orbbec_camera | USB-A1, images, camera IMU | Motors |
| audio_dialog | hr_head_audio | USB-A2 and USB-A4, limiter, reply | Motors |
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
| Jetson Orin Nano Super, 25 W mode, NVMe root | Phase 1, and later as the head bench | The graph in 4.2 |
| Development PC | Now | Same Humble workspace, CAN and camera mocked |
| Jetson AGX Thor | Phase 2, after the demo | Same topic names. Arms added beside `neck_controller`, not inside it |

### 4.6 Later attachment

```text
Phase 1 graph
    |
    +-- Phase 2: arm adapter (protocol from the quote) and MoveIt
    |            Thor runs the graph. Nano can still launch the head
    +-- Later:   Mid-360 driver, only behind DDR-60L-24, then Nav2
    +-- Phase 4: leg adapter and a new balance specification
```

High-level nodes still do not open vendor sockets. That rule is unchanged. The vendor socket in Phase 1 is the one CAN socket inside `neck_controller`.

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
| 0.4 | 2026-12-05 | Final. Orin Nano, CANable, two RobStride 00, Orbbec, reSpeaker |
