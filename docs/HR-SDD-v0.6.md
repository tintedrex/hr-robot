# HR-SDD — Software Design Document

| Field | Value |
| --- | --- |
| Document ID | HR-SDD |
| Version | 0.6 |
| Status | Final |
| Date | 2026-12-30 |
| Standard | IEEE 1016 |
| Parent | HR-SAD v0.10, HR-SRS-SW v0.10 |
| Implements | Phase 1 head and neck. Later phases have no design elements yet |
| Google Doc | https://docs.google.com/document/d/1ahlLeIDijWOBI50csKtT4w68Tu0lALYfS4IA5Zu410w/edit |
| Classification | Internal engineering baseline |

---

## 1. Introduction

### 1.1 Purpose

This is the design of the Phase 1 software: the packages, the CAN codec, the state machine, the parameters, and the launch composition. An implementer should be able to write the nodes from this file and from HR-ICD without inventing ids or scale factors.

### 1.2 Stakeholders

Software (implements), head and neck lead (checks ids and the wiring), V&V (checks the design against HR-TEST-SW).

---

## 2. Design overview

The launch `head_bringup` starts six runtime pieces: the Orbbec node, `audio_dialog`, `person_tracker`, `neck_controller`, `safety_supervisor`, and `robot_state_publisher`. Parameters live in `hr_head_bringup/config/phase1.yaml`. CAN encoding lives in one module, `hr_neck/codec.py` (or the C++ equivalent with the same functions). No other package imports a SocketCAN socket.

![Where the design sits](images/phase1-architecture.png)

---

## 3. Viewpoint: composition

| Element | Kind | Responsibility |
| --- | --- | --- |
| DE-BRINGUP | launch | Starts the graph, sets the 25 W mode reminder, loads `phase1.yaml` |
| DE-CAMERA | upstream node | `ros2 launch orbbec_camera gemini_330_series.launch.py` with the parameters in section 6 |
| DE-AUDIO | node | Capture, limiter, utterance end, playback |
| DE-TRACK | node | Person present flag and angular error |
| DE-NECK | node | Codec, 100 Hz timer, `/joint_states` |
| DE-SAFE | node | Latch, arm, clear. Calls services on DE-NECK |
| DE-URDF | data | `neck_yaw_joint`, `neck_pitch_joint`, camera and speaker frames |
| DE-CODEC | library | The only place that builds 29-bit ids and 8-byte payloads |

---

## 4. Viewpoint: interaction

### 4.1 Services

| Service | Type | Server | Client |
| --- | --- | --- | --- |
| `/hr/neck/arm` | std_srvs/Trigger | DE-SAFE | operator |
| `/hr/neck/clear` | std_srvs/Trigger | DE-SAFE | operator |
| `/hr/neck/stop` | std_srvs/Trigger | DE-SAFE | operator |
| `/hr/neck/enable` | std_srvs/Trigger | DE-NECK | DE-SAFE only |
| `/hr/neck/halt` | std_srvs/Trigger | DE-NECK | DE-SAFE only |

DE-TRACK and DE-AUDIO are not clients of these services.

### 4.2 State machine inside DE-NECK

| State | Entry action | Steady behavior | Exit |
| --- | --- | --- | --- |
| IDLE | Open `can0`. Send type 24 (active report) to ids 1 and 2 | Read type 2. Publish state. No type 1 | `/hr/neck/enable` and SW-NCK-008 passes → send type 3 to both → ARMED |
| ARMED | Wait until both feedback modes are motor-run (value 2) | Still no motion command | Both modes are 2 and feedback age < 20 ms → RUN. Any fault → STOP_LATCH |
| RUN | Start the 10 ms timer | Type 1 at 100 Hz using the latest command, after limits | Fault, age > 50 ms, or `/hr/neck/halt` → type 4 to both → STOP_LATCH |
| STOP_LATCH | Type 4 already sent. Ignore setpoints | Publish the latch reason | `/hr/neck/enable` only after `/hr/neck/clear` and SW-NCK-008 → IDLE path |

DE-SAFE holds a software latch bit. `/hr/neck/clear` clears that bit only. It does not enable. `/hr/neck/arm` calls `/hr/neck/enable` only when the latch bit is clear. `/hr/neck/stop` calls `/hr/neck/halt` and sets the latch bit.

Undervoltage in the type 2 fault field means the contactor is open or the supply is down. DE-SAFE treats it as a latch even if the operator has not pressed stop.

---

## 5. Viewpoint: information and the codec

All multi-byte motor data fields are big-endian. The 29-bit id is packed as below. Scale a physical value into `uint16` with

`raw = round((value - v_min) / (v_max - v_min) * 65535)`

and clamp `raw` to 0…65535. The inverse is

`value = raw / 65535 * (v_max - v_min) + v_min`.

| Quantity | v_min | v_max |
| --- | --- | --- |
| Angle | −4π rad | +4π rad |
| Speed | −33 rad/s | +33 rad/s |
| Torque | −14 N·m | +14 N·m |
| Kp | 0 | 500 |
| Kd | 0 | 5 |
| Temperature | raw / 10 | °C, unsigned, from the feedback bytes |

### 5.1 Type 1, operation control, host → motor

| Field | Where |
| --- | --- |
| Communication type 1 | id bits 28–24 |
| Torque uint16 | id bits 23–8 |
| Motor id | id bits 7–0 |
| Angle uint16 | data bytes 0–1 |
| Speed uint16 | data bytes 2–3 |
| Kp uint16 | data bytes 4–5 |
| Kd uint16 | data bytes 6–7 |

Phase 1 speed setpoint is 0. Torque setpoint is 0 inside the position loop, then clamped by the bench cap before this packing. A requested torque above 14 N·m never reaches this function.

### 5.2 Type 2, feedback, motor → host

| Field | Where |
| --- | --- |
| Type 2 | id bits 28–24 |
| Mode | id bits 23–22. 0 reset, 1 calibration, 2 motor run |
| Faults | id bits 21–16. bit21 uncalibrated, bit20 Hall, bit19 magnetic encoder, bit18 overtemperature, bit17 overcurrent, bit16 undervoltage |
| Motor id | id bits 15–8 |
| Host id | id bits 7–0, expected 0xFD |
| Angle, speed, torque | data bytes 0–1, 2–3, 4–5, scales above |
| Temperature | data bytes 6–7, value × 10 °C |

### 5.3 Other types the design sends

| Type | Id | Data | When |
| --- | --- | --- | --- |
| 3 enable | bits 15–8 host 0xFD, bits 7–0 motor id | eight zeros | enable service |
| 4 stop | same id layout | eight zeros. Byte 0 = 1 only when the operator asks to clear a motor fault after the cause is gone | halt, and the fault-clear path |
| 24 active report | type 0x18, host in bits 15–8, motor in bits 7–0 | `01 02 03 04 05 06` then F_CMD = 1 | once, at IDLE entry |

Types 6 and 7 are not implemented in DE-CODEC’s public functions. A unit test imports the module and asserts those builders do not exist.

### 5.4 ROS messages

`hr_msgs/PersonTrack`

| Field | Type |
| --- | --- |
| header | std_msgs/Header |
| present | bool |
| yaw_error_rad | float32 |
| pitch_error_rad | float32 |

`hr_msgs/NeckCommand`

| Field | Type | Unit |
| --- | --- | --- |
| header | std_msgs/Header | |
| yaw | float64 | rad |
| pitch | float64 | rad |

`hr_msgs/NeckState`

| Field | Type |
| --- | --- |
| header | std_msgs/Header |
| name[2] | string, `neck_yaw_joint` then `neck_pitch_joint` |
| position[2], velocity[2], effort[2] | float32, rad, rad/s, N·m |
| temperature_c[2] | float32 |
| mode[2] | uint8 |
| fault_bits[2] | uint8, the six bits 16–21 shifted down |
| feedback_age_ms[2] | uint16 |

`hr_msgs/HeadFault`

| Field | Type |
| --- | --- |
| header | std_msgs/Header |
| code | uint32. bit0 timeout, bit1 motor fault, bit2 undervoltage, bit3 operator stop, bit4 refused enable |
| detail | string, ≤ 120 characters |

---

## 6. Viewpoint: resources and parameters

`phase1.yaml` initial contents:

| Key | Value |
| --- | --- |
| can_interface | can0 |
| bitrate | 1000000 |
| host_id | 253 |
| yaw_id | 1 |
| pitch_id | 2 |
| command_period_ms | 10 |
| feedback_timeout_ms | 50 |
| yaw_min_rad | -1.920 |
| yaw_max_rad | 1.920 |
| pitch_min_rad | -0.436 |
| pitch_max_rad | 0.628 |
| plate_nose_down_rad | 0.262 |
| torque_cap_nm | 1.0 |
| torque_peak_nm | 17 |
| actuator | robstride01 |
| kp | 20.0 |
| kd | 0.5 |
| color_fps | 30 |
| depth_fps | 30 |
| camera_hfov_deg | 90 |
| camera_vfov_deg | 65 |
| audio_peak | 0.40 |
| voice_on_s | 0.4 |
| voice_off_s | 0.3 |
| reply_wav | share/reply_phase1.wav |
| face_tolerance_rad | 0.087 |
| face_time_s | 2.0 |

The angle limits are the G1+ stops from the head build sheet. They are not initials waiting for a later sign-off.

Camera launch arguments: `enable_color:=true`, `enable_depth:=true`, `enable_sync:=true`, color and depth sizes and rates from the table, `usb_port` set to the A1 port from `list_devices_node`.

Bringup shell, before the launch, if the interface is down:

`sudo ip link set can0 up type can bitrate 1000000`

CAN FD is not enabled. A udev rule names the CANable by its USB port so `can0` is USB-A3 and not a second adapter left from Motor Studio. Motor Studio’s adapter shall be unplugged before this command.

USB port paths are recorded on the flashed kit with `lsusb -t` and written into the udev file. The design does not hard-code a sysfs path from a different carrier.

Power mode is set to the kit’s 25 W Super mode and the command used is written in the test log. The design does not guess an `nvpmodel` index.

---

## 7. Viewpoint: frames

| Frame | Parent | Notes |
| --- | --- | --- |
| `base_neck` | world, fixed on the stand | Origin at the yaw axis |
| `neck_yaw_link` | `base_neck` | Joint `neck_yaw_joint`, axis Z |
| `neck_pitch_link` | `neck_yaw_link` | Joint `neck_pitch_joint`, axis Y |
| `sensor_plate` | `neck_pitch_link` | Fixed 15° nose-down. One extrinsic for both sensors |
| `lidar_link` | `sensor_plate` | Mid-360. Assembly envelope 72.7 × 61.4 × 66.8 mm |
| `camera_link` | `sensor_plate` | Gemini 336. Not the Astra 2 STEP stand-in |
| `mic_left`, `mic_right` | shell | Ear pair, soft pad, not on the plate |

Joint axis signs are confirmed on the stand: positive yaw turns to the robot’s left, positive pitch nods up. If a motor is reversed, the design flips a sign parameter `yaw_sign` / `pitch_sign` (±1). The default is +1. The CAN id is not swapped to fix a sign.

---

## 8. Viewpoint: person tracker and audio

DE-TRACK subscribes to color and depth. It publishes `/hr/person` at 15 Hz. Angular error is the pixel offset of the detection centre converted by 90° horizontal and 65° vertical. Depth confirms the detection is between 0.26 m and 3 m. Outside that band, `present` is false.

The detector implementation is one GPU model that fits in 8 GB beside the camera node. The design does not name a weight file. The test is SW-TRK-001, not a named network.

DE-AUDIO reads both capture devices, applies the 0.40 peak limiter on playback, and plays `reply_phase1.wav` on both speakers when the utterance rule fires. A DOA value, if the device offers one, is published and not used to steer the neck in Phase 1. The neck follows the camera.

---

## 9. Design constraints

| Constraint | Source |
| --- | --- |
| 3.3 V only, and no connection, on the 40-pin header | Jetson pinout reference, SYS-CMP-004 |
| Do not add a ground between Jetson 0 V and 48 V return | SYS-PWR-004 |
| Do not send type 6 or type 7 | SW-NCK-009 |
| Private protocol remains selected | RS00 manual. MIT and CANopen are not this design |
| Speaker digital peak ≤ 0.40 until a measurement supersedes it | SW-AUD-002 |

---

## 10. Requirement trace

| Element | Requirements |
| --- | --- |
| DE-CAMERA, section 6 color and depth | SW-CAM-001 … 003 |
| DE-AUDIO | SW-AUD-001 … 003 |
| DE-CODEC, section 5 | SW-NCK-001 … 006, SW-NCK-009 |
| State machine | SW-NCK-007, SW-NCK-008, SW-SAF-002 |
| DE-TRACK | SW-TRK-001 … 003 |
| Services | SW-SAF-002, SW-LOG-001 |

---

## 11. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-12-05 | First design. Orin Nano, RobStride 00, Gemini 336L |
| 0.2 | 2026-12-06 | Head build sheet. Gemini 336, Mid-360, 15° plate, G1+ stops |
| 0.3 | 2026-12-06 | Head parameters run on the Orin Nano Super. OpenArm 2.0 is the arm and hand |
| 0.4 | 2026-12-06 | Neck parameter is RobStride 01 only. OpenArm bring-up is Phase 1 |
| 0.5 | 2026-12-06 | OpenArm bring-up is specified on the Thor. Head parameters stay on the Nano |
| 0.6 | 2026-12-30 | OpenArm bring-up is on the Nano in Phase 1 and moves to the Thor in Phase 2 |
