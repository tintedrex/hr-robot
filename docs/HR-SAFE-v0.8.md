# HR-SAFE — Safety Requirements

| Field | Value |
| --- | --- |
| Document ID | HR-SAFE |
| Version | 0.8 |
| Status | Final |
| Date | 2026-12-30 |
| Standards | ISO 13482 and ISO 10218 are used as engineering guidance. This file is not a certification, not a conformity assessment, and not a performance-level calculation |
| Parent | HR-SRS-SYS v0.7 |
| Related | HR-SRS-SW v0.10, HR-ICD v0.8, HR-TEST-SW v0.9 |
| Google Doc | https://docs.google.com/document/d/1XlJmceu1TX94vy3Gg1vuONQEk5ou3MHaYhsmn0wl0OA/edit |
| Classification | Internal engineering baseline |

---

## 1. What this document is

It lists the hazards of the approved Phase 1 bench and the controls the wiring diagram, the BOM, and the software actually implement.

The Phase 1 e-stop is a bench chain. Wiring note 7 says it is not a safety-rated ISO 13849 function. This document repeats that limit. ISO 13482 (personal care robots) and ISO 10218 (industrial robots) are checklists for energy, contact, and stopping. The head on a stand is not a personal-care product and it is not an industrial robot cell. Nothing below authorizes untethered walking or unsupervised operation.

Version 0.2 assumed a full-size walking machine with a real-time SafeStop that removed torque in 20 ms through STO. Version 0.3 used RobStride 00 motors on 48 V. The neck is now two RobStride 01 motors on 24–50 V, plus a Mid-360 on its own 9–27 V rail. OpenArm’s Damiao motors are a separate 24 V arm bus. Those earlier timing claims are not the Phase 1 safety requirements.

---

## 2. Boundaries

| Item | Boundary |
| --- | --- |
| Energy that software cannot remove | 220 V mains, and 48 V ahead of K1 |
| Energy the contactor removes | 48 V at both motors when the coil opens |
| Energy that stays on during an e-stop | Jetson 19 V, the camera, and the mic boards |
| Software | Sends a CAN stop and latches. It is a second layer, present only while the computer runs |
| People | A bench operator within reach of the mushroom. No public demo without that operator |
| Future | Phase 2 walking needs a new safety design. SYS-SAF-002 stays in force until that design exists |

---

## 3. Hazards and controls

| ID | Hazard | Control | Requirement |
| --- | --- | --- | --- |
| HZ-01 | 220 V on L1 and L2 | 2-pole 6 A MCB. PE to the supply FG and the chassis. Close the mains enclosure | SYS-PWR-001 |
| HZ-02 | 48 V motor bus, up to the 7.3 A supply | F1 10 A ahead of K1. F3 and F4 at 5 A on each motor. Contacts rated ≥ 60 VDC | SYS-PWR-002, SYS-PWR-003 |
| HZ-03 | Contactor coil stuck or welded closed in the operator’s mind | The mushroom is NC in the coil. Releasing it does not re-close K1. Reset is a separate NO seal-in | SYS-SAF-001 |
| HZ-04 | E-stop contact asked to break motor current | The mushroom never carries motor current. K1 does | SYS-SAF-001 |
| HZ-05 | Operator believes the chain is a rated safety function | The bench card and this section say it is not ISO 13849 | SYS-SAF-002 |
| HZ-06 | Software hang while 48 V is still applied | T-ESTOP kills the process and still drops 48 V. The Jetson power is a separate adapter | SW-SAF-001, SYS-PWR-004 |
| HZ-07 | 48 V returns and the motors enable themselves | Software latch. Enable needs a clear after undervoltage is gone | SW-NCK-008 |
| HZ-08 | CAN loss while the motors are enabled | Feedback older than 50 ms sends type 4 and latches | SW-NCK-007 |
| HZ-09 | Both motors left at factory id 127 | Ids set one at a time. Runtime capture must show 1 and 2 only | SYS-CAN-002, SW-NCK-009 |
| HZ-10 | A zero or id command on a mounted head | Type 6 and type 7 are not in the runtime codec | SW-NCK-009 |
| HZ-11 | Torque command above the neck’s needs | Bench cap 1.0 N·m. Reject above 17 N·m. Rated ceiling is the RobStride 01 value, 6 N·m | SW-NCK-005 |
| HZ-12 | Neck hits the shell or a person | Signed-off software limits before the demo. Hold position when no person is seen. No scan | SW-NCK-004, SW-TRK-003 |
| HZ-13 | Stored charge on C1 after K1 opens | Wait and discharge before hands go on the bus. C1 is 470 µF at 100 V | Bench procedure |
| HZ-14 | Wrong XT30 pin order or wrong amp supply | No F1 until the drawing check is signed. 12 V amp adapter only if the Flex manual requires it, and never on the 48 V bus | SYS-SAF-003, SYS-SAF-004 |
| HZ-15 | Extra ground from Jetson 0 V to the 48 V return | One tie, at the CANable GND | SYS-PWR-004 |
| HZ-16 | 5 V logic into the 3.3 V header | Header unused in Phase 1 | SYS-CMP-004 |
| HZ-17 | 850 nm projector in the Gemini 336 and 905 nm from the Mid-360 | Do not stare into the windows at short range. A cover must pass both wavelengths and visible light | Operator card |
| HZ-18 | 10 W amplifier into 5 W speakers | Digital peak ≤ 0.40 of full scale | SW-AUD-002 |
| HZ-19 | Spare motor wired in by mistake | The third RobStride 00 stays off the bus | SYS-HD-001 |
| HZ-20 | A later full-body fall | Not controlled by this file. Phase 2 opens a new revision before walking | SYS-P2-003 |

---

## 4. Safety functions that do exist

| Function | What has to happen | Bound | Proven by |
| --- | --- | --- | --- |
| SF-BENCH | Mushroom opens K1 and removes 48 V from both motors | Operator action. Not a rated response time | T-ESTOP, including with the software killed |
| SF-RESET | K1 stays open until the mushroom is released and reset is pressed | Seal-in drops when the NC opens | Inspection |
| SF-STOP | Software sends type 4 and stops type 1 | Within 20 ms of the software decision | T-STOP |
| SF-LATCH | No type 3 until a person clears the latch after the cause is gone | Holds across the e-stop and the following reset of K1 | T-LATCH |
| SF-CAP | Torque field on the bus stays at or below the bench cap | 1.0 N·m until a written change, and never above the fitted rated torque | T-LIMIT |
| SF-AUDIO | Playback peak stays at or below the limiter | 0.40 full scale | T-AUD-LIM |

There is no STO input on this bench and no claim of a 20 ms torque-off through the motor drive. Opening K1 removes the 48 V feed. That is the bench stop.

---

## 5. Operating rules

1. One operator, mushroom in reach, before either motor is enabled.
2. Hub may be used while developing. T-DEMO is run with it unplugged.
3. Motor Studio adapter is unplugged before `neck_controller` starts.
4. The signed-off yaw and pitch limits are in `phase1.yaml` before anyone stands in front of the head.
5. After an e-stop: release the mushroom, press reset, confirm 48 V, then clear, then arm. Skipping clear is a failed T-LATCH.
6. The head stays on the stand for Phase 1. It is not carried as a worn device and it is not left enabled and unattended.
7. Infrared windows are not a viewing port.

---

## 6. What ISO 13482 and ISO 10218 contributed

Used as questions, not as a certificate:

| Question the standard family asks | Answer for this bench |
| --- | --- |
| Where does hazardous energy come from, and how is it removed? | 48 V through K1. Mains through the MCB. Jetson power is separate and stays on |
| Can a person stop motion without depending on the computer? | Yes. The mushroom does not depend on the Jetson |
| Is restart automatic? | No. Seal-in plus the software latch |
| Are speed and force limited while a person is close? | Torque cap and angle limits. The person stands 1–2 m off for the facing test |
| Is the stop suitable for an unattended or public robot? | No. A new design is required before Phase 2 walking |

ISO 10218’s industrial-robot rules for a safeguarded cell are not met by a lab bench, and this program does not claim that they are. ISO 13482’s personal-care risk reduction is the same: guidance for the hazard list, not a declaration of conformity.

---

## 7. Residual risk

Accepted for Phase 1, by keeping the rules in section 5:

- The contactor, the mushroom, and the fuses are ordinary bench parts. Their failure rates are not calculated here.
- A welded contactor would leave 48 V on. The operator then opens the MCB.
- CAN stop does nothing if the motor bridge ignores it. The contactor is the layer that still works.
- Neck inertia at 2 N·m can still pinch a finger in the mechanism. Hands stay off the linkages while RUN is allowed.

Not accepted, and therefore not allowed by this revision: walking, a person under a lifted arm, and any public operation without the operator at the mushroom.

---

## 8. Trace

| Control | Software and system ids |
| --- | --- |
| SF-BENCH, HZ-03, HZ-04, HZ-05 | SYS-SAF-001, SYS-SAF-002, SW-SAF-001 |
| SF-LATCH, HZ-07 | SW-NCK-008 |
| SF-STOP, HZ-08 | SW-NCK-007 |
| SF-CAP, HZ-11, HZ-12 | SW-NCK-004, SW-NCK-005, SW-TRK-003 |
| HZ-14, HZ-15, HZ-16 | SYS-SAF-003, SYS-PWR-004, SYS-CMP-004 |
| HZ-20 | SYS-P4-002 |

---

## 9. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-25 | Lab notes for a walking stack |
| 0.2 | 2026-11-25 | STO and SafeStop draft for that stack |
| 0.3 | 2026-12-05 | Contactor e-stop for the RobStride 00 bench |
| 0.4 | 2026-12-06 | Head build sheet. Actuator voltage follows the brand. Lidar is a separate 9–27 V rail. Torque cap 1.0 N·m |
| 0.5 | 2026-12-06 | OpenArm motors are a 24 V bus. The head-test e-stop is still the Nano bench chain |
| 0.6 | 2026-12-06 | Neck is two RobStride 01 motors. Walking safety moves to Phase 2 |
| 0.7 | 2026-12-06 | The Thor is powered in Phase 1 because it runs the arms. The neck e-stop remains the Nano bench chain |
| 0.8 | 2026-12-30 | The Nano is the only Phase 1 computer. The Thor is not powered until Phase 2 |
