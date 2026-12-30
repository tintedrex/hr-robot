# HR-ICD — Interface Control Document

| Field | Value |
| --- | --- |
| Document ID | HR-ICD |
| Version | 0.8 |
| Status | Final |
| Date | 2026-12-30 |
| Parent | HR-SRS-SYS v0.7 |
| Related | HR-SAD v0.10, HR-SDD v0.6, HR-BOM v0.6 |
| Google Doc | https://docs.google.com/document/d/1-ebccTA3ErIerhoI9qA0i0ZkHVCAOYju8nQHdDmVHtU/edit |
| Classification | Internal engineering baseline |

Version 0.3 described the Orin Nano bench and two RobStride 00 motors. This revision follows the 6 Dec 2026 head build sheet.

The neck codec is the RobStride 01 CAN 2.0 manual. The RobStride 00 byte tables later in this file are kept so an older capture can be read. They are not the neck frames. Damiao frames belong on the OpenArm CAN-FD buses, not on the neck. A set fault bit is still a fault.

---

## 1. Interface index

| ID | From | To | Medium |
| --- | --- | --- | --- |
| IF-USB-CAM | Nano root USB 3 during the head test | Gemini 336 | USB 3 Type-C, data and power, 8-pin sync port unused as a shared wire |
| IF-ETH-LID | Nano Ethernet during the head test | Mid-360 | Ethernet, PTP. Power is 9–27 V, not the motor bus |
| IF-AUD | Torso audio input | Two ear capsules | Short leads. Two shell holes stay empty |
| IF-USB-CAN | Nano root USB during the head test | CANable | USB, gs_usb |
| IF-ARM | Nano in Phase 1, Thor in Phase 2 | Two OpenArm 2.0 arms and their grippers | CAN-FD, Damiao protocol, 24 V. Separate from the neck `can0`. In-hand camera is USB UVC, Arducam B0495 |
| IF-CAN | CANable | Yaw id 1, then pitch id 2 | CAN 2.0, 1 Mbps, twisted pair, cable loop not a slip ring |
| IF-PWR-MOT | Motor supply via K1 | Two RobStride 01 neck motors | 24–50 V. The 48 V bench supply is allowed |
| IF-PWR-JET | Kit adapter | Jetson barrel | 19 V, 5.5×2.5 |
| IF-ESTOP | Mushroom NC | K1 coil | 48 V coil circuit, F6 1 A |
| IF-GND | CANable GND | 48 V return star | The only ground tie |
| IF-HUB | Hub | keyboard, mouse, drive | Not a robot-sensor interface |
| IF-HDR | 40-pin header | nothing in Phase 1 | Reserved, 3.3 V if ever used |
| IF-ROS | nodes | nodes | Topics in HR-SAD section 4.3 |

![Wiring of IF-PWR-MOT, IF-ESTOP, IF-CAN, and the USB ports](images/phase1-head-wiring.jpg)

---

## 2. USB

| Port | Device | Notes |
| --- | --- | --- |
| USB-A1 | Orbbec Gemini 336L, G40155-180 | Direct. Not the hub. USB 3 required for 1280×800 at 30 fps |
| USB-A2 | reSpeaker Flex XVF3800, P/N 100005504, plus Adafruit 3968 | First pair |
| USB-A3 | CANable, candleLight, 120 Ω jumper fitted | Runtime CAN. Motor Studio adapter unplugged |
| USB-A4 | Second Flex and second speaker | BOM quantity is two. The drawing shows one pair as the pattern |
| USB-C | Laptop, SDK Manager / recovery | Not a sensor port during the demo |
| Hub HB-UMP3 | Maintenance only | Own 5 V 2.5 A supply. US plug |

Camera operating point on IF-USB-CAM: color 1280×800 at 30 fps, depth 1280×800 at 30 fps. RGB field of view used by the tracker: 94° by 68°, ±3°. Depth ideal range includes the 1–2 m demo. The camera IMU crosses this same USB interface. Average camera power is under 3 W from USB.

Audio: the Flex amplifier is a TPA3139D2 rated 10 W. Each speaker is 4 Ω, 5 W. Software gain on the playback path is capped at 0.40 of full scale until a measured ceiling replaces it. A separate 12 V 2 A adapter is connected only if the Flex manual requires it, and only to the amp.

---

## 3. CAN physical

| Item | Value |
| --- | --- |
| Bit rate | 1 Mbps. CAN FD off |
| Frame | 29-bit extended. 8 data bytes |
| Termination | 120 Ω at the CANable (jumper on) and 120 Ω at M1 |
| Order | CANable, then M2 (yaw, id 1), then M1 (pitch, id 2) |
| Stubs | under 10 cm |
| Cable | EYOU XT30PW (2+2), 18 AWG power rated 9 A, plus the CAN pair |
| Host id | 0xFD |
| Factory motor id | 127, changed in Motor Studio, one motor at a time, before ROS |
| Spare motor | Not connected |

**Pin order of the XT30 (2+2) on the RobStride 00 is not specified in this ICD.** Wiring note 6 requires a check against the motor drawing before F1 is inserted. Do not assume a colour code.

Logic-side CAN on the Jetson 40-pin header is not this interface. Those pins need a transceiver this build does not fit.

---

## 4. Identifier packing

| Bits | Name |
| --- | --- |
| 28–24 | Communication type |
| 23–8 | Type-specific |
| 7–0 | Destination address, or host id on a reply, as the type table says |

Data bytes for types 1 and 2 are big-endian. The scale from a uint16 is

`value = raw / 65535 * (v_max - v_min) + v_min`

| Quantity | v_min | v_max |
| --- | --- | --- |
| Angle | −4π rad | +4π rad |
| Angular velocity | −33 rad/s | +33 rad/s |
| Torque | −14 N·m | +14 N·m |
| Kp | 0 | 500 |
| Kd | 0 | 5 |

---

## 5. Communication types used

### 5.1 Type 1 — operation control (host → motor)

| Bits / bytes | Content |
| --- | --- |
| 28–24 | 1 |
| 23–8 | Torque uint16 |
| 7–0 | Motor id, 1 or 2 |
| Data 0–1 | Angle uint16 |
| Data 2–3 | Speed uint16. Phase 1 sends the encoding of 0 rad/s |
| Data 4–5 | Kp uint16. Parameter, initial 20 |
| Data 6–7 | Kd uint16. Parameter, initial 0.5 |

### 5.2 Type 2 — feedback (motor → host)

| Bits / bytes | Content |
| --- | --- |
| 28–24 | 2 |
| 23–22 | Mode. 0 reset, 1 calibration, 2 motor run |
| 21 | Uncalibrated |
| 20 | Hall / encoder fault |
| 19 | Magnetic encoder fault |
| 18 | Overtemperature |
| 17 | Overcurrent |
| 16 | Undervoltage |
| 15–8 | Motor id |
| 7–0 | Host id, 0xFD |
| Data 0–1 | Angle |
| Data 2–3 | Speed |
| Data 4–5 | Torque |
| Data 6–7 | Temperature in 0.1 °C |

### 5.3 Type 3 — enable

Type nibble 3. Bits 15–8 = 0xFD. Bits 7–0 = motor id. Data bytes 0. The motor answers with a type 2 frame.

### 5.4 Type 4 — stop

Same id layout as type 3 with type nibble 4. Data bytes 0 stops. Data byte 0 = 1 clears a latched motor fault and is sent only from the fault-clear path after the cause is gone.

### 5.5 Type 24 — active report

Type nibble 0x18. Bits 15–8 = 0xFD. Bits 7–0 = motor id. Data bytes `01 02 03 04 05 06` and F_CMD = 1, which selects active reporting at the manual’s default 10 ms interval.

### 5.6 Types that exist and are not used at runtime

| Type | Function | Why it is absent |
| --- | --- | --- |
| 0 | Read device id | Setup tool |
| 6 | Set mechanical zero | Motor Studio, before ROS. A zero command on a mounted head is a hazard |
| 7 | Change CAN id | One motor at a time, on the bench, with the other unplugged |
| 17, 18 | Read and write one parameter | Not required for the demo |
| 21 | Fault frame | Type 2 already carries the live fault bits the controller acts on |
| 22 | Store parameters | Would change the motor across power cycles |
| 23 | Change baud | The bus is 1 Mbps. A baud change breaks the CANable |
| Protocol switch | MIT or CANopen | Motors stay on the private protocol |

---

## 6. Power interfaces

| Name | Electrical | Notes |
| --- | --- | --- |
| Mains | 220 V, L1 and L2, PE | 2-pole 6 A MCB. PE to LRS-350-48 FG and to chassis |
| IF-PWR-MOT | 48 V, 7.3 A supply rating, 350 W | F1 10 A DC, then K1, then F3 5 A to M1 and F4 5 A to M2 |
| Coil | 48 V DC coil, contacts ≥ 60 VDC | F6 1 A, D1 1N5408 across the coil, NC e-stop in series, NO reset seals aux 13–14 |
| Bus clamp | C1 470 µF 100 V, D2 SMDJ58A | As drawn |
| IF-PWR-JET | 19 V barrel 5.5×2.5 from the kit adapter, 100–240 VAC in | Stays up when K1 opens. Jack rating on the carrier is 9–20 V. Do not feed this jack from the 48 V supply |
| IF-GND | CANable GND to the 48 V star | Single tie. No second bond |
| IF-ESTOP | 22 mm latching mushroom, NC | Does not carry motor current |

Each RobStride 00 is rated 5 N·m, peak 14 N·m, 48 V, 310 g. Software torque cap on the bus is 2.0 N·m until a written raise, and never above 5.0 N·m in Phase 1. The ICD still allows the protocol to express ±14 N·m, because that is the motor’s encoding, not the project’s cap.

---

## 7. 40-pin header (unused)

Carrier header J12, 2×20, 2.54 mm. All signals 3.3 V. Two I2C, two SPI, UART, I2S, GPIO, 5 V and 3.3 V pins. Phase 1 connects nothing. A later design that uses it shall:

- keep 5 V off every signal pin
- share ground with an external board only when that interface requires it
- add a transceiver before any CAN_TX / CAN_RX pin is treated as a bus
- re-check the pin table against the carrier revision on the bench

The pinout reference’s example (BNO086 on a Teensy 4.1, USB serial into the Jetson) is not an interface of this robot.

| Pin | Signal | Pin | Signal |
| --- | --- | --- | --- |
| 1 | 3.3 V | 2 | 5.0 V |
| 3 | I2C1_SDA | 4 | 5.0 V |
| 5 | I2C1_SCL | 6 | GND |
| 7 | GPIO09 | 8 | UART1_TXD |
| 9 | GND | 10 | UART1_RXD |
| 11 | UART1_RTS | 12 | I2S0_SCLK |
| 13 | SPI1_SCK | 14 | GND |
| 15 | GPIO12 | 16 | SPI1_CS1 |
| 17 | 3.3 V | 18 | SPI1_CS0 |
| 19 | SPI0_MOSI | 20 | GND |
| 21 | SPI0_MISO | 22 | SPI1_MISO |
| 23 | SPI0_SCK | 24 | SPI0_CS0 |
| 25 | GND | 26 | SPI0_CS1 |
| 27 | I2C0_SDA | 28 | I2C0_SCL |
| 29 | GPIO01 | 30 | GND |
| 31 | GPIO11 | 32 | GPIO07 |
| 33 | GPIO13 | 34 | GND |
| 35 | I2S0_FS | 36 | UART1_CTS |
| 37 | SPI1_MOSI | 38 | I2S0_DIN |
| 39 | GND | 40 | I2S0_DOUT |

---

## 8. ROS interface

Normative topic names, types, and owners are HR-SAD section 4.3. Message fields are HR-SDD section 5.4. Those two sections are the software side of this ICD. A rename is an ICD revision.

---

## 9. Arm bus and Phase 2

| When | Interface | Rule already fixed |
| --- | --- | --- |
| Phase 1 | Two OpenArm 2.0 arms and hands | CAN-FD, Damiao, 24 V. Not on the neck `can0` |
| Phase 2 | Thor in place of the Nano, plus torso and legs | Every Phase 1 interface moves onto the Thor with the same ROS topic names. The Nano is removed. A new ICD revision covers the leg bus and the walking e-stop |

---

## 10. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-25 | Host, MCU, drives |
| 0.2 | 2026-11-25 | Modular HAL, EtherCAT / CAN-FD |
| 0.3 | 2026-12-05 | Orin Nano USB map, 48 V chain, RobStride 00 CAN |
| 0.4 | 2026-12-06 | Head build sheet. Gemini 336, Mid-360 Ethernet, actuator codec not locked to the RobStride 00 |
| 0.5 | 2026-12-06 | Head test host is the Orin Nano Super. Whole-robot host is the Thor. OpenArm 2.0 CAN-FD added |
| 0.6 | 2026-12-06 | OpenArm is Phase 1. Phase 2 is the lower body. Neck codec is RobStride 01 only |
| 0.7 | 2026-12-06 | The arm CAN-FD interface is on the Thor in Phase 1. The neck stays on the Nano |
| 0.8 | 2026-12-30 | The arm CAN-FD interface is on the Nano in Phase 1. All interfaces move to the Thor in Phase 2 |
