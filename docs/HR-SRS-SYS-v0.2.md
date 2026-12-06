# HR-SRS-SYS — System Requirements Specification

| Field | Value |
| --- | --- |
| Document ID | HR-SRS-SYS |
| Version | 0.2 |
| Status | Final |
| Date | 2026-12-05 |
| Standard | ISO/IEC/IEEE 29148 |
| Project | AFAQ full-size humanoid, R&D with UET Peshawar |
| Controlling inputs | Build Plan v5 (3 Dec 2026). BOM AFAQ-HUM-BOM-P1-001 Rev 1 (5 Dec 2026). Jetson Orin Nano pinout reference. Phase 1 head and neck wiring diagram |
| Prepared against | Approval request to Mr. Fahad Aziz. BOM prepared by Dr. Syed Misbah Un Noor, Team Lead — Head and Neck |
| Google Doc | https://docs.google.com/document/d/1BQIGRhwH8L7Nd0qc4dp6NPtECoazSoI_8dGQaCzQwko/edit |
| Classification | Internal engineering baseline |

This specification replaces the earlier system draft for the work that Build Plan v5 actually approves. Phase 1 is normative. Phases 2 to 4 are binding as gates and as content, and their purchased parts stay unpriced until the quotes named in the plan.

---

## 1. Purpose and scope

### 1.1 Purpose

State what the humanoid program shall be, what Phase 1 shall deliver, and what later phases are not allowed to assume.

### 1.2 In scope

The four-phase build: head and neck, then arms and hands, then a project-built torso, then a purchased lower body. Phase 1 power, wiring, sensors, computer, and the demo that unlocks Phase 2.

### 1.3 Out of scope

Shipping cost and import duty (added when the freight quote exists). Formal ISO certification. A named arm, hand, or leg model. A battery design. Untethered walking.

---

## 2. Program

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-PRG-001 | The program shall produce one full-size humanoid: head, arms, torso, and legs, under one robot computer, built in Pakistan with UET Peshawar. The project builds the head and the torso. Arms and legs are purchased and integrated. | Build Plan v5 phases 1–4 exist as gated work, not as a single purchase. |
| SYS-PRG-002 | Money shall be released one phase at a time. A phase starts only after the previous phase has been demonstrated and the next phase’s quotes have been approved. | No Phase 2 purchase order before the Phase 1 demo. |
| SYS-PRG-003 | The Phase 1 purchase authority shall be 1,447.29 USD at the Rev 1 listed prices, plus shipping and import duty once the freight quote is in. The 5,499 USD Jetson AGX Thor shall not be bought in Phase 1. | Purchase list matches HR-BOM. Thor is absent from the Phase 1 total. |

Stakeholders: Mr. Fahad Aziz (budget approval), Dr. Syed Misbah Un Noor (head and neck lead), the software team (Jetson behavior), and whoever buys local bench parts (48 V supply, contactor, fuses, head shell).

---

## 3. Phase 1 product

Phase 1 is a robot head and neck on the bench. It shall see, hear, speak, and turn to face a person. The computer is one NVIDIA Jetson Orin Nano Super Developer Kit.

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-HD-001 | The neck shall have two powered axes: yaw (turn) and pitch (nod), each a RobStride 00. A third RobStride 00 shall be kept as a spare and shall stay off the CAN bus. | Two motors move. The spare is recorded and unpowered. |
| SYS-HD-002 | The head shall see with one Orbbec Gemini 336L (G40155-180, P/N 100100501): stereo depth, global-shutter RGB, IMU, body 124 × 29 × 27.7 mm. | The camera streams on a native Jetson USB port. The printed shell fits that body. |
| SYS-HD-003 | The head shall hear with two Seeed reSpeaker Flex XVF3800 Circular-4 USB boards, without XIAO, P/N 100005504. | Both boards enumerate. A spoken utterance is detected. |
| SYS-HD-004 | The head shall speak on two Adafruit 3968 speakers, 4 Ω, 5 W, driven by the Flex 10 W amplifier. Software shall limit volume so the 5 W speakers are not driven as 10 W loads. | Both speakers produce the reply. The gain ceiling in HR-SDD is in force. |
| SYS-HD-005 | Phase 1 shall use only the Jetson Orin Nano Super as the robot computer. Part 945-13766-0000-000. 8 GB, 67 TOPS, 6-core 1.7 GHz, 7–25 W, 1× GbE, 4× USB 3.2. | `SYS-CMP-001` identity is on the bench. No second computer is in the head. |
| SYS-HD-006 | The Phase 1 demo shall: find a person, turn the head to face them, hear an utterance, and play a spoken reply. That demo is the approval gate for Phase 2. | Witnessed run recorded in HR-TEST-SW. |
| SYS-HD-007 | The head shell and the test stand shall be project-built (3D print plus brackets). A commercial head is a design reference only. | The shell on the bench is the project part, and the camera, both mic boards, and both speakers fit it. |

Operating point for the camera in Phase 1, inside the device’s published range: color 1280×800 at 30 fps and depth 1280×800 at 30 fps over USB 3. The device can do color at 60 fps. 30 fps is the required Phase 1 rate. Depth range used for the demo is 1 m to 2 m, inside the ideal range 0.25 m to 6 m.

---

## 4. Computer and ports

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-CMP-001 | The kit shall be flashed from a laptop over USB-C. The kit has no storage of its own. Boot storage shall be a PCIe NVMe M.2 2280, 500 GB, in the Key-M slot. The specified part is WD Blue SN5000 500 GB (WDS500G4B0E). A SATA SSD shall not be fitted. | The board boots from the NVMe. |
| SYS-CMP-002 | USB ports on the Jetson, not the hub, shall be used as follows. USB-A1: Gemini 336L. USB-A2: first reSpeaker. USB-A3: CANable, 120 Ω jumper on. USB-A4: second reSpeaker. The wiring diagram draws A1–A3. A4 is the fourth root port on the kit and carries the second mic and speaker pair from the BOM. | `lsusb` matches this map. |
| SYS-CMP-003 | The powered hub (Sabrent HB-UMP3, 4× USB 3.0, its own 5 V 2.5 A adapter) shall serve keyboard, mouse, and a maintenance drive only. The camera, both mic arrays, and the CANable shall not be plugged into it. | Demo runs with the hub disconnected. |
| SYS-CMP-004 | The 40-pin header shall stay unused in Phase 1. Its signals are 3.3 V. A 5 V GPIO, I2C, SPI, or UART level shall not be connected to it. Header CAN pins are logic-side only and need a transceiver, which is why Phase 1 uses the CANable. | No wire on the 40-pin header during the demo. |
| SYS-CMP-005 | From Phase 2, the main computer shall be a Jetson AGX Thor Developer Kit (128 GB, up to 2,070 FP4 TFLOPS, 40–130 W, list 5,499 USD). The Orin Nano shall remain as a spare and as the head test computer. Software shall move from the Nano to the Thor as part of Phase 2. | Thor is purchased only after SYS-HD-006. The Nano still boots. |

Jetson DC input is the kit adapter: 100–240 VAC in, 19 V barrel 5.5×2.5 out. The carrier jack accepts 9–20 V. Phase 1 uses the supplied 19 V adapter and no other feed.

The Jetson pinout reference lists a microSD as kit boot media and draws a BNO086 on a Teensy 4.1 into the Jetson. Neither is part of this build. Boot storage is the NVMe in SYS-CMP-001. The header stays empty under SYS-CMP-004. The Orbbec IMU is the Phase 1 inertial sensor. The pin table itself remains the reference if a later phase uses J12, and every signal on that header is 3.3 V.

---

## 5. Power, wiring, and bench safety

The wiring diagram in section 8 is the Phase 1 bench configuration. Local parts below are required even though they are outside the 1,447.29 USD total.

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-PWR-001 | Neck motors shall be powered at 48 V from a Mean Well LRS-350-48 (48 V, 7.3 A, 350 W), bought locally. Mains shall be 220 V, both live conductors through a 2-pole 6 A MCB, with PE bonded to the supply FG and to the chassis. | The supply nameplate and the MCB are as stated. PE is continuous. |
| SYS-PWR-002 | Motor current shall pass through F1 (10 A, DC) and contactor K1 before it splits. M1 (pitch) shall be fused by F3 (5 A). M2 (yaw) shall be fused by F4 (5 A). The coil circuit shall be fused by F6 (1 A). | The four fuse ratings are fitted. |
| SYS-PWR-003 | K1 shall be a DC contactor with a 48 V DC coil and contacts rated at least 60 VDC. Diode D1 (1N5408, at least 100 V) shall be across the coil. C1 (470 µF, 100 V) and D2 (SMDJ58A) shall sit on the 48 V bus as drawn. | Parts match the wiring diagram. |
| SYS-PWR-004 | The Jetson shall run from its own 19 V adapter, so an e-stop that drops 48 V leaves the computer on. Jetson 0 V shall meet the 48 V return only through the CANable GND. No other ground tie shall be added. | Opening K1 leaves the Jetson running. One ground bond only. |
| SYS-SAF-001 | The e-stop shall be a red 22 mm latching mushroom with an NC contact. It shall open the K1 coil. It shall not carry motor current. A NO reset button shall seal K1 through auxiliary contacts 13–14 after the e-stop is released. | Pressing e-stop drops 48 V at the motors. Reset does nothing while the mushroom is latched. |
| SYS-SAF-002 | This e-stop chain is a bench control. It is not a safety-rated ISO 13849 function, and this program shall not describe it as one. A rated chain is a separate design, required before any untethered walking. | HR-SAFE carries the same sentence. The demo script says “bench e-stop”. |
| SYS-SAF-003 | CAN cable pin order on the RobStride XT30 (2+2) and the reSpeaker amplifier supply shall be checked against the device drawings before the first power-on. | A signed check is in the test log before F1 is inserted. |
| SYS-SAF-004 | The 12 V, 2 A adapter listed for the speaker amplifier shall be connected only if the Flex manual requires an external amp supply. It shall not be tied to the 48 V bus. | Either the adapter is unused and the reason is logged, or it feeds only the amp. |

---

## 6. Neck bus

| ID | Statement | Acceptance |
| --- | --- | --- |
| SYS-CAN-001 | The motor bus shall be CAN 2.0 at 1 Mbps through one CANable (candleLight / gs_usb). CAN FD is not required. The RobStride USB-CAN adapter (Seeed SKU 100012096) is a setup tool, used to set ids and zero, and is not the runtime bus. | Runtime link is the CANable. Motor Studio has been used and then disconnected. |
| SYS-CAN-002 | Runtime ids, set one motor at a time because the factory id is 127: M2 yaw = 1, M1 pitch = 2. Host id = 0xFD. The BOM remark “pan = 1, tilt = 2” is this same assignment: pan is yaw, tilt is pitch. | `cansniffer` shows ids 1 and 2 and no 127. |
| SYS-CAN-003 | The bus shall be terminated with 120 Ω at each end: the CANable jumper on, and a 120 Ω resistor at M1. Order is CANable, then M2, then M1. Stubs shall be shorter than 10 cm. The pair shall be twisted. | Physical inspection against the wiring diagram. |
| SYS-CAN-004 | Cables shall be EYOU XT30PW (2+2), 18 AWG power (9 A) plus a CAN pair. Three cables: one motor-to-motor, one cut for the CANable and 48 V leads, one spare. | Three cables accounted for. |

Protocol, byte layout, and software behavior are specified in HR-ICD and HR-SRS-SW. The motors shall stay on the RobStride private protocol.

---

## 7. Later phases

These are requirements on the program. They are not Phase 1 exit criteria.

| ID | Phase | Statement |
| --- | --- | --- |
| SYS-P2-001 | 2 | Buy two arms and two matching hands. Before the torso is designed, record each supplier’s control protocol, voltage, mass, payload, and shoulder mount. |
| SYS-P2-002 | 2 | Buy the Jetson AGX Thor only after SYS-HD-006, move the software onto it, and keep the Nano. |
| SYS-P3-001 | 3 | Build the torso (aluminium and 3D print). It shall carry the battery and 48 V distribution, house the Thor, cooling, contactor, and fuses, and provide mounts for the neck, shoulders, and hips. Materials are a local quote. |
| SYS-P4-001 | 4 | Buy the legs, with their battery, and connect them at the torso hip interface. Balance and walking run on the Thor. |
| SYS-P4-002 | 4 | Choose the leg supplier before torso design starts. Whole-robot e-stop tests are part of Phase 4, on a chain that is specified then. SYS-SAF-002 still applies until that design exists. |
| SYS-LID-001 | Later | A Livox Mid-360 package (LiDAR, M12-to-RJ45 cable, Mean Well DDR-60L-24) may be bought when navigation starts. It is not in Phase 1. The Mid-360 accepts 9–27 V, so it shall not be tied straight to 48 V. The chin mount is unconfirmed. |

Priced figures from the plan, excluding shipping, duty, and local parts: Phase 1 is 1,447.29 USD. Thor is 5,499 USD. The LiDAR package is 1,175.22 USD. Priced total without the LiDAR is 6,946.29 USD. With the LiDAR it is 8,121.51 USD. Arms, hands, torso, and legs are unpriced.

---

## 8. Wiring diagram

![Phase 1 head and neck wiring](images/phase1-head-wiring.jpg)

---

## 9. Verification

| ID | Method |
| --- | --- |
| SYS-PRG-003, SYS-CMP-005, SYS-P2-002 | Inspection of the purchase list against HR-BOM |
| SYS-HD-002, SYS-HD-003, SYS-CMP-002, SYS-CMP-003 | USB map test, then a demo with the hub unplugged |
| SYS-HD-006 | Witnessed demo, HR-TEST-SW item T-DEMO |
| SYS-PWR-001 through SYS-SAF-004 | Inspection of the bench against section 8 before F1 is inserted |
| SYS-CAN-001 through SYS-CAN-004 | CAN capture plus physical inspection |
| SYS-P2-001, SYS-P4-002 | The quote file exists before Phase 3 design is released |

---

## 10. Trace

Software requirements in HR-SRS-SW 0.4, the architecture in HR-SAD 0.4, the design in HR-SDD 0.1, the interfaces in HR-ICD 0.3, the tests in HR-TEST-SW 0.3, and the safety controls in HR-SAFE 0.3 all use the ids in this document. Parts and sellers are HR-BOM 0.1 and HR-SUP 0.1.

---

## 11. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-24 | Earlier system draft, before the approved phase plan |
| 0.2 | 2026-12-05 | Final. Aligned to Build Plan v5 (3 Dec 2026), BOM Rev 1, the Jetson pinout, and the Phase 1 wiring diagram. Pinout conflicts (microSD boot, Teensy example) are called out and not adopted |
