# HR-SRS-SW — Software Requirements Specification

| Field | Value |
| --- | --- |
| Document ID | HR-SRS-SW |
| Version | 1.0 |
| Status | Baseline |
| Date | 2026-11-29 |
| Standard | ISO/IEC/IEEE 29148 |
| System | Modular Autonomous Humanoid Robot (HR) |
| Parent | HR-SRS-SYS v0.1 (Hussain Ahmad, 24 Nov 2026) |
| Architecture | HR-SAD v1.0 |
| Related | HR-ICD v0.2, HR-TEST-SW v0.2, HR-SAFE v0.2 |
| Classification | Internal engineering baseline |

v0.1 and v0.2 remain in the repo as history. This baseline is the requirement set that HR-SAD v1.0 implements. Counts: **37 Must**, **7 Should**, 44 requirements.

---

## 1. Purpose and scope

### 1.1 Purpose

This SRS states the verifiable software requirements for the HR platform. Each requirement has an identifier, a level, a priority, a phase, a parent theme from the system specification, a verification method, a shall or should statement, the data it binds, and a pass/fail test.

### 1.2 What the software must cover

| SyRS theme | Requirement in this SRS |
| --- | --- |
| Modular, compatible modules | HAL, identity, joint index, one adapter boundary |
| ROS 2, ros2_control, URDF | Humble, controller manager, assembled description |
| EtherCAT / CAN-FD | Adapters, 1 ms class cycle, documented scaling |
| Full-size biped, walk, payload | Phase-0 stance with numeric limits. Phase-1 walk and MoveIt |
| Supplier safety hooks | STO, fault bits, watchdog, latch |
| Central computer and distributed controllers | Jetson host and Teensy 4.x real-time peer |

### 1.3 Phases

| Phase | Software | Priority in this baseline |
| --- | --- | --- |
| 0 | HAL, schema-1 link, upright balance, SafeStop, logging | Must, unless a row says Should |
| 1 | Walk through `/cmd_vel` and `hr_gait`, MoveIt 2 arms | Should, until the limb for that function is integrated |
| 2 | Task execution with a logged goal and a logged result | Should |

### 1.4 Scope

**In:** ROS 2 Humble on the Jetson, the Teensy 4.x real-time software, module adapters, the USB schema-1 link, safety and logging.

**Out:** Mechanical CAD, connector pinouts, supplier contracts, formal certification dossiers, training of foundation models.

![Context used by these requirements](images/hr-sad-architecture.png)

---

## 2. References

| ID | Reference |
| --- | --- |
| REF-001 | ISO/IEC/IEEE 29148 |
| REF-002 | HR-SRS-SYS v0.1 |
| REF-003 | HR-SAD v1.0 |
| REF-004 | HR-ICD v0.2, HR-TEST-SW v0.2, HR-SAFE v0.2 |
| REF-005 | ROS 2 Humble, ros2_control, MoveIt 2, Nav2 |

Parent tags until the system specification assigns formal SYS IDs:

| Tag | Theme |
| --- | --- |
| SYS-MOD | Modularity, section 2 of the system spec |
| SYS-PARAM | Size, mass, DOF, speed, section 4 |
| SYS-SUP | Supplier software and safety information, section 6 |
| SYS-SW | Communication and software standards, section 7 |
| SYS-SEQ | Development sequence, section 8 |
| SYS-ARM | Arm subsystem, section 9 |

---

## 3. Definitions

| Term | Meaning |
| --- | --- |
| Host | Jetson running ROS 2 Humble |
| RT | Teensy 4.x real-time peer. A COTS module master may share this role only under SW-TIM-001 |
| Module | Replaceable arm, hand, leg, head, or torso assembly |
| HAL | Capability interface in front of vendor protocols |
| Schema 1 | The USB packet in section 5.3. `schema_version` = 1 |
| Shall / Must | Binding |
| Should | Binding when the phase is scheduled. Tracked, and waived only in writing |

### 3.1 Mode enum

| Value | Name | Required meaning |
| --- | --- | --- |
| 0 | UNKNOWN | No accepted mode yet |
| 1 | SIT | Supported pose. Balance loop idle |
| 2 | STAND | Upright balance active |
| 3 | TRANSITION | Sit/Stand script. Free balance references are held |
| 4 | FALL_DETECTED | Torso past the fall threshold |
| 5 | SAFE_STOP | Latched stop. Motion waits for FAULT_CLEAR |
| 6 | FAULT | Latched fault other than fall |
| 7–255 | illegal | Rejected. SCHEMA_REJECT is set. Motion is unchanged |

### 3.2 Fault bits (`raw_code`)

| Bit | Name | Set when |
| --- | --- | --- |
| 0 | FALL_DETECTED | Absolute pitch or roll > 0.436 rad (25°) while mode is STAND |
| 1 | SENSOR_INVALID | IMU `valid` = 0 for more than 10 RT cycles |
| 2 | WATCHDOG_TRIP | Host heartbeat gap > 100 ms |
| 3 | E_STOP | Operator E-stop input asserted |
| 4 | JOINT_FEEDBACK_STALE | A joint sample older than 5 ms |
| 5 | DRIVE_COMM_FAULT | Bus command gap > 5 ms, or one missed EtherCAT cycle, or 3 bad CRCs in a row from the host |
| 6 | SCHEMA_REJECT | `schema_version` ≠ 1, or `msg_type` outside 1–10 |
| 7 | LIMIT_CLAMP | A command was saturated at a torque cap or a reference limit |
| 8 | STALE_REFERENCE | Balance reference age > 100 ms |
| 9 | STO_ASSERTED | A disable has been sent to a drive |
| 10–31 | reserved | Writers shall send 0 |

Bits 0, 1, 2, 3, 5, 8, and 9 latch. Bit 4 and bit 7 may clear when the condition clears. Bit 6 stays until the next accepted schema-1 packet and a log line has been written.

### 3.3 Units and frames

| Item | Rule |
| --- | --- |
| Length | metre |
| Angle | radian. Roll about X, pitch about Y, yaw about Z |
| Time on ROS topics | `builtin_interfaces/Time` in the host clock |
| Time on the wire | `uint32` microseconds, sender monotonic, wraps at 2^32 |
| Axes | +X robot right, +Y forward, +Z up |
| Endianness | little-endian |
| Wire floats | IEEE-754 binary32 |
| ROS wide floats | float64 on BalanceReference. The port component converts to float32 |

---

## 4. Product constraints

| Item | Required envelope |
| --- | --- |
| Height | 1.60 m to 1.75 m |
| Mass | ≤ 75 kg. Preferred band 50 kg to 70 kg |
| Arms | 7 DOF each |
| Legs | 6 DOF each |
| Hands | 12 to 22 DOF each |
| Head | up to 3 DOF (yaw, pitch, roll) |
| Torso | up to 3 DOF, unused until the torso design assigns them |
| Walk, Phase-1 | ≥ 1.0 m/s forward on level ground. Command clamp 1.5 m/s |
| Host | Jetson, Ubuntu, ROS 2 Humble |
| RT | Teensy 4.x on USB CDC, default device `/dev/ttyACM0` |
| Drive bus | EtherCAT preferred. CAN-FD allowed after a written review stored in the module profile |

---

## 5. Normative interface data

These tables are requirements. An implementation that renames a topic, reorders a joint id, or moves a packet field fails the matching SW-COM item.

### 5.1 Topics

| Topic | Type | Rate while linked | QoS | Producer | Consumer |
| --- | --- | --- | --- | --- | --- |
| `/hr/balance/reference` | hr_msgs/BalanceReference | 50 Hz in STAND | reliable, depth 10 | `balance_outer`, or `hr_gait` in Phase-1 | Teensy port component |
| `/hr/balance/mode` | hr_msgs/BalanceMode | 50 Hz in STAND | reliable, depth 10 | `balance_outer` or operator | Teensy port component |
| `/hr/balance/status` | hr_msgs/BalanceStatus | 100 Hz | best effort, depth 10 | Teensy port component | logs, `hr_gait` |
| `/hr/faults` | hr_msgs/FaultStatus | on change and 10 Hz | reliable, depth 10 | Teensy port component | logs, operator |
| `/hr/teensy/heartbeat` | std_msgs/Header | 20 Hz | best effort, depth 1 | Teensy port component | host log |
| `/joint_states` | sensor_msgs/JointState | 100 Hz | best effort, depth 5 | `joint_state_broadcaster` | robot_state_publisher, MoveIt, logs |
| `/joint_trajectory_controller/joint_trajectory` | trajectory_msgs/JointTrajectory | on command | reliable, depth 10 | MoveIt or teleop | `joint_trajectory_controller` |
| `/cmd_vel` | geometry_msgs/Twist | up to 20 Hz | reliable, depth 1 | Nav2 | `hr_gait` only |
| `/tf`, `/tf_static` | tf2 | with joint state | — | `robot_state_publisher` | all |

### 5.2 ROS fields

**BalanceReference** (host → RT)

| Field | Type | Unit | Stance default | Accepted range |
| --- | --- | --- | --- | --- |
| stamp | Time | host clock | now | age ≤ 100 ms, else SW-TIM-004 |
| com_target_m.x | float64 | m | 0 | ±0.15 |
| com_target_m.y | float64 | m | 0 | ±0.10 |
| com_target_m.z | float64 | m | 0.90 | 0.40 to 1.20 |
| torso_rpy_rad.x | float64 | rad | 0 | clamp ±0.15 |
| torso_rpy_rad.y | float64 | rad | 0 | clamp ±0.15 |
| torso_rpy_rad.z | float64 | rad | 0 | ±0.50 |
| yaw_rate_cmd_rad_s | float64 | rad/s | 0 | ±0.5 in Phase-0. ±1.0 in Phase-1 |
| mode | uint8 | section 3.1 | 2 (STAND) | 0–6 |

**BalanceMode:** `mode` uint8, `stamp` Time.

**BalanceStatus** (RT → host)

| Field | Type | Unit | Rule |
| --- | --- | --- | --- |
| stamp | Time | host clock at decode | — |
| mode | uint8 | section 3.1 | mode after RT arbitration |
| torso_pitch_rad | float32 | rad | measured |
| torso_roll_rad | float32 | rad | measured |
| healthy | bool | — | true only when mode is 1, 2, or 3 and latch bits 0, 1, 2, 3, 5, 8, 9 are clear |

**FaultStatus:** the bool fields match bits 0–5. `raw_code` is the uint32 of section 3.2. `detail` is UTF-8, 0–64 bytes.

### 5.3 USB packet, schema 1

| Item | Value |
| --- | --- |
| Port owner | one component, `hr_teensy_hardware` |
| Device | `/dev/ttyACM0`, parameter `port` |
| Magic | uint16 `0x4852` at offset 0 |
| schema_version | uint16 `1` at offset 2 |
| Header size | 14 bytes: magic, schema, msg_type uint8, flags uint8, seq uint16, stamp_us uint32, payload_len uint16 |
| CRC | uint16 after the payload. CRC-16/CCITT-FALSE, poly 0x1021, init 0xFFFF, no reflection, xor-out 0. Covers the 14 header bytes and the payload |
| Max packet | 1024 bytes including header and CRC |
| Bad CRC | packet dropped. Three in a row sets bit 5 |

| msg_type | Name | Direction | Payload |
| --- | --- | --- | --- |
| 1 | HEARTBEAT | both | 0 bytes |
| 2 | BALANCE_MODE | host → RT | 1 byte: mode |
| 3 | BALANCE_REFERENCE | host → RT | 32 bytes: 7×float32 (com xyz, rpy, yaw rate), uint8 mode, uint8 0, uint16 0 |
| 4 | JOINT_COMMAND | host → RT | uint8 count N (0–40), then N × (uint8 joint_id, uint8 control_mode, float32 setpoint, float32 torque_limit) |
| 5 | JOINT_STATE | RT → host | uint8 count N (1–40), then N × (uint8 joint_id, float32 position rad, float32 velocity rad/s, float32 effort N·m) |
| 6 | IMU_ATTITUDE | RT → host | float32 roll, pitch, yaw, uint8 valid, uint8 sensor_id, uint16 0, uint32 age_us. sensor_id 0 is the torso IMU |
| 7 | FAULT_STATUS | RT → host | uint32 raw_code, uint8 detail_len, char[detail_len] |
| 8 | BALANCE_STATUS | RT → host | uint8 mode, float32 pitch, float32 roll |
| 9 | FAULT_CLEAR | host → RT | uint32 bits_to_clear |
| 10 | MODULE_IDENTITY | RT → host | slot, bus_type, profile schema, capability_bits, then length-prefixed strings (0–32) for manufacturer, model, hw_revision, fw_version |

`control_mode`: 0 position (rad), 1 velocity (rad/s), 2 effort (N·m).

`bus_type`: 1 EtherCAT, 2 CAN-FD, 3 other.

`capability_bits`: bit0 torque mode, bit1 STO, bit2 brakes, bit3 ros2_control, bit4 effort feedback.

Host transmit rates: heartbeat 20 Hz, mode and balance reference 50 Hz, joint command up to 100 Hz. RT transmit rates: joint state, IMU, balance status, and faults at 100 Hz. Heartbeat echo 20 Hz.

### 5.4 Joint index

| Ids | Group | URDF name | Order |
| --- | --- | --- | --- |
| 0–6 | left arm | `left_arm_joint1` … `7` | shoulder pitch, shoulder roll, shoulder yaw, elbow, wrist roll, wrist pitch, wrist yaw |
| 7–13 | right arm | `right_arm_joint1` … `7` | same order |
| 14–19 | left leg | `left_leg_joint1` … `6` | hip yaw, hip roll, hip pitch, knee, ankle pitch, ankle roll |
| 20–25 | right leg | `right_leg_joint1` … `6` | same order |
| 26–47 | left hand | `left_hand_joint1` … `22` | supplier channel order inside this range. Unused trailing ids are omitted |
| 48–69 | right hand | `right_hand_joint1` … `22` | same rule |
| 70–72 | head | `head_joint1` … `3` | yaw, pitch, roll |
| 73–75 | torso | `torso_joint1` … `3` | yaw, pitch, roll |
| 76–79 | reserved | — | shall not be assigned in schema 1 |

ros2_control state and command interfaces on every present joint: `position` (rad), `velocity` (rad/s), `effort` (N·m).

Software torque caps until a module profile sets a lower cap:

| Group | Cap per joint |
| --- | --- |
| Leg | 80 N·m |
| Torso | 40 N·m |
| Arm | 20 N·m |
| Head | 2 N·m |
| Hand | 1 N·m |

A profile may raise a cap only with a written line in that profile.

### 5.5 Frames

| Frame | Parent | Required use |
| --- | --- | --- |
| `base_link` | fixed while standing | mid-feet, Z up, Y forward |
| `torso` | `base_link` | balance attitude |
| `imu_link` | `torso` | torso IMU |
| `left_foot`, `right_foot` | leg chain | stance contacts |
| `left_arm_link7`, `right_arm_link7` | arm chain | MoveIt tool frames |

### 5.6 Timing numbers

| Path | Pass value |
| --- | --- |
| RT balance loop in STAND | 1.0 ms ± 0.1 ms. A COTS master may run at its documented cycle, and shall not run slower than 2 ms without a written waiver |
| EtherCAT command period for stance joints | 1.0 ms ± 0.1 ms |
| Host reference → RT apply | ≤ 20 ms at the 95th percentile |
| Stale reference | age > 100 ms: hold ≤ 200 ms, then SAFE_STOP |
| Heartbeat | period 50 ms. Gap > 100 ms → SAFE_STOP |
| Telemetry | ≥ 100 Hz for joints, attitude, mode, and faults |
| E-stop software path | ≤ 20 ms to SAFE_STOP |
| STO / disable | torque-producing output off ≤ 20 ms when the module has STO. Otherwise the supplier bound in the profile. A bound > 20 ms needs a waiver |
| Fall detect | bit 0 within 100 ms of crossing ±25° |
| Fall to torque reduction | within 50 ms of bit 0 |
| Undisturbed stance | 60 s, pitch and roll inside ±0.087 rad (±5°) for ≥ 95% of samples |
| Disturbance | 20 N·s push, back inside ±5° within 3.0 s, in ≥ 8 of 10 trials |

---

## 6. Specific requirements

Each row is binding for its phase and priority. "Data" points at section 5.

### 6.1 Modularity — SW-MOD

#### SW-MOD-001

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD |
| Verification | Inspection |
| Statement | High-level nodes shall command capabilities through the topics in section 5.1. Vendor EtherCAT, CAN-FD, and serial codecs shall live in the adapter or in `hr_teensy_hardware`. |
| Data | Section 5.1 |
| Test | Inspect node source. A search of MoveIt, Nav2, and `balance_outer` shows no bus socket and no open of `/dev/ttyACM0`. |

#### SW-MOD-002

| Attribute | Value |
| --- | --- |
| Level | Adapter |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD |
| Verification | Demonstration |
| Statement | Replacing a compatible module shall be limited to adapter configuration, calibration, URDF fragment, and the module profile. `balance_outer`, MoveIt config group names, and `/hr/balance/reference` shall stay unchanged. |
| Data | Joint ids in section 5.4 stay fixed across the swap |
| Test | Run the same stance script against adapter A and adapter B. The script file hash matches. |

#### SW-MOD-003

| Attribute | Value |
| --- | --- |
| Level | Adapter |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD |
| Verification | Test |
| Statement | Each connected module shall be reported with msg_type 10 fields: manufacturer, model, hw_revision, fw_version, bus_type, and capability_bits. |
| Data | Section 5.3, MODULE_IDENTITY |
| Test | Connect a stub. Decode one identity packet. All strings non-empty for a real module. The stub may use the string `stub`. |

#### SW-MOD-004

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | The host shall run ROS 2 Humble. Phase-0 nodes `balance_outer`, `controller_manager`, `joint_state_broadcaster`, `hr_teensy_hardware`, and `robot_state_publisher` shall be discoverable after `hr_bringup`. |
| Data | Section 6 of HR-SAD v1.0 |
| Test | `ros2 node list` contains those five names. |

#### SW-MOD-005

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Demonstration |
| Statement | Joint commands and joint state shall pass through ros2_control. Command interfaces are position, velocity, and effort, one command mode active per joint. |
| Data | Section 5.4 interfaces. control_mode 0, 1, or 2 |
| Test | Load the stub system plugin. Command joint 14 by 0.1 rad. `/joint_states` reports the new position within 100 ms. |

#### SW-MOD-006

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Inspection |
| Statement | `hr_description` shall publish a URDF/Xacro whose joint names and parent frames match sections 5.4 and 5.5 for every joint fitted on that build. |
| Data | Sections 5.4 and 5.5 |
| Test | `check_urdf` exits 0. Every fitted joint name is in the URDF. |

#### SW-MOD-007

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD |
| Verification | Inspection |
| Statement | Software shall use the joint_id map in section 5.4. Ids 76–79 shall not appear in a schema-1 packet. |
| Data | Section 5.4 |
| Test | Decode a 10 s capture. Every joint_id is inside 0–75, and the URDF name for that id matches the table. |

#### SW-MOD-008

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | Exactly one process shall open the Teensy serial device. The process is the `hr_teensy_hardware` plugin. |
| Data | Device `/dev/ttyACM0`, parameter `port` |
| Test | With the plugin active, a second open of the same device fails. |

### 6.2 Balance — SW-BAL

#### SW-BAL-001

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | From mode STAND and zero commanded base velocity, on level ground, the software shall keep the robot upright for ≥ 60 s. A harness is allowed when the test log says so. |
| Data | Mode 2. com target at the stance default in section 5.2 |
| Test | Timer ≥ 60 s. Mode stays STAND. Bits 0 and 5 stay clear. No knee-buckle note in the log. |

#### SW-BAL-002

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | While mode is STAND, the host shall publish `/hr/balance/reference` and `/hr/balance/mode` at ≥ 50 Hz. |
| Data | Section 5.1. Period target 20 ms |
| Test | `ros2 topic hz` over ≥ 30 s. Average ≥ 50 Hz. No gap > 40 ms. |

#### SW-BAL-003

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | During undisturbed STAND, measured torso pitch and roll shall stay within ±0.087 rad of the commanded upright reference for ≥ 95% of samples over 60 s. |
| Data | BalanceStatus pitch and roll. Threshold 0.087 rad |
| Test | Log `/hr/balance/status` for 60 s. Compute the in-limit fraction. |

#### SW-BAL-004

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | After a documented 20 N·s disturbance, pitch and roll shall return inside the SW-BAL-003 band within 3.0 s, with bit 0 clear, in at least 8 of 10 trials. |
| Data | 20 N·s. 3.0 s. 8/10 |
| Test | Ten recorded pushes. Count recoveries. |

#### SW-BAL-005

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | When absolute torso pitch or roll exceeds 0.436 rad in STAND, the RT software shall set bit 0 and mode FALL_DETECTED within 100 ms. |
| Data | 0.436 rad. 100 ms. Mode 4 |
| Test | IMU injection or fixture tilt. Stamp of the threshold cross to stamp of bit 0 ≤ 100 ms. |

#### SW-BAL-006

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Demonstration |
| Statement | Within 50 ms of bit 0, the software shall enter SAFE_STOP, drop locomotion intent to zero, and reduce torque demand to the hold or off state required by the active profile. |
| Data | 50 ms. Mode 5 |
| Test | Harnessed fall. Measure bit 0 stamp to effort collapse. |

#### SW-BAL-007

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Demonstration |
| Statement | A Sit command and a Stand command shall pass through mode TRANSITION. During TRANSITION the RT software shall apply the scripted reference and shall hold operator free-balance offsets. |
| Data | Modes 1, 3, 2 |
| Test | Command SIT then STAND. Log shows 1→3→2 and 2→3→1. Bit 0 stays clear. |

#### SW-BAL-008

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | The RT software shall clamp BalanceReference fields to the accepted ranges in section 5.2 and set bit 7 on any saturation. |
| Data | Section 5.2 ranges |
| Test | Publish com_target_m.x = 1.0 m. Packet apply shows 0.15 m. `/hr/faults` bit 7 is set. |

### 6.3 Timing — SW-TIM

#### SW-TIM-001

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | While STAND is active, the Teensy balance loop shall run at 1.0 ms ± 0.1 ms. A COTS master that replaces the Teensy for a limb shall run at the cycle written in its profile, and that cycle shall be ≤ 2 ms unless a waiver is filed. |
| Data | 1.0 ms ± 0.1 ms. Floor 2 ms |
| Test | GPIO or loop timestamp histogram over ≥ 10 s. Mean inside 0.9–1.1 ms. |

#### SW-TIM-002

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | The interval from the host stamp on `/hr/balance/reference` to the Teensy apply of that `seq` shall be ≤ 20 ms at the 95th percentile under the nominal bringup load. |
| Data | 20 ms, p95 |
| Test | 60 s probe. Report p95. |

#### SW-TIM-003

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | Stance-critical joints (ids 14–25) shall receive command updates at the bus cycle. EtherCAT shall be 1.0 ms ± 0.1 ms. A CAN-FD limb shall meet the cycle written in its profile. |
| Data | Ids 14–25. 1.0 ms ± 0.1 ms |
| Test | Bus capture over ≥ 10 s. |

#### SW-TIM-004

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | When the newest balance reference is older than 100 ms, the RT software shall hold the last in-range command for at most 200 ms and then enter SAFE_STOP with bit 8 set. |
| Data | 100 ms stale. 200 ms hold. Bit 8. Mode 5 |
| Test | Pause the publisher. Measure hold, then mode 5. |

### 6.4 Interfaces — SW-COM

#### SW-COM-001

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD, SYS-SW |
| Verification | Inspection |
| Statement | Host and RT software shall implement section 5 as schema 1: SI units, the mode enum, the fault bits, and the message types 1–10. |
| Data | Section 5 |
| Test | Compare the codec header to section 5.3 field by field. |

#### SW-COM-002

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-MOD |
| Verification | Test |
| Statement | A packet with `schema_version` other than 1, or with `msg_type` outside 1–10, shall be ignored for motion. The host shall set bit 6 and write a log line. |
| Data | schema_version = 1. Bit 6 |
| Test | Inject schema 99. Joint command unchanged. Log contains SCHEMA_REJECT. |

#### SW-COM-003

| Attribute | Value |
| --- | --- |
| Level | Adapter |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Inspection |
| Statement | Each EtherCAT or CAN-FD adapter shall document endianness, scale from wire units to rad and N·m, cycle time, and joint_id assignment in a module profile. |
| Data | bus_type 1 or 2. Section 5.4 ids |
| Test | Profile file contains those four items before the adapter is enabled for STAND. |

#### SW-COM-004

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | While the link is up, the RT software shall send joint state, IMU attitude, balance status, and fault status at ≥ 100 Hz. |
| Data | msg_types 5, 6, 8, 7. 100 Hz |
| Test | Capture ≥ 30 s. Each type averages ≥ 100 Hz. |

#### SW-COM-005

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | Every packet shall start with magic 0x4852, use little-endian fields, and end with the CRC in section 5.3. A failed CRC shall drop that packet. |
| Data | Magic 0x4852. CRC-16/CCITT-FALSE |
| Test | Flip one payload byte on the wire. The receiver does not apply it. The next good packet is applied. |

#### SW-COM-006

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Test |
| Statement | The host shall expose the topic names, types, and QoS in section 5.1. |
| Data | Section 5.1 |
| Test | `ros2 topic info -v` for each Phase-0 topic matches the table. |

### 6.5 Estimation — SW-EST

#### SW-EST-001

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | Each 1 ms balance cycle shall update torso roll and pitch from the IMU sample and from joint feedback that is still fresh under SW-EST-003. |
| Data | IMU msg_type 6. Joint ids 14–25 |
| Test | Tilt fixture of 10°. Reported pitch moves with the fixture on the same cycle budget. Update rate = loop rate. |

#### SW-EST-002

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | If IMU `valid` stays 0 for more than 10 RT cycles, the RT software shall set bit 1 and enter SAFE_STOP. |
| Data | 10 cycles. Bit 1. sensor_id 0 |
| Test | Force valid = 0. Trip on cycle 11. Mode becomes 5. |

#### SW-EST-003

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | Joint feedback older than 5 ms shall set bit 4 for that condition and shall be excluded from balance torque for that joint. |
| Data | 5 ms. Bit 4 |
| Test | Drop joint 16 for 20 ms. Torque command for joint 16 holds. Bit 4 sets. Fresh joints still update. |

### 6.6 Safety — SW-SAF

#### SW-SAF-001

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | The RT watchdog shall receive a host heartbeat at least every 50 ms. A gap greater than 100 ms shall set bit 2 and enter SAFE_STOP. |
| Data | msg_type 1. 50 ms. 100 ms. Bit 2 |
| Test | Stop heartbeats. Trip time from the last good heartbeat is between 100 ms and 150 ms. |

#### SW-SAF-002

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | The RT software shall saturate each joint at the active torque cap and set bit 7. Default caps are section 5.4. A module profile may replace a cap only as section 5.4 allows. |
| Data | 80, 40, 20, 2, 1 N·m |
| Test | Command 200 N·m on a leg joint. Applied command ≤ 80 N·m. Bit 7 sets. |

#### SW-SAF-003

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Demonstration |
| Statement | SAFE_STOP shall zero twist handling and balance-offset intent, keep the torque caps in force, and remain latched until FAULT_CLEAR (msg_type 9) after the cause is gone. |
| Data | Mode 5. msg_type 9 |
| Test | Enter SAFE_STOP from heartbeat loss, from stale reference, and from E-stop. Each stays latched until a legal clear. |

#### SW-SAF-004

| Attribute | Value |
| --- | --- |
| Level | Adapter |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | On disable, a module that sets capability bit 1 (STO) shall remove torque-producing output within 20 ms. A module without STO shall meet the supplier time written in its profile. A time above 20 ms requires a waiver. |
| Data | 20 ms. Bit 9 set when the disable is sent |
| Test | Assert disable during a held torque. Measure effort collapse. |

#### SW-SAF-005

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Demonstration |
| Statement | The operator E-stop input shall be visible in software within 20 ms and shall produce SAFE_STOP and torque removal. |
| Data | Bit 3. 20 ms. Mode 5 |
| Test | Press E-stop during STAND. Bit 3 stamp minus press stamp ≤ 20 ms. |

#### SW-SAF-006

| Attribute | Value |
| --- | --- |
| Level | RT |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | Latched bits 0, 1, 2, 3, 5, 8, and 9 shall stay set until a FAULT_CLEAR packet names those bits and the live condition is false. E-stop also requires the hardware line released. The RT software shall ignore a clear that arrives while the condition is still true. |
| Data | msg_type 9. Latch set in section 3.2 |
| Test | Send FAULT_CLEAR during a held E-stop. Bit 3 remains. Release E-stop, send clear, bit 3 clears, mode becomes SIT. |

#### SW-SAF-007

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Inspection |
| Statement | Fault reporting shall use the bit numbers in section 3.2 on `raw_code` and on the bool fields of FaultStatus. |
| Data | Section 3.2 |
| Test | Set each bit on a stub. The matching ROS bool matches. Reserved bits read back as 0. |

### 6.7 Logging — SW-LOG

#### SW-LOG-001

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Must |
| Phase | 0 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | The host shall log every mode change and every rising edge of bits 0, 1, 2, and 3 with the ROS stamp and the packet `seq`. |
| Data | Modes in section 3.1. Bits 0–3 |
| Test | Induce each event once. The log has one line each, stamp ordered, seq present. |

#### SW-LOG-002

| Attribute | Value |
| --- | --- |
| Level | System |
| Priority | Should |
| Phase | 0 |
| Parent | SYS-SW |
| Verification | Demonstration |
| Statement | The host should keep a ring of the last 30 s of `/hr/balance/reference`, `/hr/balance/status`, `/joint_states`, and `/hr/faults`, and write that ring to disk when SAFE_STOP is entered. |
| Data | 30 s. Four topics |
| Test | Trigger SAFE_STOP. The dump duration is ≥ 30 s or the whole run if the run was shorter. |

### 6.8 Phase-1 mobility and manipulation — SW-MOB / SW-MAN

#### SW-MOB-001

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 1 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | Once both leg groups are in the URDF, `hr_gait` should accept `/cmd_vel` and publish `/hr/balance/reference` at 50 Hz toward a forward speed of ≥ 1.0 m/s on level ground. |
| Data | linear.x clamp ±1.5 m/s. angular.z clamp ±1.0 rad/s. linear.y clamp ±0.3 m/s |
| Test | Command 1.0 m/s for a measured course. Average speed ≥ 1.0 m/s. Bit 0 stays clear. |

#### SW-MOB-002

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 1 |
| Parent | SYS-SUP |
| Verification | Test |
| Statement | `/cmd_vel` should have one subscriber that affects motion: `hr_gait`. On bit 0, bit 2, or bit 3, `hr_gait` should publish mode SAFE_STOP and zero twist handling. |
| Data | Topic `/cmd_vel`. Bits 0, 2, 3 |
| Test | `ros2 topic info` shows `hr_gait` as the motion consumer. Inject bit 0. Reference mode becomes 5. |

#### SW-MAN-001

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 1 |
| Parent | SYS-ARM, SYS-SW |
| Verification | Demonstration |
| Statement | `move_group` should plan and execute arm trajectories against the URDF through `follow_joint_trajectory` on `joint_trajectory_controller`. |
| Data | Groups `left_arm` ids 0–6 and `right_arm` ids 7–13 |
| Test | Plan a collision-free move of joint 3 by 0.5 rad and execute it on the stub or the real arm. |

#### SW-MAN-002

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 1 |
| Parent | SYS-PARAM |
| Verification | Test |
| Statement | Manipulation software should reject a trajectory that exceeds the active torque cap or the reach box in the arm module profile. |
| Data | Arm cap 20 N·m unless the profile sets a lower cap |
| Test | Submit an out-of-limit goal. The action result is rejected. No JOINT_COMMAND exceeds the cap. |

#### SW-MAN-003

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 1 |
| Parent | SYS-ARM |
| Verification | Inspection |
| Statement | MoveIt planning groups should be `left_arm` and `right_arm` with the joint order in section 5.4. Hand joints should join those groups only after a hand profile names their ids. |
| Data | Ids 0–13, and 26–69 when a hand is fitted |
| Test | MoveIt group dump matches the id list. |

### 6.9 Phase-2 — SW-AUT

#### SW-AUT-001

| Attribute | Value |
| --- | --- |
| Level | Host |
| Priority | Should |
| Phase | 2 |
| Parent | SYS-SEQ |
| Verification | Demonstration |
| Statement | A task node should accept one logged goal, call Phase-1 mobility and manipulation only through the topics in section 5.1, and log the result. |
| Data | Section 5.1. The task node does not open the serial port |
| Test | Run one scripted goal on the lab course. Log contains the goal, the result, and any fault bit. |

---

## 7. Verification index

| ID | Priority | Phase | Method | Pass |
| --- | --- | --- | --- | --- |
| SW-MOD-001 | Must | 0 | Inspection | No high-level node opens the bus or the serial port |
| SW-MOD-002 | Must | 0 | Demonstration | Adapter swap, same stance script |
| SW-MOD-003 | Must | 0 | Test | Identity packet fields present |
| SW-MOD-004 | Must | 0 | Test | Five Phase-0 nodes listed |
| SW-MOD-005 | Must | 0 | Demonstration | Joint 14 moves 0.1 rad via ros2_control |
| SW-MOD-006 | Must | 0 | Inspection | check_urdf passes |
| SW-MOD-007 | Must | 0 | Inspection | joint_id inside 0–75 and matches URDF |
| SW-MOD-008 | Must | 0 | Test | Second open of the port fails |
| SW-BAL-001 | Must | 0 | Test | 60 s STAND |
| SW-BAL-002 | Must | 0 | Test | ≥ 50 Hz for 30 s |
| SW-BAL-003 | Must | 0 | Test | ≥ 95% of samples inside ±5° |
| SW-BAL-004 | Must | 0 | Test | 8 of 10 recoveries in 3.0 s |
| SW-BAL-005 | Must | 0 | Test | Bit 0 within 100 ms of ±25° |
| SW-BAL-006 | Must | 0 | Demonstration | Torque down within 50 ms of bit 0 |
| SW-BAL-007 | Must | 0 | Demonstration | Sit and Stand pass through TRANSITION |
| SW-BAL-008 | Must | 0 | Test | com x clamps to 0.15 m, bit 7 set |
| SW-TIM-001 | Must | 0 | Test | Loop 1.0 ms ± 0.1 ms |
| SW-TIM-002 | Must | 0 | Test | p95 latency ≤ 20 ms |
| SW-TIM-003 | Must | 0 | Test | Stance bus cycle 1.0 ms ± 0.1 ms |
| SW-TIM-004 | Must | 0 | Test | 200 ms hold then SAFE_STOP |
| SW-COM-001 | Must | 0 | Inspection | Codec matches section 5 |
| SW-COM-002 | Must | 0 | Test | Bad schema ignored, bit 6 logged |
| SW-COM-003 | Must | 0 | Inspection | Profile has scale, endianness, cycle, ids |
| SW-COM-004 | Must | 0 | Test | Telemetry ≥ 100 Hz for 30 s |
| SW-COM-005 | Must | 0 | Test | Bad CRC dropped |
| SW-COM-006 | Must | 0 | Test | Topic name, type, and QoS match |
| SW-EST-001 | Must | 0 | Test | Attitude updates every balance cycle |
| SW-EST-002 | Must | 0 | Test | IMU invalid trips on cycle 11 |
| SW-EST-003 | Must | 0 | Test | 5 ms stale joint excluded |
| SW-SAF-001 | Must | 0 | Test | Heartbeat gap 100–150 ms trips |
| SW-SAF-002 | Must | 0 | Test | Leg command saturates at 80 N·m |
| SW-SAF-003 | Must | 0 | Demonstration | Three causes, all latched |
| SW-SAF-004 | Must | 0 | Test | STO torque off ≤ 20 ms |
| SW-SAF-005 | Must | 0 | Demonstration | E-stop in software ≤ 20 ms |
| SW-SAF-006 | Must | 0 | Test | Clear ignored while the cause is true |
| SW-SAF-007 | Must | 0 | Inspection | Bit numbers match FaultStatus |
| SW-LOG-001 | Must | 0 | Test | Each event logged with stamp and seq |
| SW-LOG-002 | Should | 0 | Demonstration | ≥ 30 s dump after SAFE_STOP |
| SW-MOB-001 | Should | 1 | Test | ≥ 1.0 m/s once legs exist |
| SW-MOB-002 | Should | 1 | Test | Only hr_gait consumes cmd_vel for motion |
| SW-MAN-001 | Should | 1 | Demonstration | Trajectory executes |
| SW-MAN-002 | Should | 1 | Test | Over-limit goal rejected |
| SW-MAN-003 | Should | 1 | Inspection | Groups match ids 0–13 |
| SW-AUT-001 | Should | 2 | Demonstration | One logged goal and result |

---

## 8. Traceability

| IDs | Parents | SAD sections |
| --- | --- | --- |
| SW-MOD-001 … 008 | SYS-MOD, SYS-SW | Packages, ros2_control, joint index |
| SW-BAL-001 … 008 | SYS-PARAM, SYS-SUP, SYS-SW | Modes, balance fields |
| SW-TIM-001 … 004 | SYS-SW, SYS-SUP | Timing budget |
| SW-COM-001 … 006 | SYS-MOD, SYS-SW | Packet and topics |
| SW-EST-001 … 003 | SYS-PARAM, SYS-SUP | IMU and stale joints |
| SW-SAF-001 … 007 | SYS-SUP | Fault bits, latch, STO |
| SW-LOG-001 … 002 | SYS-SUP, SYS-SW | Logging |
| SW-MOB-001 … 002 | SYS-PARAM, SYS-SUP | Nav2 and hr_gait |
| SW-MAN-001 … 003 | SYS-ARM, SYS-PARAM, SYS-SW | MoveIt |
| SW-AUT-001 | SYS-SEQ | Phase-2 task node |

---

## 9. Assumptions

1. Formal SYS-xxx identifiers will replace the section tags when HR-SRS-SYS is numbered. The tags above stay valid until then.
2. Manufacturer strings, the final bus for each limb, and a torque cap below the defaults are written in a module profile at purchase. They do not change schema 1.
3. A change to header size, msg_type meaning, joint id ranges, or the mode enum is a new SRS baseline and schema 2.
4. HR-TEST-SW v0.2 still names the v0.2 ids. The pass numbers in section 7 of this document are the ones to execute. A test-plan revision can copy this index forward.

---

## 10. Document history

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-24 | Balance-first draft |
| 0.2 | 2026-11-25 | Aligned to HR-SRS-SYS v0.1. HAL and phased mobility |
| 1.0 | 2026-11-29 | Baseline. Field-level data, schema-1 packet, joint index, fault bits, and pass numbers for every requirement. Adds SW-MOD-007, SW-MOD-008, SW-BAL-008, SW-COM-005, SW-COM-006, SW-SAF-007, SW-MOB-002, SW-MAN-003, SW-AUT-001 |
