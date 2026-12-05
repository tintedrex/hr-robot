# HR-SAD — Software Architecture Document

| Field | Value |
| --- | --- |
| Document ID | HR-SAD |
| Version | 1.0 |
| Status | Baseline |
| Date | 2026-11-29 |
| Standard | ISO/IEC/IEEE 42010 |
| Task | A-03 — Software architecture |
| Works with | Owais (Jetson to Teensy link) |
| Parent | HR-SRS-SYS v0.1, HR-SRS-SW v0.2 |
| Related | HR-ICD v0.2, HR-TEST-SW v0.2, HR-SAFE v0.2 |
| Classification | Internal engineering baseline |

This is the implementation baseline. v0.1 and v0.2 stay in the repo as history. Schema version on the wire is **1**.

---

## 1. Purpose and scope

Describe the software of the modular humanoid so a developer can implement it from this document: which computer runs which node, which topic carries which fields, and the exact bytes on the Jetson to Teensy link.

**In:** ROS 2 node and topic map, ros2_control, MoveIt 2, Nav2, Jetson to Teensy data, timing, modes, faults, joint index, frames.

**Out:** Mechanical CAD, supplier purchase choice, ML training, electrical connector drawings.

![HR-SAD 1.0 architecture](images/hr-sad-architecture.png)

---

## 2. Conventions

| Topic | Rule |
| --- | --- |
| Units | SI. Metres, radians, seconds, newtons, newton-metres, amperes |
| Angles | Radians. RPY is roll (x), pitch (y), yaw (z), intrinsic XYZ |
| Signs | +X robot right, +Y forward, +Z up. Yaw positive is CCW from above |
| Time | ROS `builtin_interfaces/Time` is host time. Wire time is `uint32` microseconds, sender monotonic, wraps at 2^32 |
| Endianness | Little-endian on the wire |
| Float on the wire | IEEE-754 binary32. ROS messages may use float64; the hardware plugin converts at the port |
| Schema | `uint16 schema_version`. This baseline is **1**. Any other value is rejected and not applied to motion |
| Joint index | `uint8 joint_id` from the map in section 10 |

---

## 3. Stakeholders

| Stakeholder | What this baseline fixes |
| --- | --- |
| Software (Abdullah) | Packages, nodes, topics, phases |
| Real-time link (Owais) | Packet bytes, rates, who may enable torque |
| Manipulation | Where MoveIt stops |
| Navigation | What Nav2 is allowed to publish |
| V&V | Numbers that HR-TEST-SW can measure |

---

## 4. Architecture drivers

1. Compatible COTS modules plug in through adapters. High-level nodes command capabilities.
2. ROS 2 Humble and ros2_control are the host surface. URDF/Xacro is the robot description.
3. EtherCAT is the preferred drive bus. CAN-FD is allowed after a written review.
4. Phase-0 is upright balance and safety. Walk and arm planning are Phase-1.
5. The Teensy owns SafeStop. The Jetson advises.

Robot targets from the system spec, used as software envelopes:

| Item | Value |
| --- | --- |
| Height | 1.60 m to 1.75 m |
| Mass | ≤ 75 kg, preferred 50 kg to 70 kg |
| Arms | 7 DOF each |
| Legs | 6 DOF each |
| Hands | 12 to 22 DOF each |
| Walk (Phase-1) | 1.0 m/s minimum, 1.5 m/s goal |

---

## 5. Decisions

| ID | Decision | Status |
| --- | --- | --- |
| AD-001 | Capability API plus adapters. Vendor protocols stay inside adapters | Accepted |
| AD-002 | ROS 2 Humble and ros2_control on the host | Accepted |
| AD-003 | EtherCAT preferred. CAN-FD allowed per review | Accepted |
| AD-004 | Teensy owns SafeStop | Accepted |
| AD-005 | Phase-0 balance before walk and manipulation | Accepted |
| AD-006 | COTS limbs, project torso | Accepted |
| AD-007 | Dockerized Humble builds | Accepted |
| AD-010 | ROS 2 graph runs on the Jetson only | Accepted |
| AD-011 | Teensy 4.x is the real-time peer | Accepted |
| AD-012 | Link is USB CDC serial plus the packet in section 9 | Accepted |
| AD-013 | `hr_teensy_hardware` is the only process that opens the port | Accepted |
| AD-014 | MoveIt 2 plans arms. Balance references come from balance_outer or hr_gait | Accepted |
| AD-015 | Nav2 publishes `/cmd_vel`. `hr_gait` turns that into balance references | Accepted |
| AD-016 | Teensy drops any command that trips SafeStop | Accepted |
| AD-017 | Joint ids 0–79 are reserved as in section 10 | Accepted |

---

## 6. Views

### 6.1 Context

```text
Operator / E-stop
        |
   Jetson (ROS 2 Humble)
        |  USB serial, schema 1
   Teensy 4.x
        |  EtherCAT or CAN-FD
   COTS limbs and torso drives
```

### 6.2 Compute

| Computer | Software | Cycle |
| --- | --- | --- |
| Jetson | ROS 2 graph, ros2_control, logging | Outer refs 50 Hz. Telemetry consumer 100 Hz |
| Teensy 4.x | Inner balance, limits, watchdog, packet codec | 1.0 ms ± 0.1 ms |
| Module master | Supplier firmware, behind an adapter | ~1 ms EtherCAT, or the reviewed CAN-FD cycle |
| Dev PC | Docker image `hr-robot:humble-dev` | Build and test only |

### 6.3 Packages

| Package | Phase | Role |
| --- | --- | --- |
| `hr_msgs` | 0 | BalanceMode, BalanceReference, BalanceStatus, FaultStatus |
| `hr_bringup` | 0 | Launch of the Phase-0 graph |
| `hr_balance_jetson` | 0 | Node `balance_outer` |
| `hr_teensy_hw` | 0 | ros2_control System plugin `hr_teensy_hardware` |
| `hr_description` | 0 | Assembled URDF/Xacro and joint names |
| `hr_hal` | 0 | controller_manager launch and capability glue |
| `hr_<module>_adapter` | 0 | One adapter per purchased limb |
| `hr_gait` | 1 | `/cmd_vel` to BalanceReference |
| MoveIt config | 1 | `move_group` and planning groups |
| Nav2 config | 1 | `bt_navigator`, planner, controller |

`hr_msgs`, `hr_bringup`, and `hr_balance_jetson` exist in the repo. The other rows are the 1.0 package set to add.

---

## 7. Node and topic map

### 7.1 Phase-0 nodes (running)

| Node | Package | Publishes | Subscribes |
| --- | --- | --- | --- |
| `balance_outer` | hr_balance_jetson | `/hr/balance/reference`, `/hr/balance/mode` | — |
| `controller_manager` | ros2_control | controller state | — |
| `joint_state_broadcaster` | ros2_control | `/joint_states` | hardware state |
| `hr_teensy_hardware` | hr_teensy_hw | decoded telemetry into controllers and `/hr/faults`, `/hr/balance/status` | command interfaces, `/hr/balance/reference`, `/hr/balance/mode` |
| `robot_state_publisher` | robot_state_publisher | `/tf`, `/tf_static` | `/joint_states`, `/robot_description` |

`joint_trajectory_controller` is loaded when a limb is commanded. It is installed in Phase-0 and left inactive during pure stance.

### 7.2 Phase-1 nodes (added later)

| Node | Package | Publishes | Subscribes |
| --- | --- | --- | --- |
| `move_group` | MoveIt 2 | FollowJointTrajectory action result | `/joint_states`, `/tf` |
| `bt_navigator` | Nav2 | — | navigation goals |
| `controller_server` | Nav2 | `/cmd_vel` | costmaps |
| `planner_server` | Nav2 | path | map |
| `hr_gait` | hr_gait | `/hr/balance/reference` | `/cmd_vel`, `/hr/faults`, `/hr/balance/status` |

### 7.3 Topic dictionary

| Topic | Type | Rate | QoS | Producer | Consumer |
| --- | --- | --- | --- | --- | --- |
| `/hr/balance/reference` | hr_msgs/BalanceReference | 50 Hz | reliable, depth 10 | balance_outer, or hr_gait in Phase-1 | hr_teensy_hardware |
| `/hr/balance/mode` | hr_msgs/BalanceMode | 50 Hz | reliable, depth 10 | balance_outer or operator | hr_teensy_hardware |
| `/hr/balance/status` | hr_msgs/BalanceStatus | 100 Hz | best effort, depth 10 | hr_teensy_hardware | logs, hr_gait |
| `/hr/faults` | hr_msgs/FaultStatus | on change and 10 Hz | reliable, depth 10 | hr_teensy_hardware | logs, operator |
| `/hr/teensy/heartbeat` | std_msgs/Header | 20 Hz | best effort, depth 1 | hr_teensy_hardware | watchdog evidence on the host |
| `/joint_states` | sensor_msgs/JointState | 100 Hz | best effort, depth 5 | joint_state_broadcaster | RSP, MoveIt, logs |
| `/joint_trajectory_controller/joint_trajectory` | trajectory_msgs/JointTrajectory | on command | reliable, depth 10 | MoveIt or teleop | joint_trajectory_controller |
| `/cmd_vel` | geometry_msgs/Twist | up to 20 Hz | reliable, depth 1 | Nav2 | hr_gait |
| `/tf`, `/tf_static` | tf2 | with joint state | — | robot_state_publisher | all |

`/cmd_vel` has one consumer: `hr_gait`. The hardware plugin does not subscribe to it.

### 7.4 Who owns the serial port

One device node, default `/dev/ttyACM0`, parameter `port` on `hr_teensy_hardware`. 115200 baud is the fallback if the port enumerates as a UART. USB CDC full-speed is the intended link and ignores the baud setting. No other node, including MoveIt, Nav2, and balance_outer, opens that path.

---

## 8. ROS message fields

These match `src/hr_msgs`. Wire encoding is section 9.

### 8.1 Mode enum (shared)

| Value | Name | Meaning |
| --- | --- | --- |
| 0 | UNKNOWN | No valid mode yet |
| 1 | SIT | Supported, torque low, balance loop idle |
| 2 | STAND | Upright balance active |
| 3 | TRANSITION | Sit/Stand sequence. Free-balance commands are held |
| 4 | FALL_DETECTED | Torso past ±25°. Protective stop follows |
| 5 | SAFE_STOP | Latched stop. Needs an explicit clear |
| 6 | FAULT | Latched fault other than fall |

`BalanceMode.msg` and `BalanceStatus.msg` both use this numbering. Values 7–255 are rejected.

### 8.2 BalanceReference — host to Teensy

| Field | ROS type | Unit | Stance default | Limit |
| --- | --- | --- | --- | --- |
| stamp | Time | host clock | now | age ≤ 100 ms or the Teensy treats it as stale |
| com_target_m.x | float64 | m | 0 | ±0.15 m from the stance centre |
| com_target_m.y | float64 | m | 0 | ±0.10 m |
| com_target_m.z | float64 | m | 0.90 | 0.40 m to 1.20 m |
| torso_rpy_rad.x | float64 | rad | 0 | command clamp ±0.15 rad (~±8.6°) |
| torso_rpy_rad.y | float64 | rad | 0 | command clamp ±0.15 rad |
| torso_rpy_rad.z | float64 | rad | 0 | ±0.50 rad |
| yaw_rate_cmd_rad_s | float64 | rad/s | 0 | ±0.5 rad/s in Phase-0. Phase-1 walk may use ±1.0 |
| mode | uint8 | enum | STAND (2) | section 8.1 |

Publish period is 20 ms (50 Hz) while STAND is active. The current `balance_outer` node already does this.

### 8.3 BalanceMode — host to Teensy

| Field | ROS type | Unit |
| --- | --- | --- |
| mode | uint8 | section 8.1 |
| stamp | Time | host clock |

### 8.4 BalanceStatus — Teensy to host

| Field | ROS type | Unit | Rule |
| --- | --- | --- | --- |
| stamp | Time | host clock, filled when the packet is decoded | — |
| mode | uint8 | section 8.1 | active mode after Teensy arbitration |
| torso_pitch_rad | float32 | rad | measured |
| torso_roll_rad | float32 | rad | measured |
| healthy | bool | — | true only when mode is SIT, STAND, or TRANSITION and no latched fault bit is set |

Stance success (SW-BAL-003): pitch and roll stay inside ±0.087 rad (±5°) for ≥ 95% of samples over 60 s.

### 8.5 FaultStatus — Teensy to host

| Field | ROS type | Meaning |
| --- | --- | --- |
| stamp | Time | host time at decode |
| fall_detected | bool | bit 0 |
| sensor_invalid | bool | bit 1 |
| watchdog_trip | bool | bit 2 |
| e_stop | bool | bit 3 |
| joint_feedback_stale | bool | bit 4 |
| drive_comm_fault | bool | bit 5 |
| raw_code | uint32 | bits below |
| detail | string | short human text, max 64 bytes on the wire |

| Bit | Name | Set when | Teensy action |
| --- | --- | --- | --- |
| 0 | FALL_DETECTED | pitch or roll beyond ±0.436 rad (±25°) in STAND | SafeStop within 50 ms of detection. Detection itself within 100 ms |
| 1 | SENSOR_INVALID | IMU invalid for more than 10 balance cycles (10 ms) | SafeStop |
| 2 | WATCHDOG_TRIP | host heartbeat gap > 100 ms | SafeStop |
| 3 | E_STOP | operator E-stop seen | SafeStop and torque removal. Software path ≤ 20 ms |
| 4 | JOINT_FEEDBACK_STALE | joint feedback older than 5 ms | that joint is not used for balance torque |
| 5 | DRIVE_COMM_FAULT | bus command missed > 5 ms, or one missed EtherCAT cycle | SafeStop |
| 6 | SCHEMA_REJECT | schema_version ≠ 1 | packet ignored, fault logged, motion unchanged |
| 7 | LIMIT_CLAMP | a torque command hit the per-joint cap | command saturated, event logged |
| 8 | STALE_REFERENCE | balance reference age > 100 ms | hold ≤ 200 ms, then SafeStop |
| 9 | STO_ASSERTED | disable sent to a drive | torque-producing output off ≤ 20 ms where the module supports STO |

Bits 10–31 are reserved and must be zero in schema 1.

Critical faults (bits 0, 1, 2, 3, 5, 8, 9) latch. Clear is a host command (section 9, msg type 9) accepted only after the condition is gone. The Teensy does not auto-clear.

---

## 9. Jetson ↔ Teensy packet (schema 1)

### 9.1 Link

| Item | Value |
| --- | --- |
| Physical | USB CDC from the Jetson to a Teensy 4.x |
| Device | `/dev/ttyACM0` |
| Owner | `hr_teensy_hardware` |
| Framing | one packet = header + payload + payload CRC |
| Max packet | 1024 bytes including header and CRC |
| Host to Teensy | heartbeat 20 Hz, mode and balance reference 50 Hz, joint command up to 100 Hz |
| Teensy to host | joint state, IMU, balance status, faults at 100 Hz. Heartbeat echo 20 Hz |

### 9.2 Header (14 bytes)

| Offset | Type | Name | Value |
| --- | --- | --- | --- |
| 0 | uint16 | magic | 0x4852 |
| 2 | uint16 | schema_version | 1 |
| 4 | uint8 | msg_type | section 9.3 |
| 5 | uint8 | flags | bit 0 = 1 when the sender wants a fault echo on CRC failure |
| 6 | uint16 | seq | increments per packet per direction, wraps at 65535 |
| 8 | uint32 | stamp_us | sender monotonic microseconds |
| 12 | uint16 | payload_len | byte count of the payload that follows |

### 9.3 Message types

| msg_type | Name | Direction | Payload bytes |
| --- | --- | --- | --- |
| 1 | HEARTBEAT | both | 0 |
| 2 | BALANCE_MODE | host → Teensy | 1 |
| 3 | BALANCE_REFERENCE | host → Teensy | 32 |
| 4 | JOINT_COMMAND | host → Teensy | 1 + 10 × N |
| 5 | JOINT_STATE | Teensy → host | 1 + 13 × N |
| 6 | IMU_ATTITUDE | Teensy → host | 20 |
| 7 | FAULT_STATUS | Teensy → host | 4 + detail |
| 8 | BALANCE_STATUS | Teensy → host | 9 |
| 9 | FAULT_CLEAR | host → Teensy | 4 |
| 10 | MODULE_IDENTITY | Teensy → host | variable, ≤ 200 |

Types 0 and 11–255 are illegal. The receiver sets SCHEMA_REJECT and does not apply the payload.

### 9.4 CRC

After the payload, `uint16` CRC-16/CCITT-FALSE (polynomial 0x1021, init 0xFFFF, no reflection, xor-out 0x0000) over the 14 header bytes and the payload. A bad CRC drops the packet. Three bad CRCs in a row set DRIVE_COMM_FAULT on the Teensy side if the host is the sender, and a host-side link fault if the Teensy is the sender.

### 9.5 BALANCE_MODE payload

| Offset | Type | Name |
| --- | --- | --- |
| 0 | uint8 | mode |

### 9.6 BALANCE_REFERENCE payload (32 bytes)

| Offset | Type | Name | Unit |
| --- | --- | --- | --- |
| 0 | float32 | com_x | m |
| 4 | float32 | com_y | m |
| 8 | float32 | com_z | m |
| 12 | float32 | roll | rad |
| 16 | float32 | pitch | rad |
| 20 | float32 | yaw | rad |
| 24 | float32 | yaw_rate | rad/s |
| 28 | uint8 | mode | enum |
| 29 | uint8 | reserved0 | 0 |
| 30 | uint16 | reserved1 | 0 |

The plugin casts the ROS float64 fields to float32. Values outside the limits in section 8.2 are clamped and LIMIT_CLAMP is set.

### 9.7 JOINT_COMMAND payload

| Offset | Type | Name |
| --- | --- | --- |
| 0 | uint8 | count N, 0–40 |
| 1 + 10×i | uint8 | joint_id |
| 2 + 10×i | uint8 | control_mode: 0 position (rad), 1 velocity (rad/s), 2 effort (N·m) |
| 3 + 10×i | float32 | setpoint, unit from control_mode |
| 7 + 10×i | float32 | torque_limit, N·m, absolute cap for this cycle |

N = 0 is a legal keep-alive with no joint change. More than 40 joints uses two packets in the same 10 ms host cycle.

### 9.8 JOINT_STATE payload

| Offset | Type | Name | Unit |
| --- | --- | --- | --- |
| 0 | uint8 | count N, 1–40 |
| 1 + 13×i | uint8 | joint_id |
| 2 + 13×i | float32 | position | rad |
| 6 + 13×i | float32 | velocity | rad/s |
| 10 + 13×i | float32 | effort | N·m |

A joint missing from the 100 Hz stream for more than 5 ms is JOINT_FEEDBACK_STALE.

### 9.9 IMU_ATTITUDE payload (20 bytes)

| Offset | Type | Name | Unit |
| --- | --- | --- | --- |
| 0 | float32 | roll | rad |
| 4 | float32 | pitch | rad |
| 8 | float32 | yaw | rad |
| 12 | uint8 | valid | 1 = usable |
| 13 | uint8 | sensor_id | 0 = torso BNO086 |
| 14 | uint16 | reserved | 0 |
| 16 | uint32 | age_us | microseconds since the sample |

`valid = 0` for 10 consecutive Teensy cycles sets SENSOR_INVALID.

### 9.10 FAULT_STATUS payload

| Offset | Type | Name |
| --- | --- | --- |
| 0 | uint32 | raw_code |
| 4 | uint8 | detail_len, 0–64 |
| 5 | char[detail_len] | UTF-8 detail |

Bool fields in the ROS message are the matching bits of `raw_code`.

### 9.11 BALANCE_STATUS payload (9 bytes)

| Offset | Type | Name | Unit |
| --- | --- | --- | --- |
| 0 | uint8 | mode | enum |
| 1 | float32 | torso_pitch | rad |
| 5 | float32 | torso_roll | rad |

`healthy` in the ROS message is derived: mode ∈ {1, 2, 3} and raw_code bits 0–3 and 5 and 8–9 are clear.

### 9.12 FAULT_CLEAR payload (4 bytes)

| Offset | Type | Name |
| --- | --- | --- |
| 0 | uint32 | bits_to_clear |

The Teensy clears a bit only when the live condition is false. E-stop (bit 3) also requires the hardware line released.

### 9.13 MODULE_IDENTITY payload

| Offset | Type | Name |
| --- | --- | --- |
| 0 | uint8 | module_slot, section 10 group id |
| 1 | uint8 | bus_type: 1 EtherCAT, 2 CAN-FD, 3 other |
| 2 | uint16 | schema_version of the module profile |
| 4 | uint32 | capability_bits: bit0 torque, bit1 STO, bit2 brakes, bit3 ros2_control, bit4 effort feedback |
| 8 | uint8 | manufacturer_len |
| 9 | char[] | manufacturer |
| then | uint8 + char[] | model |
| then | uint8 + char[] | hw_revision |
| then | uint8 + char[] | fw_version |

Each string length is 0–32. Identity is sent at link-up and on request, not at 100 Hz.

### 9.14 Timing budget

| Path | Budget | Source |
| --- | --- | --- |
| Teensy balance loop | 1.0 ms ± 0.1 ms. Slower than 2 ms needs a written waiver | SW-TIM-001 |
| EtherCAT cycle | 1.0 ms ± 0.1 ms when that bus is used | SW-TIM-003 |
| Host reference to Teensy apply | ≤ 20 ms, 95th percentile | SW-TIM-002 |
| Reference age | > 100 ms starts the hold. Hold lasts ≤ 200 ms, then SafeStop | SW-TIM-004 |
| Heartbeat period | 50 ms. Trip at a gap of 100 ms | SW-SAF-001 |
| Telemetry | ≥ 100 Hz for joint summary, attitude, mode, faults | SW-COM-004 |
| E-stop software recognition | ≤ 20 ms | SW-SAF-005 |
| STO / disable to torque off | ≤ 20 ms if the module supports STO, else the profiled supplier bound | SW-SAF-004 |
| Fall detection | within 100 ms of ±25° | SW-BAL-005 |
| Fall to torque reduction | within 50 ms of FallDetected | SW-BAL-006 |

---

## 10. Joint index

`joint_id` is stable for the life of schema 1. Unused ids in a build are omitted from packets. Names are the URDF joint names.

| Ids | Group id | URDF prefix | DOF in the system spec |
| --- | --- | --- | --- |
| 0–6 | 1 | `left_arm_joint` 1–7 | 7 |
| 7–13 | 2 | `right_arm_joint` 1–7 | 7 |
| 14–19 | 3 | `left_leg_joint` 1–6 | 6 |
| 20–25 | 4 | `right_leg_joint` 1–6 | 6 |
| 26–47 | 5 | `left_hand_joint` 1–22 | 12 to 22, trailing ids unused |
| 48–69 | 6 | `right_hand_joint` 1–22 | 12 to 22, trailing ids unused |
| 70–72 | 7 | `head_joint` 1–3 | yaw, pitch, roll |
| 73–75 | 8 | `torso_joint` 1–3 | yaw, pitch, roll. Unused until the torso design fixes them |
| 76–79 | — | reserved | must not be assigned |

Arm joint order inside the group: 1 shoulder pitch, 2 shoulder roll, 3 shoulder yaw, 4 elbow, 5 wrist roll, 6 wrist pitch, 7 wrist yaw.

Leg joint order: 1 hip yaw, 2 hip roll, 3 hip pitch, 4 knee, 5 ankle pitch, 6 ankle roll.

Hand joint order follows the supplier profile. The profile maps supplier channel to these ids. It does not invent a second numbering on the ROS side.

Phase-0 stance uses leg ids 14–25 and torso attitude. Arm and hand ids stay at a hold position with torque limits applied.

### 10.1 Command interfaces (ros2_control)

For every present joint the System plugin exports:

| Interface | Unit | Direction |
| --- | --- | --- |
| `position` | rad | state and command |
| `velocity` | rad/s | state and command |
| `effort` | N·m | state and command |

The controller claims one command mode per joint. The plugin writes that mode into `control_mode` on the wire. State interfaces are always filled from JOINT_STATE.

### 10.2 Default torque caps until a module profile replaces them

These are software clamps (SW-SAF-002), not mechanical ratings.

| Group | Cap per joint |
| --- | --- |
| Leg | 80 N·m |
| Torso | 40 N·m |
| Arm | 20 N·m |
| Head | 2 N·m |
| Hand | 1 N·m |

A module profile may lower a cap. It may raise a cap only with a written entry in that profile.

---

## 11. ros2_control

```text
controller_manager
  joint_state_broadcaster          Phase-0, active
  joint_trajectory_controller      loaded, inactive until a limb is commanded
  hr_teensy_hardware               System plugin, owns the serial port
        write() → JOINT_COMMAND, BALANCE_*, HEARTBEAT
        read()  → JOINT_STATE, IMU, FAULT, BALANCE_STATUS
```

Controller manager update rate on the Jetson: 100 Hz. That is the host side. The 1 kHz loop stays on the Teensy.

If the port disappears, `read()` reports the hardware as untimed, the plugin stops `write()`, and the Teensy heartbeat timer expires into SafeStop. The controller manager is not the safety authority.

A purchased arm with its own ROS driver still appears as a second ros2_control component or as this plugin’s bus adapter. `move_group` only sees controller action servers.

---

## 12. MoveIt 2 (Phase-1)

| Item | Value |
| --- | --- |
| Node | `move_group` |
| Description | `/robot_description` from `hr_description` |
| Controller | `joint_trajectory_controller` action `follow_joint_trajectory` |
| Groups | `left_arm` (ids 0–6), `right_arm` (ids 7–13). Hands join when a hand profile exists |
| Execute | trajectories only. Balance mode and `/cmd_vel` are outside MoveIt |
| SafeStop | the Teensy stops applying effort. The action returns aborted when joint state stops tracking |

SW-MAN-001 and SW-MAN-002 are satisfied here. Payload and reach limits live in the arm module profile and in the MoveIt joint limits file, which must match section 10.2 or the tighter profiled cap.

---

## 13. Nav2 (Phase-1)

| Item | Value |
| --- | --- |
| Nodes | `bt_navigator`, `planner_server`, `controller_server` |
| Output | `/cmd_vel` (`geometry_msgs/Twist`) |
| linear.x | forward speed, m/s, clamp ±1.5 |
| linear.y | lateral, m/s, clamp ±0.3 |
| angular.z | yaw rate, rad/s, clamp ±1.0 |
| Consumer | `hr_gait` |
| Map | when a lidar or depth source exists. The Teensy does not build maps |

`hr_gait` converts a twist into `BalanceReference` (com offset, yaw rate, mode STAND) at 50 Hz. On `fall_detected`, `e_stop`, or `watchdog_trip` it publishes zero twist handling and mode SAFE_STOP.

Phase-0 launches no Nav2 node. SW-MOB-001 starts when the leg module is integrated.

---

## 14. Mode behaviour

| From | Event | To | Motion |
| --- | --- | --- | --- |
| UNKNOWN | valid identity and no fault | SIT | torque off or brakes on, as the profile says |
| SIT | host mode STAND | TRANSITION | scripted sit-to-stand. Balance refs held at the script |
| TRANSITION | script done | STAND | 50 Hz references applied |
| STAND | host mode SIT | TRANSITION | scripted stand-to-sit |
| STAND | pitch or roll beyond ±25° | FALL_DETECTED | within 100 ms, then SafeStop within 50 ms |
| any | heartbeat, stale ref, IMU loss, E-stop, bus loss | SAFE_STOP | latched |
| SAFE_STOP or FAULT | FAULT_CLEAR and condition gone | SIT | torque stays off until a new STAND transition |

Undisturbed STAND target: 60 s, torso inside ±5° for 95% of samples (SW-BAL-001, SW-BAL-003).

Disturbance: a documented 20 N·s push, back inside ±5° within 3.0 s, in at least 8 of 10 trials (SW-BAL-004).

---

## 15. Frames

| Frame | Parent | Purpose |
| --- | --- | --- |
| `base_link` | world (fixed while standing) | mid-feet origin, Z up, Y forward |
| `torso` | `base_link` | IMU and balance attitude |
| `imu_link` | `torso` | BNO086, identity unless the mechanical offset is measured |
| `left_foot`, `right_foot` | leg chain | stance contacts |
| `left_arm_link7`, `right_arm_link7` | arm chain | MoveIt tool frames |

`robot_state_publisher` is the only `/tf` source for these frames.

---

## 16. Logging

The host logs every transition in section 14 and every fault bit rising edge, with the ROS stamp and the packet `seq` (SW-LOG-001).

A ring buffer on the Jetson keeps the last 30 s of `/hr/balance/reference`, `/hr/balance/status`, `/joint_states`, and `/hr/faults`, and dumps it after SafeStop (SW-LOG-002).

---

## 17. Quality attributes

| Attribute | How 1.0 meets it |
| --- | --- |
| Modifiability | New limb = adapter + module profile + URDF fragment. Topic names stay |
| Safety | Teensy watchdog, latch, torque caps, STO |
| Real-time | 1 ms loop and the budgets in section 9.14 |
| Integrability | ros2_control interfaces and the joint index |
| Testability | each budget maps to an SW-* test in HR-TEST-SW |
| Simulability | The same topics run against a simulator. The serial plugin is replaced by a sim System plugin. Packet layout stays the contract |

---

## 18. Risks

| Risk | What the architecture does |
| --- | --- |
| Two buses on one robot | Separate adapters. Each joint id has one bus |
| Supplier SDK with no ros2_control | Adapter is mandatory before MoveIt can see the arm |
| Closed leg firmware | Purchase requires a balance command path, recorded in the module profile |
| Mass above 75 kg | Torque caps and the system mass budget stay in force |
| Hand DOF above 22 | Ids stop at 47 and 69. A larger hand needs a schema bump |

---

## 19. Traceability

| Section | Requirements |
| --- | --- |
| Packages, ros2_control, URDF, joint index | SW-MOD-001 … SW-MOD-006 |
| balance_outer, stance, fall | SW-BAL-001 … SW-BAL-007 |
| Section 9.14 | SW-TIM-001 … SW-TIM-004 |
| Schema, packets, telemetry | SW-COM-001 … SW-COM-004 |
| IMU and stale joints | SW-EST-001 … SW-EST-003 |
| Fault bits, latch, STO, E-stop | SW-SAF-001 … SW-SAF-006 |
| Section 16 | SW-LOG-001, SW-LOG-002 |
| Nav2 and hr_gait | SW-MOB-001 |
| MoveIt | SW-MAN-001, SW-MAN-002 |

---

## 20. What is fixed vs filled at purchase

Fixed in 1.0: computers, nodes, topic names and types, mode enum, fault bits, packet layout, joint ids, rates, and limits in the tables above.

Filled when a limb is bought, in a module profile annex, without changing this schema: manufacturer strings, bus choice for that limb, real torque ratings (at or below section 10.2), URDF meshes, and hand channel order inside ids 26–47 and 48–69.

A change to header size, msg_type meaning, joint id ranges, or the mode enum is schema 2 and needs a new baseline.

---

## 21. Document history

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-11-25 | Balance stack, generic MCU |
| 0.2 | 2026-11-25 | Modular HAL aligned to the system spec |
| 1.0 | 2026-11-29 | Baseline. Node map, message fields, USB packet, joint index, ros2_control, MoveIt 2, Nav2, Jetson to Teensy |
