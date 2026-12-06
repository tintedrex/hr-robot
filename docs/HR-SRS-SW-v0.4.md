# HR-SRS-SW — Software Requirements Specification

| Field | Value |
| --- | --- |
| Document ID | HR-SRS-SW |
| Version | 0.4 |
| Status | Final |
| Date | 2026-12-05 |
| Standard | ISO/IEC/IEEE 29148 |
| Parent | HR-SRS-SYS v0.2 |
| Related | HR-SAD v0.4, HR-SDD v0.1, HR-ICD v0.3, HR-TEST-SW v0.3, HR-SAFE v0.3 |
| Google Doc | https://docs.google.com/document/d/1VDBB-N281YLjP3jAktAHLgQmf9X7H4A2MYTDn3syy3U/edit |
| Classification | Internal engineering baseline |

Version 0.3 (29 Nov 2026) specified a full-body controller with a Teensy on USB and a 1 kHz balance loop. That design is not the approved Phase 1 build. This document supersedes it. Phase 1 requirements are Must. Later-phase requirements are Should until that phase is approved.

Counts: **30 Must**, **9 Should**, 39 requirements.

---

## 1. Purpose

Define the software that makes the Phase 1 head pass SYS-HD-006, on the computer and wiring in HR-SRS-SYS, and state what software shall not pretend to do yet.

**In:** Jetson Orin Nano Super, ROS 2 Humble, the Orbbec, both reSpeaker boards, both speakers, the CANable, and the two RobStride 00 motors.

**Out:** Walking, MoveIt, Nav2, a Teensy, use of the 40-pin header, and any claim that software is the bench e-stop.

![Phase 1 software context](images/phase1-architecture.png)

---

## 2. Platform

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-PLT-001 | Must | The Phase 1 host shall be the Jetson Orin Nano Super running JetPack 6 (Ubuntu 22.04) and ROS 2 Humble. | `lsb_release` shows 22.04. `ros2` is Humble. The board is part 945-13766-0000-000. |
| SW-PLT-002 | Must | One launch, `head_bringup`, shall start the camera, both audio devices, `neck_controller`, `safety_supervisor`, `person_tracker`, and `audio_dialog`. | `ros2 node list` shows those nodes after one launch. |
| SW-PLT-003 | Must | During the demo the Jetson power mode shall be the 25 W Super mode of this kit, so the camera, audio, and CAN run together. | The mode is recorded in the test log before T-DEMO. |
| SW-PLT-004 | Must | The boot disk shall be the PCIe NVMe in SYS-CMP-001. Software images shall not depend on a microSD. | The root filesystem is on the NVMe. |

---

## 3. USB map

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-USB-001 | Must | Bringup shall bind devices by USB port, matching SYS-CMP-002: A1 Gemini 336L, A2 first reSpeaker, A3 CANable, A4 second reSpeaker. | Unplug one device. Only its node reports loss. |
| SW-USB-002 | Must | The camera, both mic arrays, and the CANable shall be on the Jetson root ports. The Sabrent hub shall not sit in those paths. | T-DEMO is repeated with the hub unplugged and still passes. |
| SW-USB-003 | Must | Phase 1 software shall not open the 40-pin header. | No process in the launch claims a GPIO chip. |

---

## 4. Camera

Operating point: color 1280×800 at 30 fps, depth 1280×800 at 30 fps, USB 3. Driver: OrbbecSDK ROS 2, launch `gemini_330_series.launch.py`.

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-CAM-001 | Must | The camera node shall publish color and depth at the operating point for at least 60 s, from the device on USB-A1. | `ros2 topic hz` ≥ 25 Hz on both streams for 60 s. A USB 2 fallback (color stuck near 5 fps at 1280×800) is a fail. |
| SW-CAM-002 | Must | The node shall publish the camera IMU. | IMU topic rate > 0 for 10 s. |
| SW-CAM-003 | Must | Frames shall carry ROS timestamps from the Jetson clock. | Header stamps increase and stay within 1 s of `ros2 topic delay`. |

Topics used by the rest of the graph: `/camera/color/image_raw`, `/camera/depth/image_raw`, `/camera/imu`. The design may remap names. The types stay `sensor_msgs/Image` and `sensor_msgs/Imu`.

---

## 5. Audio

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-AUD-001 | Must | Each reSpeaker Flex shall appear as its own USB audio device, A2 and A4, and the matching Adafruit 3968 shall be the speaker on that board. | Two capture devices and two playback devices. A tone plays on each speaker alone. |
| SW-AUD-002 | Must | Playback shall pass through a limiter whose peak digital amplitude is at most 0.40 of full scale, until a bench measurement recorded in HR-SDD raises that ceiling. The 10 W amplifier shall not be run open into the 5 W speakers. | A full-scale file is played. The captured command amplitude stays ≤ 0.40. |
| SW-AUD-003 | Must | `audio_dialog` shall treat a capture level above the voice threshold for ≥ 0.4 s, followed by ≥ 0.3 s below it, as the end of an utterance, and shall start the spoken reply within 3.0 s of that end. | One scripted phrase. Reply onset ≤ 3.0 s. Both speakers used. |
| SW-AUD-004 | Should | The node should publish a direction-of-arrival in radians when the XVF3800 exposes it, on `/hr/audio/doa`. | Topic present with a value while a talker is 45° off axis, or a log line that this firmware build has no DOA. |
| SW-AUD-005 | Should | Phase 1 may use a fixed reply waveform. A recognizer that selects among replies should be added without changing SW-AUD-002 or SW-AUD-003. | Inspection: the limiter and the 3 s bound stay in the recognizer path. |

---

## 6. Neck

Runtime bus: SocketCAN `can0`, 1 Mbps, CAN FD off, CANable gs_usb. Motors stay on the RobStride private protocol. Host CAN id `0xFD`. Yaw motor id `1`. Pitch motor id `2`. Layout is HR-ICD section 5.

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-NCK-001 | Must | `neck_controller` shall be the only node that sends CAN frames. | A second socket open on `can0` for transmit is absent from the launch. |
| SW-NCK-002 | Must | While the neck is in RUN, the controller shall send communication type 1 (operation control) to each motor at 100 Hz. | CAN capture: type 1 to ids 1 and 2, average period 10 ms ± 2 ms over 10 s. |
| SW-NCK-003 | Must | Each motor shall be placed in active report (type 24) so a type 2 feedback frame arrives about every 10 ms. | Capture shows type 2 from ids 1 and 2 at ≥ 80 Hz. |
| SW-NCK-004 | Must | Commanded yaw shall stay inside a parameter, initial value ±1.57 rad. Commanded pitch shall stay inside a parameter, initial value ±0.52 rad. Both values shall be replaced by the signed-off stand limits before T-DEMO, and the demo shall use the signed-off values. | A command of 3 rad yaw is sent. The frame on the bus is at the limit. The log names the signed-off numbers. |
| SW-NCK-005 | Must | The torque field shall be clamped to a bench cap of 2.0 N·m. A command above 14 N·m shall be rejected, not clamped. The cap may be raised in writing up to the 5.0 N·m rated torque, and shall not be raised above 5.0 N·m for Phase 1. | A 10 N·m command is clamped to 2. A 15 N·m command produces no type 1 frame and a fault log. |
| SW-NCK-006 | Must | Kp and Kd shall be parameters. Initial bench values are Kp 20 and Kd 0.5, inside the motor ranges 0–500 and 0–5. | The frames match the parameter file. |
| SW-NCK-007 | Must | On operator stop, on a motor fault bit, on undervoltage, or on feedback older than 50 ms, the controller shall send type 4 (stop) to both motors and enter STOP_LATCH. | Each cause is injected. Type 4 is on the bus within 20 ms of the decision, and type 1 stops. |
| SW-NCK-008 | Must | Type 3 (enable) shall be sent only from STOP_LATCH or IDLE after an explicit arm command, and only when both motors have fresh feedback, mode RUN is not yet required, no fault bit is set, and undervoltage is clear. Loss of 48 V (e-stop) shall therefore hold the latch until a person clears it after power returns. | Enable during a pulled e-stop is not sent. After reset of K1, enable is still withheld until the clear command. |
| SW-NCK-009 | Must | The controller shall not send type 6 (set mechanical zero) and shall not send type 7 (change CAN id). Zero and ids are set with Motor Studio, one motor at a time, before this node runs. | A 10 s capture contains types 1, 2, 3, 4, and 24 only. |
| SW-NCK-010 | Must | Joint names shall be `neck_yaw_joint` (id 1) and `neck_pitch_joint` (id 2). `/joint_states` shall publish both at ≥ 50 Hz while feedback is fresh. | Names and rates match. |

Temperature, mode, and the fault bits inside the type 2 id are decoded as in HR-ICD. Any set fault bit is a fault for SW-NCK-007. Software does not pick a favourite between the manual’s 80 °C and 145 °C overtemperature texts. A set bit is enough.

---

## 7. Person tracking and the demo

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-TRK-001 | Must | `person_tracker` shall publish a person detection from the color and depth streams: present or absent, and the angular error of the person relative to the camera centre. | A person at 1.5 m is marked present. An empty scene is marked absent. |
| SW-TRK-002 | Must | While a person is present and the neck is in RUN, the controller shall drive yaw and pitch so the person is within ±0.087 rad (±5°) of centre, within 2.0 s, without passing the SW-NCK-004 limits. The person stands between 1 m and 2 m in front, inside those limits. | Ten trials. At least 8 meet the 2.0 s and ±5° bounds. |
| SW-TRK-003 | Must | When no person is present, the neck shall hold the last command. It shall not scan. | Empty scene for 10 s. Type 1 setpoints stay at the last values. |
| SW-DEMO-001 | Must | One witnessed run shall satisfy SYS-HD-006: the tracker faces the person (SW-TRK-002), then a spoken utterance produces a reply (SW-AUD-003), with the e-stop still able to drop 48 V. | T-DEMO checklist signed. |

---

## 8. Logging and safety software

| ID | Priority | Statement | Test |
| --- | --- | --- | --- |
| SW-LOG-001 | Must | The host shall log, with ROS time, every RUN / STOP_LATCH / arm transition, every motor fault bit, every undervoltage, and every enable that was refused. | Induce each event. One log line each. |
| SW-LOG-002 | Should | The host should keep the last 30 s of joint state, detections, and fault lines, and write them when STOP_LATCH is entered. | Dump after a forced timeout. Duration ≥ 30 s or the whole run. |
| SW-SAF-001 | Must | Software stop shall be implemented (SW-NCK-007) and shall be described as a second layer. The bench function that removes 48 V is the contactor in SYS-SAF-001. Software shall not be documented as a substitute for it. | HR-SAFE and the operator card use that wording. Pulling the e-stop still drops 48 V while the Jetson process is killed. |
| SW-SAF-002 | Must | `safety_supervisor` shall be the only node that may command arm and clear. `person_tracker` and `audio_dialog` shall publish setpoints and audio only. | Launch graph: those two nodes have no service client to the enable service. |

---

## 9. Later phases

| ID | Priority | Phase | Statement | Test |
| --- | --- | --- | --- | --- |
| SW-P2-001 | Should | 2 | When SYS-P2-002 is approved, the Phase 1 graph shall start on the Thor under the same topic names. The Nano shall still be able to launch it for head tests. | Topic list matches this document on both boards. |
| SW-P2-002 | Should | 2 | Arm and hand software shall wait for the supplier protocol, voltage, and URDF required by SYS-P2-001. No arm protocol is invented in advance. | No arm vendor frames in the Phase 1 capture. |
| SW-P2-003 | Should | 2 | MoveIt 2, when the arm URDF exists, shall command trajectories through ros2_control. It shall not open CAN sockets. | Inspection of the future arm package. |
| SW-LID-001 | Should | Later | A Livox Mid-360 driver shall be added only with the DDR-60L-24 in the power path. Nav2 shall not be launched in Phase 1. | Phase 1 launch contains no Nav2 node. |
| SW-P4-001 | Should | 4 | Balance and walking software shall be specified in a new SRS revision when the leg interface exists. The numbers in the retired v0.3 file are not requirements. | This document’s Phase 1 tests do not demand a 60 s stance. |
| SW-P4-002 | Should | 4 | Whole-robot e-stop tests shall target the chain designed under SYS-P4-002, not the Phase 1 bench chain. | The Phase 4 plan cites a new safety revision. |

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
| SW-P2-*, SW-LID-*, SW-P4-* | SYS-P2-*, SYS-P3-001, SYS-P4-*, SYS-LID-001 |

---

## 11. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-24 | Balance-first draft |
| 0.2 | 2026-11-25 | Modular HAL draft |
| 0.3 | 2026-11-29 | Teensy full-body baseline. Superseded |
| 0.4 | 2026-12-05 | Final. Phase 1 head and neck on the Orin Nano, CAN, Orbbec, and reSpeaker |
