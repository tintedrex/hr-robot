# HR-TEST-SW — Software Test Plan

| Field | Value |
| --- | --- |
| Document ID | HR-TEST-SW |
| Version | 0.9 |
| Status | Final |
| Date | 2026-12-30 |
| Standard | IEEE 829 |
| Parent | HR-SRS-SW v0.10, HR-SRS-SYS v0.7 |
| Related | HR-SDD v0.6, HR-ICD v0.8, HR-SAFE v0.8 |
| Google Doc | https://docs.google.com/document/d/1LsWwxxnh3zkzsrSEet2SOepofPLYDHwFdMnZ5n7l0dY/edit |
| Classification | Internal engineering baseline |

Version 0.2 tested a balance loop and a generic real-time link. Those tests are withdrawn. This plan tests the Phase 1 head.

---

## 1. Identifier

HR-TEST-SW-0.9, 30 Dec 2026. The exit test is T-DEMO, which is the Build Plan v5 approval gate.

---

## 2. Introduction

Verify that the software on the Jetson Orin Nano Super makes the head see, hear, and face a person, and that a software hang does not prevent the bench e-stop from removing neck-motor power. The OpenArm joint and gripper check runs on the same Nano. The Thor and the legs are not part of this gate.

**In:** every Must requirement in HR-SRS-SW 0.10, plus the bench inspection the software tests depend on.

**Out:** Arm, hand, torso, leg, LiDAR, Nav2, MoveIt, and any test that treats the bench e-stop as an ISO 13849 function. The Should requirements are recorded if they are tried, and they do not gate T-DEMO.

---

## 3. Test items

| Item | What is on the bench |
| --- | --- |
| TI-JET | Jetson Orin Nano Super, Jazzy, 25 W mode written in the log |
| TI-USB | Port map A1–A4 and the hub |
| TI-CAM | Gemini 336 at 30 fps color and depth, field 90° × 65° |
| TI-AUD | Two Flex boards, two 3968 speakers, limiter, reply wav |
| TI-CAN | CANable, motors id 1 and id 2, private protocol |
| TI-NECK | Codec, limits, latch, `/joint_states` |
| TI-TRK | Person present and the facing behavior |
| TI-SAFE | Contactor versus software stop |
| TI-DEMO | The witnessed gate |

---

## 4. Features to be tested

| Test | Covers | Pass |
| --- | --- | --- |
| T-BOOT | SW-PLT-001, SW-PLT-003, SW-PLT-004 | Ubuntu 24.04, Jazzy, NVMe root, 25 W mode written in the log |
| T-LAUNCH | SW-PLT-002 | One launch. Nodes in HR-SAD section 4.2 are listed |
| T-USB | SW-USB-001, SW-USB-002, SW-USB-003 | Pulling A1 kills only the camera. Demo still passes with the hub unplugged. No GPIO claim |
| T-CAM | SW-CAM-001, SW-CAM-002, SW-CAM-003 | Color and depth ≥ 25 Hz for 60 s. IMU present. Stamps move |
| T-AUD-DEV | SW-AUD-001 | Two capture and two playback devices. A tone on each speaker alone |
| T-AUD-LIM | SW-AUD-002 | Full-scale file stays ≤ 0.40 peak |
| T-AUD-REPLY | SW-AUD-003 | Reply onset ≤ 3.0 s after the utterance end, both speakers |
| T-CAN-ID | SW-NCK-009, SYS-CAN-002 | Capture has ids 1 and 2 only. No type 6, no type 7, no id 127 |
| T-CAN-RATE | SW-NCK-002, SW-NCK-003 | Type 1 period 10 ms ± 2 ms. Type 2 ≥ 80 Hz from each id |
| T-LIMIT | SW-NCK-004, SW-NCK-005 | 3 rad yaw is limited to ±1.920 rad. Pitch of +1 rad is limited to +0.628 rad. 2 N·m becomes 1. A command above the fitted peak sends no frame |
| T-STOP | SW-NCK-007 | Timeout, a forced fault bit, and operator stop each put type 4 on the bus within 20 ms and stop type 1 |
| T-LATCH | SW-NCK-008 | Enable is absent while 48 V is off, and still absent after K1 is reset until clear then arm |
| T-JS | SW-NCK-010 | `neck_yaw_joint` and `neck_pitch_joint` at ≥ 50 Hz |
| T-OWN | SW-NCK-001, SW-SAF-002 | Only `neck_controller` transmits. Tracker and audio have no enable client |
| T-PERSON | SW-TRK-001, SW-TRK-003 | Person at 1.5 m is present. Empty scene holds the last setpoint for 10 s |
| T-FACE | SW-TRK-002 | 8 of 10 facings inside ±5° and 2.0 s, person at 1–2 m |
| T-ESTOP | SW-SAF-001, SYS-SAF-001 | With the software process killed, the mushroom still drops motor power and the Nano stays up |
| T-LOG | SW-LOG-001 | One line each for RUN, STOP_LATCH, fault, undervoltage, refused enable |
| T-DEMO | SW-DEMO-001, SYS-HD-006 | Face, listen, reply, and T-ESTOP, in one witnessed sitting |

---

## 5. Features not tested here

| Feature | Why |
| --- | --- |
| SW-AUD-004, SW-AUD-005 | Should. DOA and a recognizer are logged if present and are not a gate |
| SW-LOG-002 | Should. A missing 30 s dump does not fail T-DEMO |
| SW-P2-*, SW-LID-001, SW-P4-* | Later phases. Confirmed only by absence: no Nav2 node, no arm frames |
| Walking, payload, 60 s stance | Not requirements of HR-SRS-SW 0.10 |
| ISO 13849 performance level | SYS-SAF-002 says this chain is not that function |
| Shipping, duty, PKR | HR-BOM commercial fields |

---

## 6. Approach

1. Inspect the bench against the wiring diagram and HR-ICD section 6 before F1 is inserted. Record the XT30 pin-order check (SYS-SAF-003).
2. Set motor ids and zero with Motor Studio, one motor at a time, then unplug that adapter.
3. Run T-BOOT through T-JS on the stand with the head free to move inside the signed-off limits. Torque cap stays 2.0 N·m.
4. Run T-PERSON and T-FACE with a person, then T-AUD-REPLY.
5. Run T-ESTOP last, because it drops the bus.
6. T-DEMO is steps 4 and 5 witnessed, without the hub.

Tools: `ros2 topic hz`, `ros2 topic echo`, `candump`, a CAN capture saved with the log, and the Phase 1 reply wav. Mocks are allowed for codec unit tests on a PC. T-DEMO is on the real bench only.

---

## 7. Pass and fail

A Must test fails if its pass column is missed. T-DEMO fails if any of T-FACE, T-AUD-REPLY, or T-ESTOP fails in that sitting. A failed T-DEMO does not authorize Phase 2 lower-body spending (SYS-PRG-002). The arm motion in SW-ARM-001 is a separate Phase 1 check and is also required before that spending.

Angle limits used in T-FACE are the signed-off values in `phase1.yaml`, not the 1.57 / 0.52 initials, if the sign-off has landed.

---

## 8. Suspension

Stop the run and open K1 if: a motor fault bit other than the one being injected is set, a joint moves past the signed-off limit, the camera falls back to USB 2, two motors answer the same id, or a second ground wire is found. Resume only after the cause is in the log and the latch has been cleared on purpose.

---

## 9. Deliverables

| Deliverable | From |
| --- | --- |
| This plan | HR-TEST-SW 0.9 |
| Bench inspection sheet | T-ESTOP precondition |
| CAN capture and `ros2` rate notes | T-CAN-RATE, T-CAM |
| T-DEMO witness line: date, person, result | The Phase 2 gate |
| Defect list | Any failed Must test |

---

## 10. Tasks and schedule

The Build Plan v5 steps are the schedule. Dates follow supplier delivery. They are not invented here.

| Step | Plan step | Tests |
| --- | --- | --- |
| 1 | Order parts | HR-BOM and HR-SUP checked against the boxes |
| 2 | Neck on the bench with 48 V and e-stop | Bench inspection, T-CAN-ID, T-CAN-RATE, T-LIMIT, T-STOP, T-LATCH, T-ESTOP |
| 3 | Head assembled | T-USB, T-CAM, T-AUD-DEV |
| 4 | Software on the Nano | T-BOOT, T-LAUNCH, T-JS, T-OWN, T-PERSON, T-FACE, T-AUD-LIM, T-AUD-REPLY, T-LOG |
| 5 | Demo | T-DEMO |

---

## 11. Environment

The Phase 1 wiring diagram: LRS-350-48, K1, the fuses, the mushroom, the CANable with the jumper on, 120 Ω at M1, stubs under 10 cm, Jetson on its own 19 V adapter. Room at normal bench temperature. Person for T-FACE stands 1–2 m in front, inside the yaw and pitch limits. The hub is present for development and removed for T-DEMO.

---

## 12. Responsibilities

| Role | Work |
| --- | --- |
| Software | Runs the table in section 4 and files the captures |
| Head and neck lead | Signs the pin-order check, the limit sign-off, and T-DEMO |
| Budget holder | Uses a passed T-DEMO as the Phase 2 gate. This plan does not sign the purchase |

---

## 13. Risks

| Risk | Effect on the test | Response |
| --- | --- | --- |
| Listing for the SSD does not match SN5000 | Boot test is on a different drive | Any 500 GB PCIe NVMe 2280 is acceptable if the part is written down |
| Switch Science page is the wrong mic | T-AUD-DEV fails | Stop and match P/N 100005504 |
| USB 2 fallback | T-CAM fails and facing is late | Move the camera to A1. Do not use the hub |
| Factory id 127 on both motors | Both move or neither tracks | Repeat Motor Studio, one motor connected |
| Signed-off limits tighter than ±90° / ±30° | T-FACE cannot reach a person who stands too far off axis | Place the person inside the signed-off cone |

---

## 14. Approvals

T-DEMO is accepted when the head and neck lead and the software runner both sign the witness line. That signature is the technical gate in SYS-HD-006.

---

## 15. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-25 | Balance-loop plan |
| 0.2 | 2026-11-25 | Modular HAL plan |
| 0.3 | 2026-12-05 | Phase 1 tests for the Orin Nano and RobStride 00 bench |
| 0.4 | 2026-12-06 | Head build sheet. Gemini 336, Mid-360, G1+ stops |
| 0.5 | 2026-12-06 | Head gate runs on the Orin Nano Super |
| 0.6 | 2026-12-06 | Phase 1 includes the OpenArm arms and hands. Phase 2 is the lower body. Neck motors are RobStride 01 |
| 0.7 | 2026-12-06 | The arm check runs on the Thor. The head check stays on the Nano |
| 0.8 | 2026-12-30 | T-BOOT checks Ubuntu 24.04 and ROS 2 Jazzy |
| 0.9 | 2026-12-30 | The arm check runs on the Nano, like the head check |
