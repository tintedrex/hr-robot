# HR-SRS-SYS — System Requirements Specification

| Field | Value |
| --- | --- |
| Document ID | HR-SRS-SYS |
| Version | 0.7 |
| Status | Final |
| Date | 2026-12-30 |
| Standard | ISO/IEC/IEEE 29148 |
| Project | AFAQ full-size humanoid, R&D with UET Peshawar |
| Controlling inputs | Head build sheet Humanoid-Robot-Head (6 Dec 2026). Build Plan v5 (3 Dec 2026). BOM AFAQ-HUM-BOM-P1-001 Rev 1 (5 Dec 2026). Jetson pinout reference |
| Google Doc | https://docs.google.com/document/d/1BQIGRhwH8L7Nd0qc4dp6NPtECoazSoI_8dGQaCzQwko/edit |
| Classification | Internal engineering baseline |

This specification replaces the earlier system draft for the work that Build Plan v5 actually approves. Phase 1 is normative. Phases 2 to 4 are binding as gates and as content, and their purchased parts stay unpriced until the quotes named in the plan.

---

## 1. Purpose and scope

### 1.1 Purpose

State what the humanoid program shall be, what Phase 1 shall deliver, and what later phases are not allowed to assume.

### 1.2 In scope

Two phases. Phase 1 is the head, the neck, and the two OpenArm 2.0 arms with their hands, all on a Jetson Orin Nano Super. Phase 2 is the lower body and the torso. In Phase 2 a Jetson AGX Thor replaces the Nano for everything.

### 1.3 Out of scope

Shipping cost and import duty (added when the freight quote exists). Formal ISO certification. A named leg model. A battery design. Untethered walking. Arms and hands are named: OpenArm 2.0.

---

## 2. Program

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-PRG-001 | The program shall produce one full-size humanoid: head, arms, torso, and legs, under one robot computer, built in Pakistan with UET Peshawar. The project builds the head and the torso. Arms and legs are purchased and integrated. | Build Plan v5 phases 1–4 exist as gated work, not as a single purchase. |
| SYS-PRG-002 | Money shall be released one phase at a time. Phase 2, the lower body, starts only after Phase 1 has been demonstrated and the lower-body quote has been approved. | No lower-body purchase order before the Phase 1 head, arm, and hand demo. |
| SYS-PRG-003 | The Rev 1 list of 1,447.29 USD is the previous head purchase. This revision follows the head build sheet, so the computer, depth camera, microphones, neck actuators, and lidar on that list are not the parts to order. A new quote is required before the purchase order. | HR-BOM section 2 names the build-sheet parts. The Rev 1 total is labeled as the previous list. |

---

## 3. Phase 1 product

Phase 1 has one computer. The head in the 6 Dec 2026 build sheet is tested on a Jetson Orin Nano Super. Yaw is the lower neck joint. Pitch is above it and carries one plate. The Livox Mid-360 and the Orbbec Gemini 336 are bolted to that plate. The plate is fixed 15° nose-down. The head shall see, hear, and turn to face a person. A spoken reply remains part of the demo. The build sheet does not name a speaker. The two OpenArm arms and hands in this same phase run on the same Nano. The AGX Thor is the Phase 2 computer.

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-HD-001 | The neck shall have two axes, yaw then pitch, each a RobStride 01. A Damiao motor shall not be fitted on the neck. Mechanical stops are the Unitree G1+ numbers: yaw ±110° (±1.920 rad), pitch −25° to +36° (−0.436 rad to +0.628 rad). | Both axes are RobStride 01 and move inside those stops. |
| SYS-HD-002 | The depth camera shall be one Orbbec Gemini 336, 99 g, average power under 3.0 W, peak under 6.5 W, USB 3 Type-C, 8-pin sync port, field 90° × 65°. The supplied Astra 2 STEP file is a layout stand-in and shall not be ordered as the camera. | The Gemini 336 streams on USB 3. The shell is not cut for the Astra 2 body. |
| SYS-HD-003 | The head shall carry a Livox Mid-360 on the same plate: 265 g, 6.5 W average, up to 14 W while heating, Ethernet, 9–27 V, PTP. Field is 360° horizontal and −7° to +52° vertical relative to the sensor. Body 65 × 65 × 60 mm. The assembly envelope used for fit is 72.7 × 61.4 × 66.8 mm. | A cloud is published. The supply into the lidar is inside 9–27 V. |
| SYS-HD-004 | The plate shall be aluminium, about 100 g allowed, fixed 15° nose-down, and shall be the only mount for the lidar and the depth camera. One measurement of that plate in the pitch-link frame is the extrinsic for both sensors. Removing the plate requires a new measurement. | The wedge angle is 15° ± 1°. The two sensors have no separate flexible brackets. |
| SYS-HD-005 | Hearing shall be two microphones at the ears, about 10 g allowed, on a soft pad off the sensor plate. The shell shall be drilled for four capsules. The top and chin holes stay empty until a later fit. A stereo pair gives left and right. It does not tell front from back. | Two channels capture. The two empty pads are present and unwired. |
| SYS-HD-006 | The demo shall find a person, turn and nod to face them inside the neck stops, and hear an utterance. A spoken reply is still required. The speaker and its amplifier are not named in the head sheet, so they sit in the torso and are not the reSpeaker Flex boards. | Witnessed run in HR-TEST-SW. |
| SYS-HD-007 | The shell is project-built, about 150 g allowed, and does not carry the sensor load. The G1+ head is the class reference. It is not the part being copied. Eye height 1.10 m is an illustration for checking the drawing, not a measured requirement. | The shell matches the plate, the Mid-360 envelope, and the Gemini 336. |
| SYS-HD-008 | A window in front of both sensors shall pass 905 nm, 850 nm, and visible light. Ordinary window glass shall be measured before it is used. Optical glass, NIR-grade acrylic, and fused silica are the acceptable classes. | The cover material is one of those three, or a measured sample is attached to the test log. |
| SYS-HD-009 | Yaw travel shall stay inside ±110° with a cable loop, not a slip ring. The loop shall not be tight at either stop and shall not rub at centre. A mechanical stop shall catch the yaw before the loop goes straight. Ethernet and USB 3 cross yaw and then pitch. Pitch CAN and power cross only the yaw joint. The yaw actuator stays on the torso side of the loop. | Inspection of the loop at left stop, centre, and right stop. |

Held mass outboard of the pitch axis is about 0.66 kg (sensors 364 g, plus plate, shell, microphone, and cable allowances). Static hold is about 0.26 N·m at 40 mm from the pitch axis and about 0.33 N·m at 50 mm. Each RobStride 01 is rated 6 N·m on its specified heat sink, peak 17 N·m, about 380 g, one 14-bit absolute encoder, 24–50 V. That rated torque covers the hold. A 2.6 kg sensor at 80 mm is a different neck and is not this head.

At a level neck the 15° plate puts the lidar’s lower ray on the floor about 2.7 m ahead at the illustrative 1.10 m eye height. At the −25° pitch stop that intersection comes in to about 1.0 m. The Gemini 336 lower ray, 32.5° below its axis, meets the floor about 1.0 m out with the neck level. Range inside the lidar’s lower ray belongs to the depth camera, whose useful band for hands and faces is about 0.26 m to 3 m.

---

## 4. Computer and ports

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-CMP-001 | Phase 1 shall run on the NVIDIA Jetson Orin Nano Super Developer Kit, part 945-13766-0000-000. That kit shall not be mounted on the sensor plate. Phase 1 on that computer is the head, the two RobStride 01 neck motors, the two OpenArm 2.0 arms, and the two OpenArm hands. | The board on the Phase 1 bench is that kit. No Thor is required for SYS-HD-006 or SYS-ARM-001. |
| SYS-CMP-002 | The Gemini 336 shall use a root USB 3 port on the Nano. The CANable shall use another root USB port. The Mid-360 shall use Ethernet on the Nano. The microphones are short leads, not USB microphone boards. | `lsusb` shows the camera and the CANable on root ports. The lidar is on the Ethernet interface. |
| SYS-CMP-003 | A powered hub may serve a keyboard, a mouse, and a maintenance drive. The camera and the CANable shall not be plugged into it. | The demo still passes with the hub unplugged. |
| SYS-CMP-004 | The 40-pin header shall stay unused. Its signals are 3.3 V. Header CAN pins are logic-side only and need a transceiver, which is why the bus uses the CANable. | No wire on the 40-pin header during the demo. |
| SYS-CMP-005 | The computer that is running the head, first the Nano and later the Thor, is the clock for the head. The Mid-360 accepts PTP. The Gemini 336 has hardware timestamps and an 8-pin sync port. The two products do not share a sync wire, so both stamps are placed in one frame by that computer. | A lidar packet and a depth frame from one head pose carry host time and the same neck angles. |

The Orin Nano Super runs from its own 19 V adapter, so an e-stop that drops motor power leaves the head-test computer on. The pinout note’s microSD boot line and the BNO086-to-Teensy example are not this head. The 40-pin header stays empty. The kit is flashed to the NVMe named in the Rev 1 list.

---

## 5. Power, wiring, and bench safety

The wiring diagram in section 8 is the Phase 1 bench configuration. Local parts below are required even though they are outside the 1,447.29 USD total.

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-PWR-001 | The two RobStride 01 neck motors shall be powered at 24–50 V. The 48 V bench supply is inside that range and may be used. Mains shall be 220 V, both live conductors through a 2-pole 6 A MCB, with PE bonded to the supply FG and to the chassis. | The supply nameplate is 24–50 V. PE is continuous. |
| SYS-PWR-002 | Motor current shall pass through F1 (10 A, DC) and contactor K1 before it splits. M1 (pitch) shall be fused by F3 (5 A). M2 (yaw) shall be fused by F4 (5 A). The coil circuit shall be fused by F6 (1 A). | The four fuse ratings are fitted. |
| SYS-PWR-003 | K1 shall be a DC contactor whose coil matches the motor-bus voltage and whose contacts are rated above that voltage. A flyback diode shall sit across the coil. The bus capacitor and TVS shall be rated above the motor bus. | The contactor coil voltage is the voltage named in SYS-PWR-001. |
| SYS-PWR-004 | The head-test computer shall run from its own adapter, so an e-stop that drops motor power leaves it on. The Mid-360 shall be powered at 9–27 V through a converter. It shall not be tied to the motor bus. Computer 0 V shall meet the motor return only through the CANable GND. | Opening K1 leaves the Nano running. The lidar voltage is inside 9–27 V. One ground bond only. |
| SYS-SAF-001 | The e-stop shall be a red 22 mm latching mushroom with an NC contact. It shall open the K1 coil. It shall not carry motor current. A NO reset button shall seal K1 through auxiliary contacts 13–14 after the e-stop is released. | Pressing e-stop drops 48 V at the motors. Reset does nothing while the mushroom is latched. |
| SYS-SAF-002 | This e-stop chain is a bench control. It is not a safety-rated ISO 13849 function, and this program shall not describe it as one. A rated chain is a separate design, required before any untethered walking. | HR-SAFE carries the same sentence. The demo script says “bench e-stop”. |
| SYS-SAF-003 | Connector pin order on the chosen actuator and on the Mid-360 M12 cable shall be checked against the device drawings before the first power-on. | A signed check is in the test log before the motor fuse is inserted. |
| SYS-SAF-004 | The lidar supply and the motor supply shall stay separate. A speaker amplifier, if fitted, shall not be tied to the motor bus. | The test log names the two supplies. |

---

## 6. Neck bus

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-CAN-001 | Both actuators shall use CAN 2.0 at 1 Mbps through one CANable (candleLight / gs_usb). CAN FD is not required. The vendor setup adapter is removed before the runtime node starts. | Runtime link is the CANable. The setup tool is unplugged. |
| SYS-CAN-002 | Yaw CAN id shall be 1 and pitch CAN id shall be 2, set one RobStride 01 at a time before ROS starts. The byte layout is the RobStride 01 CAN 2.0 manual. The RobStride 00 frame table is not assumed to fit the 01. | A capture shows ids 1 and 2. The codec in the test log is the RS01 manual. |
| SYS-CAN-003 | The bus shall be terminated with 120 Ω at each end. Stubs shall be shorter than 10 cm. The pair shall be twisted. | Physical inspection. |
| SYS-CAN-004 | Pitch CAN and pitch power shall cross only the yaw joint. The yaw actuator shall stay on the stand side of the cable loop, next to the head-test computer. | The cable route matches SYS-HD-009. |

---

## 7. Arms in Phase 1, and Phase 2

SYS-ARM-001 and SYS-ARM-002 are Phase 1. The rows marked phase 2 are the lower body, the torso, and the Thor. They are not Phase 1 exit criteria.

| ID | Phase | Statement |
| --- | --- | --- |
| SYS-ARM-001 | 1 | The arms shall be two OpenArm 2.0 arms from https://openarm.dev/. Each arm is 7 DOF, QDD backdrivable, nominal payload 4.1 kg and peak payload 6.0 kg including the hand, sized for a person about 160–165 cm. The control bus in the OpenArm overview is CAN-FD. The arm’s own motors are Damiao: DM-J8009P-2EC on J1 and J2, DM-J4340P-2EC on J3, DM-J4340-2EC on J4, and DM-J4310-2EC V1.1 on J5, J6, and J7. Those Damiao parts are inside the arm. They are not the neck motors. Arm motor supply is 24 V. The 8009P also accepts 24–48 V. | Both arms complete a commanded motion on the Phase 1 computer. |
| SYS-ARM-002 | 1 | The hands shall be OpenArm’s own 2.0 end-effectors, one per arm. The published hand is the compact parallel gripper: one DM-J4310-2EC V1.1, jaw opening 88 mm, replaceable fingers, and one Arducam B0495 in-hand camera (USB 3, 1920×1200). OpenArm does not publish a separate multi-finger dexterous hand. A third-party hand shall not be substituted. | Each gripper opens and closes, and each in-hand camera streams. |
| SYS-P2-001 | 2 | Buy the legs, with their battery, and connect them at the hip. Balance and walking run on the Thor. The leg supplier is chosen before the torso design is released. | A quote exists before torso design is released. No leg is in the Phase 1 demo. |
| SYS-P2-002 | 2 | Build the torso (aluminium and 3D print) as part of the lower-body phase. It shall house the Thor, cooling, contactor, and fuses, provide 24 V for the OpenArm motors, and provide mounts for the neck, the OpenArm shoulders, and the hips. | The torso drawing names those mounts and the 24 V arm feed. |
| SYS-P2-003 | 2 | One NVIDIA Jetson AGX Thor (T5000, 128 GB, 40–130 W) shall replace the Orin Nano Super for the whole robot: head, neck, arms, hands, and lower body. The Phase 1 software moves onto it under the same topic names. The Nano is not part of the Phase 2 robot. Whole-robot e-stop tests are part of Phase 2, on a chain specified then. SYS-SAF-002 still applies until that design exists. | Thor is not required to finish Phase 1. It is required before walking. With the Nano removed, the Phase 1 topics are present on the Thor. |
| SYS-LID-001 | 1 | The Mid-360 is on the head plate under SYS-HD-003, with its M12-to-RJ45 cable and a 9–27 V converter (Mean Well DDR-60L-24 or equal). It is not deferred, and it is not fed from the motor bus. |

Previous priced figures, excluding shipping, duty, and local parts: Rev 1 head list 1,447.29 USD, which includes the Orin Nano Super, Thor 5,499 USD, Mid-360 package 1,175.22 USD. OpenArm 2.0 arms and hands are Phase 1 parts and still need a quote. Two RobStride 01 neck motors and the Gemini 336 still need quotes. The torso and the legs are Phase 2 and stay unpriced.

---

## 8. Arrangement

```text
Head test stand: Jetson Orin Nano Super, yaw actuator, CAN and motor supply, 9–27 V lidar supply
        cable loop across yaw (±110°)
Pitch actuator
        15° nose-down plate
        Livox Mid-360 and Orbbec Gemini 336
Shell: ear microphones, two empty mic pads
```

The earlier RobStride 00 wiring drawing is not the power diagram for this neck. The two RobStride 01 motors use 24–50 V, so the 48 V bench supply may feed them. The lidar never shares that bus. The OpenArm arm motors are a separate 24 V feed.

![Earlier RobStride 00 bench, withdrawn as the head power diagram](images/phase1-head-wiring.jpg)

---

## 9. Verification

| ID | Method |
| --- | --- |
| SYS-PRG-003, SYS-CMP-005, SYS-P2-002 | Inspection of the purchase list against HR-BOM |
| SYS-HD-002, SYS-HD-003, SYS-CMP-002, SYS-CMP-003 | USB map test, then a demo with the hub unplugged |
| SYS-HD-006 | Witnessed demo, HR-TEST-SW item T-DEMO |
| SYS-PWR-001 through SYS-SAF-004 | Inspection of the bench against section 8 before F1 is inserted |
| SYS-CAN-001 through SYS-CAN-004 | CAN capture plus physical inspection |
| SYS-ARM-001, SYS-P2-001 | The OpenArm quote is part of Phase 1. The leg quote exists before the Phase 2 torso design is released |

---

## 10. Trace

Software requirements in HR-SRS-SW 0.10, the architecture in HR-SAD 0.10, the design in HR-SDD 0.6, the interfaces in HR-ICD 0.8, the tests in HR-TEST-SW 0.9, and the safety controls in HR-SAFE 0.8 all use the ids in this document. Parts and sellers are HR-BOM 0.6 and HR-SUP 0.6.

Other documents, outside this requirement set: the simulation setup guide HR-SIM-SETUP v0.1, and the vendor link map HR-COMPONENT-SOURCES.

---

## 11. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-24 | Earlier system draft, before the approved phase plan |
| 0.2 | 2026-12-05 | Aligned to Build Plan v5, BOM Rev 1, and the Orin Nano / RobStride 00 bench |
| 0.3 | 2026-12-06 | Head build sheet. Mid-360 and Gemini 336 on a 15° plate, G1+ neck stops, Damiao or RobStride 01 |
| 0.4 | 2026-12-06 | Meeting: Orin Nano Super tests the head. AGX Thor is the whole-robot computer. Arms and hands are OpenArm 2.0 |
| 0.5 | 2026-12-06 | Phase 1 adds the OpenArm arms and hands. Phase 2 is the lower body and torso. Neck motors are two RobStride 01 only |
| 0.6 | 2026-12-06 | The Jetson AGX Thor runs the OpenArm arms and hands in Phase 1. The Orin Nano Super remains the head-only bench |
| 0.7 | 2026-12-30 | The Orin Nano Super runs everything in Phase 1: head, neck, arms and hands. In Phase 2 the AGX Thor replaces it for everything |
