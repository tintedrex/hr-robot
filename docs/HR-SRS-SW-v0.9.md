# HR-SRS-SW — Software Requirements Specification

| Field | Value |
| --- | --- |
| Document ID | HR-SRS-SW |
| Version | 0.9 |
| Status | Final |
| Date | 2026-12-30 |
| Standard | ISO/IEC/IEEE 29148 |
| Parent | HR-SRS-SYS v0.6 |
| Related | HR-SAD v0.9, HR-SDD v0.5, HR-ICD v0.7, HR-TEST-SW v0.8, HR-SAFE v0.7 |
| Google Doc | https://docs.google.com/document/d/1VDBB-N281YLjP3jAktAHLgQmf9X7H4A2MYTDn3syy3U/edit |
| Classification | Internal engineering baseline |

Version 0.3 (29 Nov 2026) specified a full-body controller with a Teensy on USB and a 1 kHz balance loop. That design is not the approved Phase 1 build. This document supersedes it. Phase 1 requirements are Must. Later-phase requirements are Should until that phase is approved.

Counts: **33 Must**, **7 Should**, 40 requirements.

---

## 1. Purpose

Define the software that makes the Phase 1 head pass SYS-HD-006, on the computer and wiring in HR-SRS-SYS, and state what software shall not pretend to do yet.

**In:** Jetson Orin Nano Super for the head and the two RobStride 01 neck motors. Jetson AGX Thor, in the same phase, for the two OpenArm 2.0 arms and hands. ROS 2 Jazzy, MoveIt 2 for the arms, Gemini 336, Mid-360, two ear microphones, and the CANable.

**Phase 2, on the same Thor:** the lower body. The Nano is not the walking computer.

**Out:** Walking, Nav2, a Teensy, the 40-pin header, a slip ring, a Damiao neck motor, and any claim that software is the bench e-stop.

![Phase 1 software context](images/phase1-architecture.png)

---

## 2. Platform

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-PLT-001 | Must | The head host shall be the Jetson Orin Nano Super, part 945-13766-0000-000, running JetPack 7.2 or later with Ubuntu 24.04 and ROS 2 Jazzy. The arm host shall be the Jetson AGX Thor, also on Ubuntu 24.04 and ROS 2 Jazzy, with MoveIt 2, in Phase 1. | Both boards report 24.04 and Jazzy. The Nano log names part 945-13766-0000-000. The Thor log names the T5000 module. |
| SW-PLT-002 | Must | One launch, `head_bringup`, shall start the camera, the lidar, the ear microphones, `neck_controller`, `safety_supervisor`, `person_tracker`, and `audio_dialog`. | `ros2 node list` shows those nodes after one launch. |
| SW-PLT-003 | Must | The Nano power mode used for the demo shall be the 25 W Super mode, and it shall be written in the test log. | The log names the mode before T-DEMO. |
| SW-PLT-004 | Must | The computer running the head shall be the clock for lidar and camera stamps. Software shall attach the yaw and pitch encoder angles to each lidar packet and each depth frame before any mapping step. | One moving-head capture shows both stamps and both angles, and the cloud is already in the base frame. |

---

## 3. USB map

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-USB-001 | Must | Bringup shall bind the Gemini 336 and the CANable by root USB port. The Mid-360 shall be bound by its Ethernet interface. | Unplug the camera. Only the camera node reports loss. The lidar stays up. |
| SW-USB-002 | Must | The camera and the CANable shall be on the Nano’s root ports. A hub shall not sit in those paths. | T-DEMO is repeated with the hub unplugged and still passes. |
| SW-USB-003 | Must | Phase 1 software shall not open the 40-pin header. | No process in the launch claims a GPIO chip. |

---

## 4. Camera

Operating point: color and depth at 30 fps over USB 3. Field used by the tracker: 90° horizontal and 65° vertical. Driver: OrbbecSDK ROS 2 for the Gemini 330 series. Useful range for the demo is 0.26 m to 3 m.

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-CAM-001 | Must | The camera node shall publish color and depth at 30 fps for at least 60 s from the Gemini 336 on a root USB 3 port. | `ros2 topic hz` ≥ 25 Hz on both streams for 60 s. A USB 2 fallback is a fail. |
| SW-CAM-002 | Must | The node shall publish the camera IMU. | IMU topic rate > 0 for 10 s. |
| SW-CAM-003 | Must | Frames shall carry ROS timestamps from the Jetson clock. | Header stamps increase and stay within 1 s of `ros2 topic delay`. |

Topics used by the rest of the graph: `/camera/color/image_raw`, `/camera/depth/image_raw`, `/camera/imu`. The design may remap names. The types stay `sensor_msgs/Image` and `sensor_msgs/Imu`.

---

## 5. Audio

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-AUD-001 | Must | The two ear capsules shall be the capture pair. Software shall not require the reSpeaker Flex boards. The empty top and chin pads shall not be read as channels. | A left-only tap and a right-only tap appear on different channels. |
| SW-AUD-002 | Must | Playback, once a torso speaker is connected, shall pass through a limiter whose peak digital amplitude is at most 0.40 of full scale until a bench measurement raises that ceiling. | A full-scale file is played. The command amplitude stays ≤ 0.40. |
| SW-AUD-003 | Must | `audio_dialog` shall treat a capture level above the voice threshold for ≥ 0.4 s, followed by ≥ 0.3 s below it, as the end of an utterance, and shall start the spoken reply within 3.0 s of that end. | One scripted phrase. Reply onset ≤ 3.0 s. |
| SW-AUD-004 | Should | The node should publish a left-right level difference. It should not publish a front-back direction. A stereo pair cannot tell those apart. | A talker on the left raises the left channel above the right. No rear-azimuth claim is in the log. |
| SW-AUD-005 | Should | Phase 1 may use a fixed reply waveform. A recognizer that selects among replies should be added without changing SW-AUD-002 or SW-AUD-003. | Inspection: the limiter and the 3 s bound stay in the recognizer path. |

---

## 6. Neck

Runtime bus: SocketCAN `can0`, 1 Mbps, CAN FD off, CANable gs_usb. Yaw id 1. Pitch id 2. The codec is the one named for the fitted brand in HR-ICD. RobStride 00 type numbers are not sent unless that codec is the one loaded.

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-NCK-001 | Must | `neck_controller` shall be the only node that transmits on the neck bus `can0`. OpenArm nodes shall use their own CAN-FD interfaces. | No arm node opens `can0` for transmit. |
| SW-NCK-002 | Must | While the neck is in RUN, the controller shall send a position command to each actuator at 100 Hz. | CAN capture: command frames to ids 1 and 2, average period 10 ms ± 2 ms over 10 s. |
| SW-NCK-003 | Must | Each actuator shall report position, velocity, and torque at ≥ 80 Hz while enabled. | Capture shows feedback from ids 1 and 2 at ≥ 80 Hz. |
| SW-NCK-004 | Must | Commanded yaw shall stay inside ±1.920 rad (±110°). Commanded pitch shall stay inside −0.436 rad to +0.628 rad (−25° to +36°). | A command of 3 rad yaw is sent. The frame on the bus is at ±1.920 rad. A pitch command of +1 rad is sent at +0.628 rad. |
| SW-NCK-005 | Must | The torque field shall be clamped to a bench cap of 1.0 N·m. A command above 17 N·m shall be rejected, not clamped. The cap shall not be raised above the RobStride 01 rated torque of 6 N·m. | A 2 N·m command is clamped to 1. A command above 17 N·m produces no motion frame and a fault log. |
| SW-NCK-006 | Must | Kp and Kd shall be parameters. Initial bench values are Kp 20 and Kd 0.5, inside the motor ranges 0–500 and 0–5. | The frames match the parameter file. |
| SW-NCK-007 | Must | On operator stop, on a motor fault bit, on undervoltage, or on feedback older than 50 ms, the controller shall send a stop frame to both actuators and enter STOP_LATCH. | Each cause is injected. The stop frame is on the bus within 20 ms, and command frames stop. |
| SW-NCK-008 | Must | Type 3 (enable) shall be sent only from STOP_LATCH or IDLE after an explicit arm command, and only when both motors have fresh feedback, mode RUN is not yet required, no fault bit is set, and undervoltage is clear. Loss of motor power (e-stop) shall therefore hold the latch until a person clears it after power returns. | Enable during a pulled e-stop is not sent. After reset of K1, enable is still withheld until the clear command. |
| SW-NCK-009 | Must | The runtime node shall not write a mechanical zero and shall not change a CAN id. Those steps are done with the vendor tool, one actuator at a time, before this node runs. | A 10 s capture contains command, feedback, enable, and stop frames only. |
| SW-NCK-010 | Must | Joint names shall be `neck_yaw_joint` (id 1) and `neck_pitch_joint` (id 2). `/joint_states` shall publish both at ≥ 50 Hz while feedback is fresh. | Names and rates match. |

Temperature, mode, and the fault bits inside the type 2 id are decoded as in HR-ICD. Any set fault bit is a fault for SW-NCK-007. Software does not pick a favourite between the manual’s 80 °C and 145 °C overtemperature texts. A set bit is enough.

---

## 7. Person tracking and the demo

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-TRK-001 | Must | `person_tracker` shall publish a person detection from the color and depth streams: present or absent, and the angular error of the person relative to the camera centre. | A person at 1.5 m is marked present. An empty scene is marked absent. |
| SW-TRK-002 | Must | While a person is present and the neck is in RUN, the controller shall drive yaw and pitch so the person is within ±0.087 rad (±5°) of centre, within 2.0 s, without passing the SW-NCK-004 limits. The person stands between 1 m and 2 m in front, inside those limits. | Ten trials. At least 8 meet the 2.0 s and ±5° bounds. |
| SW-TRK-003 | Must | When no person is present, the neck shall hold the last command. It shall not scan. | Empty scene for 10 s. Type 1 setpoints stay at the last values. |
| SW-DEMO-001 | Must | One witnessed run shall satisfy SYS-HD-006: the tracker faces the person (SW-TRK-002), then a spoken utterance produces a reply (SW-AUD-003), with the e-stop still able to drop motor power. | T-DEMO checklist signed. |

---

## 8. Logging and safety software

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-LOG-001 | Must | The host shall log, with ROS time, every RUN / STOP_LATCH / arm transition, every motor fault bit, every undervoltage, and every enable that was refused. | Induce each event. One log line each. |
| SW-LOG-002 | Should | The host should keep the last 30 s of joint state, detections, and fault lines, and write them when STOP_LATCH is entered. | Dump after a forced timeout. Duration ≥ 30 s or the whole run. |
| SW-SAF-001 | Must | Software stop shall be implemented (SW-NCK-007) and shall be described as a second layer. The bench function that removes motor power is the contactor in SYS-SAF-001. Software shall not be documented as a substitute for it. | HR-SAFE and the operator card use that wording. Pulling the e-stop still drops motor power while the Nano process is killed. |
| SW-SAF-002 | Must | `safety_supervisor` shall be the only node that may command arm and clear. `person_tracker` and `audio_dialog` shall publish setpoints and audio only. | Launch graph: those two nodes have no service client to the enable service. |

---

## 9. Later phases

| ID | Priority | Phase | Statement | Test |
| --- | --- | --- | --- | --- |
| SW-ARM-001 | Must | 1 | On the Thor, each OpenArm 2.0 shall be driven through ros2_control on its Damiao CAN-FD bus. The node shall load the OpenArm 2.0 URDF, 7 arm joints plus the one gripper joint. It shall not invent a second motor protocol. The neck stays on the Nano’s RobStride 01 bus and is not on this CAN-FD socket. | A joint on the left arm and the gripper move on the Thor. The capture is Damiao frames. Neck frames stay on the Nano `can0`. |
| SW-ARM-002 | Must | 1 | MoveIt 2, when the OpenArm URDF is loaded, shall command trajectories through ros2_control. It shall not open CAN sockets. Each Arducam B0495 shall be a UVC camera. | Inspection of the arm package. `v4l2` shows one B0495 for each connected arm. |
| SW-P2-001 | Should | 2 | When the lower body is added, the head topics shall keep the names used on the Nano, and the arm topics shall keep the names used on the Thor. | The Phase 2 topic list contains both sets. |
| SW-LID-001 | Must | 1 | The Mid-360 driver shall publish a point cloud from the head plate. The node shall transform each cloud by the yaw and pitch measured at the packet time before any mapping consumer sees it. | A cloud topic is present. A yaw step moves the cloud in the torso frame within one packet period. |
| SW-LID-002 | Should | 1 | Nav2 shall not be launched in Phase 1. | The Phase 1 launch contains no Nav2 node. |
| SW-P2-002 | Should | 2 | Balance and walking software shall be specified in a new SRS revision when the leg interface exists. The numbers in the retired v0.3 file are not requirements. | This document’s Phase 1 tests do not demand a 60 s stance. |
| SW-P2-003 | Should | 2 | Whole-robot e-stop tests shall target the chain designed under SYS-P2-003, not the Phase 1 bench chain. | The Phase 2 plan cites a new safety revision. |

---

## 10. Trace

| Software | System |
| --- | --- |
| SW-PLT-*, SW-USB-* | SYS-CMP-001 … 004, SYS-HD-005 |
| SW-CAM-* | SYS-HD-002 |
| SW-AUD-* | SYS-HD-003, SYS-HD-004 |
| SW-NCK-* | SYS-HD-001, SYS-CAN-*, SYS-SAF-003 |
| SW-TRK-*, SW-DEMO-001 | SYS-HD-006 |
| SW-SAF-* | SYS-SAF-001, SYS-SAF-002, SYS-PWR-004 |
| SW-ARM-* | SYS-ARM-001, SYS-ARM-002 |
| SW-P2-*, SW-LID-* | SYS-P2-*, SYS-LID-001 |

---

## 11. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-24 | Balance-first draft |
| 0.2 | 2026-11-25 | Modular HAL draft |
| 0.3 | 2026-11-29 | Teensy full-body baseline. Superseded |
| 0.4 | 2026-12-05 | Phase 1 head on the Orin Nano, RobStride 00, Gemini 336L, and reSpeaker |
| 0.5 | 2026-12-06 | Head build sheet. Gemini 336, Mid-360, G1+ stops, Damiao or RobStride 01, ear microphones |
| 0.6 | 2026-12-06 | Head test host is the Orin Nano Super. Whole-robot host is the AGX Thor. Arms and hands are OpenArm 2.0 |
| 0.7 | 2026-12-06 | Arms and hands move into Phase 1. Phase 2 is the lower body. Neck is two RobStride 01 motors |
| 0.8 | 2026-12-06 | The Thor is the Phase 1 computer for the OpenArm arms and hands. The Nano stays the head bench |
| 0.9 | 2026-12-30 | Both computers move from Ubuntu 22.04 and ROS 2 Humble to Ubuntu 24.04 and ROS 2 Jazzy. The Nano needs JetPack 7.2 or later |
