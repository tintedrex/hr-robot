# HR-BOM — Master Bill of Materials

| Field | Value |
| --- | --- |
| Document ID | HR-BOM |
| Version | 0.6 |
| Status | Final |
| Date | 2026-12-30 |
| BOM number | AFAQ-HUM-BOM-P1-001 |
| Source revision | Rev 1, 5 Dec 2026, price basis 2 Dec 2026 |
| Currency | USD. PKR is the bank rate on the order date |
| Parent | HR-SRS-SYS v0.7 |
| Google Doc | https://docs.google.com/document/d/1V1x_5StDtyHk_2zgZH-6EHg0yRNTE5Og2xi4ec1rKEw/edit |
| Classification | Internal. For purchase |

The head build sheet of 6 Dec 2026 replaces the Rev 1 camera, microphones, computer, neck actuators, and the decision to defer the lidar. Section 1 is that head, plus the OpenArm arms and hands, which are Phase 1. Section 2 is the previous Rev 1 price list, kept so the 1,447.29 USD total can still be audited. The build sheet does not price the RobStride 01 or the Gemini 336. OpenArm still needs a quote.

---

## 1. Head build sheet

| Part | Mass | Power | Connection | Where |
| --- | --- | --- | --- | --- |
| Livox Mid-360 | 265 g | 6.5 W average, up to 14 W heating | Ethernet, 9–27 V, PTP | On the 15° plate |
| Orbbec Gemini 336 | 99 g | Under 3.0 W average, under 6.5 W peak | USB 3 Type-C, 8-pin sync | Same plate |
| NVIDIA Jetson Thor, T5000 (Phase 2) | Module 100 × 87 mm | 40–130 W | USB 3, Ethernet, CAN | Torso |
| Two microphones | About 10 g allowed | Negligible | Short leads | Ears, on a soft pad |
| Two empty mic pads | None until fitted | None | Holes and a wire path | Top and chin of the shell |
| Yaw actuator | RobStride 01, 380 g | 24–50 V | CAN 1 Mbps | Stand side of the yaw joint |
| Pitch actuator | Same choice as yaw | Same supply as yaw | CAN and power through the yaw loop only | On the pitch axis |
| Aluminium plate | About 100 g allowed | None | Bolted to the pitch output | 15° nose-down |
| Shell | About 150 g allowed | None | Around the plate | Does not carry the sensors |
| Cables | About 40 g allowed | None | Ethernet, USB 3, CAN, motor power, mics | Service loop, then through pitch |

Both neck axes are RobStride 01. The Astra 2 STEP file is a mechanical stand-in and is not a line on this list. Held mass outboard of the pitch axis is about 0.66 kg, about 0.26 N·m at 40 mm.

The Phase 1 computer is the Orin Nano Super already on the Rev 1 list (item 5). It runs the head, the neck, and the OpenArm arms and hands. The AGX Thor is bought in Phase 2 and replaces the Nano for everything.

### Arms and hands, selected

| Part | Qty | Specification | Status |
| --- | --- | --- | --- |
| OpenArm 2.0 arm | 2 | 7 DOF, CAN-FD, Damiao motors inside the arm, 4.1 kg nominal / 6.0 kg peak payload including the hand, 24 V | Phase 1. Quote before purchase. https://openarm.dev/ |
| OpenArm 2.0 hand | 2 | Compact parallel gripper, one DM-J4310-2EC V1.1, 88 mm opening, replaceable fingers, Arducam B0495 in-hand camera | Phase 1, bought with the arm. This is OpenArm’s published hand |

Prices already on file, not a new quote: Thor developer kit 5,499 USD, bought in Phase 2. Mid-360 package (sensor, M12 cable, DDR-60L-24) 1,175.22 USD. Gemini 336 and two RobStride 01 motors need quotes before a purchase order. The Damiao parts listed above are the motors inside OpenArm. They are not a separate neck purchase.

---

## 2. Previous Phase 1 purchase list (Rev 1)

This list is not the head in section 1. Computer on this list: NVIDIA Jetson Orin Nano Super.

| Item | Description | Manufacturer | Model / part | Key specification | Qty | Unit USD | Ext. USD | Supplier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Neck actuator, yaw and pitch, plus spare | RobStride | RobStride 00 | 5 N·m rated, 14 N·m peak, 48 V, CAN, 310 g | 3 | 125.00 | 375.00 | AIFitLab |
| 2 | Depth camera | Orbbec | Gemini 336L, G40155-180, P/N 100100501 | Stereo depth, global-shutter RGB 1280×800 up to 60 fps, IMU, IP65, 124 × 29 × 27.7 mm | 1 | 379.00 | 379.00 | Robotics Center |
| 3 | Microphone array | Seeed Studio | reSpeaker Flex XVF3800 Circular-4, USB, without XIAO, P/N 100005504 | 4-mic board, core, 20 cm FPC, 10 W amp (TPA3139D2) | 2 | 57.99 | 115.98 | Seeed Studio |
| 4 | Speaker | Adafruit | 3968 | 40–50 mm, 4 Ω, 5 W | 2 | 4.95 | 9.90 | Adafruit |
| 5 | Robot computer | NVIDIA | Jetson Orin Nano Super Developer Kit, 945-13766-0000-000 | 8 GB, 67 TOPS, 6-core 1.7 GHz, 7–25 W, 1× GbE, 4× USB 3.2 | 1 | 389.99 | 389.99 | Newegg |
| 6 | Boot drive | Western Digital or equal | WD Blue SN5000 500 GB, WDS500G4B0E | M.2 2280, PCIe Gen4 x4 NVMe. Not SATA | 1 | 56.85 | 56.85 | CDW-G |
| 7 | USB hub, powered | Sabrent | HB-UMP3 | 4× USB 3.0, own 5 V 2.5 A adapter, per-port switches. US plug | 1 | 19.99 | 19.99 | Newegg |
| 8 | USB-to-CAN, runtime | CANable | candleLight type | CAN 2.0B, 1 Mbps, 29-bit id, SocketCAN gs_usb. CAN FD not required | 1 | 40.59 | 40.59 | Newegg (Tech Cabin) |
| 9 | Emergency stop | — | 22 mm mushroom, latching, red, NC | Opens the contactor coil. Does not carry motor current | 1 | 8.99 | 8.99 | Walmart |
| 10 | Motor setup tool | RobStride | USB-to-CAN adapter, Type-C, Seeed SKU 100012096 | CH340, GND / CAN_H / CAN_L. Used with Motor Studio, then removed | 1 | 15.00 | 15.00 | Seeed Studio |
| 11 | Motor power and CAN cable | EYOU | XT30PW (2+2) | 18 AWG power (9 A) plus CAN pair, daisy-chain | 3 | 12.00 | 36.00 | RC Drone |

| | USD |
| --- | --- |
| Head and neck plus bench parts, excluding the Jetson | 1,057.30 |
| Jetson Orin Nano Super (item 5) | 389.99 |
| Phase 1 subtotal | 1,447.29 |
| Shipping, import duty, and taxes | Fill from the freight quote before the PO |
| Landed total | Subtotal plus that quote |
| Exchange rate | PKR per USD on the order date |
| Landed total (PKR) | Landed USD times the rate |

Item 3 shall be the Circular-4 USB board without XIAO. It shall not be XIAO 100070894 and it shall not be the Linear-4. The Seeed listing used for the price opens on Switch Science. Confirm that page before ordering. Item 11’s cheaper alternate is backordered, so the selected seller is RC Drone. Ask AIFitLab whether the RobStride 00 ships with a cable, and still check pin order before power-on.

---

## 3. Phase 1 — local, outside the Rev 1 subtotal

Required by BOM note 3 and by the wiring diagram. Prices are not in the 1,447.29 USD.

| Item | Description | Specification | Qty | Where it sits |
| --- | --- | --- | --- | --- |
| L1 | Bench supply | Mean Well LRS-350-48, 48 V, 7.3 A, 350 W | 1 | Motor bus only. Example seller megatronics.pk |
| L2 | Mains protection | 2-pole MCB, 6 A, plus PE | 1 | Both live conductors. PE to supply FG and chassis |
| L3 | Contactor K1 | 48 V DC coil, contacts rated ≥ 60 VDC | 1 | Cuts motor 48 V |
| L4 | Flyback D1 | 1N5408, ≥ 100 V | 1 | Across the coil |
| L5 | Reset | NO pushbutton | 1 | Seals K1 through aux 13–14 |
| L6 | Fuse F1 | 10 A, DC | 1 | Ahead of K1 on the 48 V feed |
| L7 | Fuse F3 | 5 A | 1 | M1 pitch, CAN id 2 |
| L8 | Fuse F4 | 5 A | 1 | M2 yaw, CAN id 1 |
| L9 | Fuse F6 | 1 A | 1 | Coil / e-stop circuit |
| L10 | Bus capacitor C1 | 470 µF, 100 V | 1 | 48 V bus |
| L11 | TVS D2 | SMDJ58A | 1 | 48 V bus clamp |
| L12 | CAN termination | 120 Ω | 1 | At M1. The CANable jumper is the other end |
| L13 | Amp adapter | 12 V, 2 A | 1 | Only if the Flex manual requires it. Not on the 48 V bus |
| L14 | Mains lead, plug adapters, terminals, wire | Jetson and hub chargers have US plugs | 1 set | Bench |
| L15 | Head shell and test stand | 3D printed, plus brackets and fasteners | 1 | Project-built. Shell must fit the 124 mm camera |

The Jetson 19 V adapter (barrel 5.5×2.5, 100–240 VAC input) is supplied with item 5. It is not a separate purchase.

![Phase 1 wiring, same BOM number](images/phase1-head-wiring.jpg)

---

## 4. Phase 2 and later — not in the Rev 1 total

| Item | Description | Model | Key specification | Qty | Unit USD | Ext. USD | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P2-1 | Main computer | Jetson AGX Thor Developer Kit (T5000) | 128 GB, up to 2,070 FP4 TFLOPS, 1 TB SSD, 40–130 W | 1 | 5,499.00 | 5,499.00 | NVIDIA list. Bought only after the Phase 1 demo. Replaces the Nano for everything |
| P2-2 | Arms, left and right | TBD | Protocol, voltage, payload, shoulder mount | 2 | — | — | Quote |
| P2-3 | Hands | TBD | Match the arms | 2 | — | — | Quote |
| L-1 | 3D LiDAR | Livox Mid-360 | 360° × 59°, 265 g, 6.5 W, Ethernet, 9–27 V | 1 | 1,091.80 | 1,091.80 | Later, when navigation starts. Lowest: RC Drone |
| L-2 | LiDAR cable | M12 12-pin female to RJ45 plus power, 1–1.5 m | Not in the LiDAR box | 1 | 50.99 | 50.99 | Later. Lowest: Newegg (ZBLZGP) |
| L-3 | LiDAR DC-DC | Mean Well DDR-60L-24 | 18–75 V in, 24 V 2.5 A out | 1 | 32.43 | 32.43 | Required with the head Mid-360. Not the motor bus |

| Rollup | USD |
| --- | --- |
| Priced Phase 2 computer | 5,499.00 |
| LiDAR package | 1,175.22 |
| Priced, deferred | 6,674.22 |
| Phase 1 plus Thor, no LiDAR | 6,946.29 |
| Phase 1 plus Thor plus LiDAR | 8,121.51 |

Phase 2 (torso materials and the legs) will be issued as its own BOM. It is not estimated here.

---

## 5. Use of the Rev 1 list

These rows describe the previous purchase list in section 2. They are not the head in section 1.

| Item | Runtime role |
| --- | --- |
| 1, quantity 2 | M2 yaw CAN id 1, M1 pitch CAN id 2. The third motor is a spare |
| 2 | USB-A1, direct |
| 3 and 4 | One Flex and one speaker on USB-A2. The second pair on USB-A4 |
| 5 and 6 | The only Phase 1 computer, booting from the NVMe |
| 7 | Keyboard, mouse, maintenance drive |
| 8 | Runtime CAN. 120 Ω jumper on |
| 9 plus L3–L9 | Bench e-stop. Not an ISO 13849 chain |
| 10 | Setup only |
| 11 | One daisy-chain, one cut for open leads, one spare |

---

## 6. Exclusions

1. Shipping, duty, and the PKR rate.
2. The deferred arms, hands, torso, and legs in section 4.
3. A second ground wire between the Jetson and the 48 V return.
4. A SATA SSD, a XIAO mic variant, and a CAN FD adapter.

---

## 7. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-12-05 | Rev 1 priced lines plus the local wiring parts the workbook left out of the total |
| 0.2 | 2026-12-06 | Head build sheet added. Rev 1 list kept as the previous purchase |
| 0.3 | 2026-12-06 | Orin Nano Super is the head-test computer. Thor is the whole-robot computer. OpenArm 2.0 arms and hands are selected |
| 0.4 | 2026-12-06 | OpenArm arms and hands are Phase 1. Phase 2 is the lower body. Neck is two RobStride 01 motors |
| 0.5 | 2026-12-06 | The Thor is a Phase 1 purchase. It runs the arms. The Nano runs the head |
| 0.6 | 2026-12-30 | The Thor is a Phase 2 purchase again. The Nano runs everything in Phase 1 |
