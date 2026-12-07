# HR-OPEN-HUMANOID-CAD — Open humanoid CAD, URDF, and leg data

| Field | Value |
| --- | --- |
| Document ID | HR-OPEN-HUMANOID-CAD |
| Version | 0.2 |
| Status | Reference. Not a requirement and not a lower-body selection |
| Date | 2026-12-07 |
| Parent | HR-COMPONENT-SOURCES, HR-SRS-SYS v0.6 |
| Checked | Public GitHub trees and the linked docs pages, 7 Dec 2026 |
| Classification | Internal. For Phase 2 mechanical scouting |

Phase 2 is the lower body and the torso. This file records where other humanoids publish mechanical files, and what those files actually contain. It does not choose a leg, a motor, or a payload. SYS-P2-003 puts the lower body on the same Jetson AGX Thor that runs the OpenArm arms. It does not state a kilogram rating for the legs. OpenArm’s 4.1 kg nominal and 6.0 kg peak figures are arm payload, including the hand. They are not a leg payload.

File types, in the order a mechanical design needs them:

| Level | What you can do with it |
| --- | --- |
| SolidWorks (`.SLDPRT`, `.SLDASM`) | Edit the parametric model |
| STEP / Parasolid | Open the solids in another CAD tool and machine or print from them |
| STL | Print or view a mesh. Dimensions are frozen in the triangulation |
| URDF / xacro | Kinematic tree, joint limits, inertial tags, mesh paths. This is what ROS and Isaac load |
| MJCF (MuJoCo XML) | Same role for MuJoCo |
| PDF drawing | Shop drawing. Not a solid |

A repository that ships only STL and a URDF is in the same position as Pioneer’s public git tree: useful in simulation, not a manufacturing model. Section 7 is the sheet for every robot in the short list: picture, published load, and the file paths.

---

## 1. Short list

| Robot | What is actually in the public files | License on the repo | Link |
| --- | --- | --- | --- |
| Pioneer (UWaterloo) | STL, URDF, MJCF. No public STEP or SolidWorks | See the repo `LICENSE` | https://github.com/WATonomous/pioneer_humanoid |
| Asimov 1 | Fabrication STEP and STL, URDF, MuJoCo | CERN-OHL-S-2.0 | https://github.com/menloresearch/asimov-1 |
| JX1 | Native SolidWorks, STEP, STL, URDF, MuJoCo | No license file | https://github.com/nickthelegend/thenar-jx1 |
| ERGOS | SolidWorks V1.4 assemblies, STEP | MIT | https://github.com/Bryanh002/ERGOS-Dynamic-Humanoid-Platform |
| AGILOped | One full-robot STEP, per-link STL, URDF | MIT | https://github.com/gficht/AGILOped_model |
| Unitree Qmini | STEP zip, STL, URDF. Small printable biped | License file present, SPDX unset | https://github.com/unitreerobotics/Qmini |
| QingLoong / OpenLoong | 226 STEP parts and 329 PDF drawings. No URDF | SPDX unset | https://github.com/loongOpen/OpenLoong-Hardware |
| Poppy Humanoid | SolidWorks zip, STEP, Parasolid, STL in the 2015 hardware release. URDF in the repo | Hardware CC BY-SA, per the README | https://github.com/poppy-project/poppy-humanoid |
| Berkeley Humanoid Lite | STL, URDF, MJCF, USD. Parametric CAD is a public Onshape document | CC BY-SA 4.0 on the assets | https://github.com/HybridRobotics/berkeley-humanoid-lite-assets |
| ToddlerBot | URDF and MJCF in git. Onshape and STL linked from the README | Design CC BY-NC-SA. Code MIT | https://github.com/hshi74/toddlerbot |
| K-Bot | Hardware licence file. The root clone does not contain the STEP tree | `LICENSE-HW` is CERN-OHL-S. Software `LICENSE` is detected as MIT; the README also says GPL v3 unless a file says otherwise | https://github.com/kscalelabs/kbot |
| Unitree G1, H1, H1_2, H2, R1 | URDF and meshes, plus MuJoCo models | BSD-3-Clause | https://github.com/unitreerobotics/unitree_mujoco |
| Fourier GR-1 family | URDF | GPL-3.0 | https://github.com/FFTAI/Wiki-GRx-Models |
| Booster T1 (also K1, T2) | URDF and MJCF | BSD-3-Clause | https://github.com/BoosterRobotics/booster_assets |
| PND Adam Lite and other Adam variants | URDF, MJCF, meshes | Repo SPDX unset. Read `adam_license.txt` | https://github.com/pndbotics/pnd_models |
| ROBOTIS AI Worker | `ffw_description` URDF and ROS 2 packages | Apache-2.0 | https://github.com/ROBOTIS-GIT/ai_worker |
| iCub | URDF and SDF for named robots | CC BY-SA 4.0 | https://github.com/robotology/icub-models |
| Reachy 2 | URDF inside `reachy_description` | Apache-2.0 | https://github.com/pollen-robotics/reachy2_core |
| InMoov-derived (Lucy) | URDF/xacro and DAE. Original STL set kept under `archive/` | Meshes CC BY-NC. Package code GPL-3.0 | https://github.com/Lucy-Robotics/inmoov_urdf |
| LimX TRON1 | ROS description for point-foot and wheel-leg variants, plus a MuJoCo sim. Not a full humanoid STEP set | See each repo | https://github.com/limxdynamics/tron1-robot-description |
| Index of many URDFs | `robot_descriptions.py` names the package, format, and licence | Per robot | https://github.com/robot-descriptions/robot_descriptions.py |

---

## 2. Pioneer, in detail

Pioneer is the University of Waterloo WATonomous humanoid. The code repository is https://github.com/WATonomous/pioneer_humanoid. The mechanical write-up is https://watonomous.github.io/humanoid-docs/mechanical/ and https://watonomous.github.io/humanoid-docs/mechanical/whole-body/. The README describes a 160 cm robot with two arms, two legs, and a 22 DOF hand that can be swapped for the arm gripper.

The editable CAD is not in that git tree. [Issue #191](https://github.com/WATonomous/pioneer_humanoid/issues/191) says every body model belongs in the team Onshape workspace, and the deliverable of that task is a URDF. [Issue #182](https://github.com/WATonomous/pioneer_humanoid/issues/182) still refers to an older SolidWorks model under the simulation tree. That export was later removed. A search of the WATonomous organisation on 7 Dec 2026 found no `.sldprt`, `.sldasm`, or `.step` file. Actuator simplification and the redesigned wrist were uploaded to Onshape, not to GitHub ([issue #302](https://github.com/WATonomous/pioneer_humanoid/issues/302), [issue #319](https://github.com/WATonomous/pioneer_humanoid/issues/319)).

### 2.1 What the public design looks like

The docs page calls this the finalized whole-body design: a white helmet with a graphite visor frame, a white torso, 5 DOF arms, 22 DOF tendon hands, and 6 DOF legs. Left and right are mirror images.

![Pioneer, front](https://watonomous.github.io/humanoid-docs/img/humanoid/pioneer-whole-body-front.png)

![Pioneer, three-quarter](https://watonomous.github.io/humanoid-docs/img/humanoid/pioneer-whole-body-34.png)

![Pioneer, side](https://watonomous.github.io/humanoid-docs/img/humanoid/pioneer-whole-body-side.png)

The helmet is a raked gloss-black visor in a dark frame, with a rib over the crown and a neck that flares into the torso collar. A small chest panel carries three orange indicators. The hips hang from a horizontal waist beam. The shins are open lattice plates with a linkage down to flat oval feet. The hands in this render are bare tendon-driven fingers.

The same docs page also shows the printed head prototype: https://watonomous.github.io/humanoid-docs/img/humanoid/head-prototype-front.jpg

The machine in the lab photo is a different state of the hardware. The torso is an open aluminium-extrusion frame on a wheeled stand, and the arms end in parallel grippers rather than the tendon hands.

![Pioneer in the lab](https://watonomous.github.io/humanoid-docs/img/humanoid/pioneer-full-body-lab-front.jpg)

### 2.2 Joints

From the whole-body page. Each finger DIP is cross-cabled to its PIP, so each hand has 18 actuated joints of its 22.

| Group | Joints | Count |
| --- | --- | --- |
| Waist | yaw | 1 |
| Arms | shoulder pitch, shoulder roll, upper-arm yaw, elbow, forearm roll | 10 |
| Hands | wrist flexion and deviation; four fingers × spread, MCP, PIP, DIP; thumb CMC × 2, MCP, IP | 44 |
| Legs | hip pitch, hip roll, hip yaw, knee, ankle pitch, ankle roll | 12 |
| Total | | 67 |

Arm ranges on that page, same on both arms, including the two-axis wrist:

| Joint | Range |
| --- | --- |
| Shoulder pitch | −90° to +180° |
| Shoulder roll | −20° to +160° |
| Upper arm yaw | −120° to +120° |
| Elbow | 0° to 130° bend |
| Forearm roll | −110° to +110° |
| Wrist pitch | −60° to +60° |
| Wrist yaw | −90° to +90° |

### 2.3 Legs, motors, and the missing payload

There is no published leg payload in kilograms. The strength numbers that are published are motor torque limits.

The current whole-body URDF on `main` (`assets/pioneer_whole_body_humanoid/pioneer_whole_body_humanoid.urdf`) and the README beside it set each leg joint’s `effort` to the motor’s peak torque:

| Joint | URDF name | Motor | Effort in the URDF | Datasheet rated / peak | No-load speed used as `velocity` |
| --- | --- | --- | --- | --- | --- |
| Hip pitch | `Hip_F` | CubeMars AKH70-48 | 222 N·m | 74 / 222 N·m | 3.6652 rad/s |
| Hip roll | `Hip_A` | AK80-64 KV80 | 120 N·m | 48 / 120 N·m | 7.854 rad/s |
| Hip yaw | `Hip_R` | AK80-64 KV80 | 120 N·m | 48 / 120 N·m | 7.854 rad/s |
| Knee | `Knee` | AKH70-48 | 222 N·m | 74 / 222 N·m | 3.6652 rad/s |
| Ankle pitch | `Ankle_P` | AK60-39 V3.0 KV80 | 72 N·m | 24 / 72 N·m | 10.262 rad/s |
| Ankle roll | `Ankle_R` | AK60-39 V3.0 KV80 | 72 N·m | 24 / 72 N·m | 10.262 rad/s |

Datasheet pages used for the rated/peak pair: [AKH70-48](https://www.cubemars.com/product/akh70-48-v-1-0-kv41-hollow-shaft-planetary-actuator.html), [AK80-64 KV80](https://www.cubemars.com/product/ak80-64-kv80-robotic-actuator.html), [AK60-39 V3.0 KV80](https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html). The URDF stores the peak, not the rated torque. A continuous payload has to be sized from the rated column, the leg geometry, and the duty cycle. Pioneer does not publish that calculation.

Hip arrangement on the mechanical page: flexion–abduction–rotation (pitch, then roll, then yaw), so the three hip motors pack into a short stack.

Angle ranges. The docs page and the URDF agree on the hips and the ankles. They do not agree on the knee.

| Joint | Docs page | URDF `lower` / `upper` on `main` |
| --- | --- | --- |
| Hip pitch | −20° to +90° | −0.3491 to 1.5708 rad |
| Hip roll | −10° to +60° | −0.1745 to 1.0472 rad |
| Hip yaw | −30° to +90° | −0.5236 to 1.5708 rad |
| Knee | −65° to 0° | −2.4435 to 0 rad, which is −140° to 0° |
| Ankle pitch | −30° to +50° | −0.5236 to 0.8727 rad |
| Ankle roll | −15° to +15° | −0.2618 to 0.2618 rad |

Use the URDF if the goal is to load the model. Treat the −65° knee figure as the range written next to the renders, and check with the team before copying either number into a design.

The only load check in the repository is `assets/pioneer_whole_body_humanoid/check_hold.py`. The robot stands in a crouch with each motor capped at its effort limit. The README says no joint sags past 2°. That is the robot holding its own estimated mass. It is not an added payload.

### 2.4 Masses in the URDF

The asset README says the masses are estimates. No part has been weighed. Motors use datasheet weights (AKH70-48 1,396 g, AK80-64 850 g, AK60-39 750 g, and the arm and hand motors listed in that README). Leg structure is taken as machined aluminium at 2.7 g/cm³, prints at 0.65 g/cm³, steel hardware at 7.85 g/cm³. The battery, computer, and wiring are not in the CAD, so they are not in the mass.

| Model | Estimated mass in the asset README |
| --- | --- |
| Whole body with tendon hands | 44.7 kg |
| Same robot with parallel grippers | 42.5 kg |

One leg, summed from the inertial tags in `pioneer_whole_body_humanoid.urdf`. The right leg matches the left.

| Link | Mass (kg) |
| --- | --- |
| `l_hip_pitch_link` | 1.3125 |
| `l_hip_roll_link` | 1.5837 |
| `l_thigh` | 2.8299 |
| `l_shank_foot` | 4.8588 |
| `l_ankle_cross` | 0.1000 |
| `l_foot` | 1.0778 |
| One leg | 11.7627 |

`l_ankle_cross` is called out in the mass-estimate pull request as a 0.1 kg aluminium stand-in for a universal-joint block that had been a 10 g placeholder.

### 2.5 Files you can clone

Tree: https://github.com/WATonomous/pioneer_humanoid/tree/main/assets/pioneer_whole_body_humanoid

| Path | Role |
| --- | --- |
| `pioneer_whole_body_humanoid.urdf` | URDF exported from the CAD |
| `pioneer_whole_body_humanoid.xml` | MuJoCo model. This is the file their README says to open |
| `pioneer_whole_body_humanoid_gripper.urdf` and `.xml` | Same robot with the armV2 wrist and two-jaw gripper instead of the tendon hands |
| `meshes/` | Visual STL, decimated. The README says each mesh keeps at least 98% of its surface and the set is about 41 MB |
| `convert.py` | Rebuilds the URDF and meshes from a CAD export |
| `check_hold.py`, `check_motion.py` | Hold and sweep checks |

Older and partial models in the same `assets/` folder:

| Folder | What it is |
| --- | --- |
| `old_leg_only_humanoid/` | Earlier legs under a solid placeholder torso. STL and URDF. Used for the older Isaac locomotion work |
| `pioneer_bimanual_arm/` and `pioneer_bimanual_arm_8dof/` | Arm meshes and URDF |
| `pioneer_hand/` | Hand meshes and URDF |
| `pioneer_leg_only_humanoid/` | Another legs model |

Open the MuJoCo file from that directory:

```bash
python -m mujoco.viewer --mjcf pioneer_whole_body_humanoid.xml
```

### 2.6 Arms, as a separate design from the legs

The mechanical index still documents a 7 DOF arm plus a 1 DOF parallel gripper, used so the team can move faster than the 22 DOF hand. Motors on that page:

| Joint | Motor | Rated | Peak |
| --- | --- | --- | --- |
| Shoulder 1–2 | AK10-9 V3.0 | 18 N·m | 53 N·m |
| Elbow 3–4–5 | AK80-9 V3.0 | 9 N·m | 22 N·m |
| Wrist yaw, wrist pitch, parallel gripper | AK45-10 V3.0 | 2.5 N·m | 7 N·m |

![Dual-arm stand](https://watonomous.github.io/humanoid-docs/img/humanoid/dual-arm-stand-render.png)

The 22 DOF hand, palm CAD and a forearm render:

![22 DOF hand CAD](https://watonomous.github.io/humanoid-docs/img/humanoid/hand-22dof-cad-front.jpg)

![22 DOF hand render](https://watonomous.github.io/humanoid-docs/img/humanoid/hand-22dof-render-1.png)

A later tendon-hand note on the docs site gives a grip figure for the hand, not for the legs: a 36 mm bar held at 3 kg with 0.4 N·m of grip while the wrist swings ±35°. That number is from the hand-control write-up at https://watonomous.github.io/humanoid-docs/blog/tendon-hand-compliant-control/. Do not reuse it as a leg payload.

Leg renders on the same site:

![Leg CAD](https://watonomous.github.io/humanoid-docs/img/humanoid/leg-cad-render-black.png)

![Leg prototype](https://watonomous.github.io/humanoid-docs/img/humanoid/leg-prototype-1.jpg)

---

## 3. Repositories with SolidWorks or STEP

These are the ones that can be opened as solids. Confirm the licence before copying a part into this project’s CAD.

### 3.1 Asimov 1

https://github.com/menloresearch/asimov-1

Menlo Research. The README describes a 1.2 m, 35 kg biped with 25 actuated degrees of freedom: 6 per leg, 5 per arm, waist yaw, and a 2 DOF neck. Structure is 7075 aluminium and MJF PA12 nylon. Licence is CERN Open Hardware Licence Version 2, strongly reciprocal.

Checked in the tree: 176 fabrication STEP and STL files under `mechanical/ASV1/*/FABRICATION/`, split by process (`ALU_7075`, `MJF_PA12`). Simulation models:

| File | Model |
| --- | --- |
| `sim-model/asimov_1_25dof/urdf/asimov_1_25dof.urdf` | 25 DOF |
| `sim-model/asimov_1_27dof/urdf/asimov_1_27dof.urdf` | 27 DOF |
| matching `xml/` files | MuJoCo |

The README also lists electrical schematics, PCB files, and a wiring harness. A fabrication manifest is regenerated with `scripts/generate_fabrication_manifest.py`. No published whole-robot payload was on the README at the time of this check. Docs: https://docs.menlo.ai/asimov/1

### 3.2 JX1

https://github.com/nickthelegend/thenar-jx1

Native SolidWorks. The tree contains `.SLDPRT` parts under `CAD/`, including actuator housings, plus STEP, PDF drawings, PETG fit-check STL, URDF/xacro, and a MuJoCo model. The README’s own status line, dated 2026-09-24, says v1.0-alpha: the CAD, FEA, BOM, simulation, and a trained walking policy exist, and the robot has not been built. There is no `LICENSE` file. Do not copy parts into HR until a licence is added.

The author describes the robot as about the height of a 7-year-old, with RobStride actuators and flat aluminium plates meant for a laser or CNC shop. The README quotes a MuJoCo mass of 33.61 kg. Treat that as their simulation mass, labelled by their own evidence tags (`VERIFIED`, `CALCULATED`, `ESTIMATED`, and so on).

### 3.3 ERGOS

https://github.com/Bryanh002/ERGOS-Dynamic-Humanoid-Platform

MIT. SolidWorks for a 20 DOF, 3D-printed, belt-driven humanoid using Feetech STS servos. Assemblies checked in the tree include `mechanical/ERGOS_V1.4/Assemblies/Final_Robot_Assembly.SLDASM`, left and right ankle assemblies, hip housings, and a tether frame. The README describes the design as V1.4 and the walking goal as future work. There is no published payload and no evidence in the README of a finished walking robot. Useful as a small-servo layout reference, not as a proven lower body.

### 3.4 AGILOped

https://github.com/gficht/AGILOped_model

University of Bonn, NimbRo group. MIT. The hardware repo contains `CAD/AGILOped.STEP`, STL meshes under `nimbro_op_model/mesh/`, and xacro. Paper: Ficht, Denninger, Behnke, “AGILOped: Agile Open-Source Humanoid Robot for Research”, IEEE ICARM 2025. This is the cleanest single-file STEP of a research humanoid found in this pass. The mesh folder also carries older NimbRo-OP link STLs.

### 3.5 Unitree Qmini

https://github.com/unitreerobotics/Qmini

A small, fully 3D-printed biped, not a full-size humanoid with arms. The README says the structure prints, then assembles in a few hours around Unitree 8010 motors. Files checked:

| Path | Contents |
| --- | --- |
| `STEP_file/Qmini_v1_0.STEP.zip` | v1 solids |
| `STEP_file/Qmini_v2_0.STEP.zip` | v2 solids |
| `urdf/Qmini.urdf` | URDF |
| `urdf/meshes/*.STL` | Link meshes |
| `Qmini_DIY.pdf` | Build notes |

Licence file is present. GitHub does not report an SPDX id. Read `LICENSE` before reuse.

### 3.6 QingLoong / OpenLoong

https://github.com/loongOpen/OpenLoong-Hardware

Full-size humanoid hardware drop from the OpenLoong project. Checked counts on `main`: 226 `.STEP` files and 329 `.PDF` drawings, under `QingLoong V2.5/`, covering waist, chest, head, and leg parts. There is no URDF in the repository.

The README states 43 degrees of freedom, 80 kg, walking at least 5 km/h, payload at least 20 kg, battery life at least 3 hours, and up to 400 TOPS. Those are the project’s own claims. The same README prints a size of 2192 × 1850 × 300 mm, which is not a standing humanoid envelope. Do not treat that size line as the robot’s height. SPDX is unset. Drawings are the manufacturing source; someone still has to build a URDF if this geometry is loaded in ROS.

### 3.7 Poppy Humanoid

https://github.com/poppy-project/poppy-humanoid

Education and research humanoid, 3D printed, 25 Robotis Dynamixel actuators. The README’s build cost is about 8,000–9,000 USD, with about 60% of that in the actuators. Hardware is CC BY-SA. Software is GPL v3. The name Poppy is trademarked.

The SolidWorks files in the git tree are Git LFS pointers. Downloading them from the GitHub web UI produces empty files. The release that actually contains the CAD is https://github.com/poppy-project/poppy-humanoid/releases/tag/Official_1.0_Hardware_release (20 Mar 2015):

| Asset | Size on the release |
| --- | --- |
| `Poppy_Humanoid_Solidworks_full_model.zip` | 257.5 MB |
| `Poppy_Humanoid.STEP` | 180.0 MB |
| `Poppy_Humanoid.x_b` | 45.5 MB Parasolid |
| `Poppy_Humanoid.3DXML` | 22.7 MB |
| `STL_3D_printed_parts.zip` | 42.6 MB |

The repository itself has the URDF. The mechanism is Dynamixel servos, so the joint torques are not in the CubeMars class used on Pioneer’s legs.

---

## 4. Onshape CAD, with URDF and STL in git

### 4.1 Berkeley Humanoid Lite

Code: https://github.com/HybridRobotics/berkeley-humanoid-lite

Assets: https://github.com/HybridRobotics/berkeley-humanoid-lite-assets

UC Berkeley Hybrid Robotics. Open-source humanoid aimed under 5,000 USD, with modular 3D-printed gearboxes. Code is MIT. The asset repository is CC BY-SA 4.0.

The asset repo holds STL meshes, a URDF, MJCF, and a USD conversion under `data/robots/berkeley_humanoid/berkeley_humanoid_lite/`. Export from Onshape is scripted (`scripts/export_onshape_to_urdf.py` and `export_onshape_to_mjcf.py`) using onshape-to-robot. The public Onshape documents, the BOM, and the Bambu print files are listed at https://berkeley-humanoid-lite.gitbook.io/docs/releases (robot, 6512 actuator, 5010 actuator, USB-CAN case).

The original Berkeley Humanoid, the larger research platform, is a different robot. `robot_descriptions.py` indexes a URDF for it under BSD-3-Clause. That entry is a simulation model, not this Lite CAD set.

### 4.2 ToddlerBot

https://github.com/hshi74/toddlerbot

Stanford. Low-cost humanoid for policy learning. The README points at an Onshape document and at MakerWorld for the print files. Code, including the URDF and MJCF, is MIT. The design (Onshape, STL, and the rest of the hardware design) is CC BY-NC-SA, so a commercial HR design cannot absorb those parts. `robot_descriptions.py` also lists ToddlerBot, ToddlerBot 2XC, and ToddlerBot 2XM MuJoCo descriptions under MIT, which covers the code packages, not the CC BY-NC-SA design.

### 4.3 K-Bot

https://github.com/kscalelabs/kbot

K-Scale Labs. Public alpha. `LICENSE-HW` is CERN-OHL-S. The README says hardware is CERN-OHL-S and software is GPL v3 unless a file says otherwise. GitHub’s detected software licence on `LICENSE` is MIT. Open both files before reuse. The root tree’s `mechanical/` directory is a README, not a STEP dump. The git submodules in `.gitmodules` are `kos-kbot`, `ksim-kbot`, and `kbot-inference`. Clone those before assuming the CAD is present.

---

## 5. URDF and meshes only

These match Pioneer’s public git tree: a simulator can load the robot, and a machinist cannot rebuild it from the repository.

### 5.1 Unitree

MuJoCo models: https://github.com/unitreerobotics/unitree_mujoco

BSD-3-Clause. Folders under `unitree_robots/` checked on `main`: `g1`, `h1`, `h1_2`, `h2`, `r1`, plus the quadrupeds and wheeled robots `a2`, `as2`, `b2`, `b2w`, `go2`, `go2w`.

ROS descriptions and more meshes: https://github.com/unitreerobotics/unitree_ros

Also BSD-3-Clause. This tree mixes humanoid and quadruped descriptions. G1 hand meshes and a `g1_d_description` are present. It does not contain G1 or H1 SolidWorks or STEP. Product mass, height, and payload belong on Unitree’s product pages, not in these repositories, and they are not copied here.

Qmini is the exception inside Unitree and is covered in section 3.5.

### 5.2 Fourier GR-1, GR-2, and the hand

https://github.com/FFTAI/Wiki-GRx-Models

GPL-3.0. URDF checked in the tree includes `GRX/GR1/gr1t1`, `gr1t2`, legacy `GR1T1` and `GR1T2`, and `Dexterous_hand/fourier_hand_6dof` left and right. A separate repository, https://github.com/FFTAI/Wiki-GRx-MJCF, is a URDF-to-MJCF converter, not the model set. Fourier N1 URDF and MJCF are indexed by `robot_descriptions.py` under Apache-2.0. Confirm that package’s own repository before use. No Fourier STEP set was in `Wiki-GRx-Models`.

### 5.3 Booster T1, K1, T2

https://github.com/BoosterRobotics/booster_assets

BSD-3-Clause. `robots/T1` contains `T1_23dof.urdf`, `T1_29dof.urdf`, `T1_locomotion.urdf`, matching MJCF, and `meshes/`. `robots/K1` and `robots/T2` are sibling descriptions. Example motions live under `motions/`. No STEP.

### 5.4 PND Adam

https://github.com/pndbotics/pnd_models

Variants in the root: `adam_lite`, `adam_lite_agx`, `adam_standard`, `adam_sp`, `adam_sp_agx_ir`, `adam_u`, `adam_inspire`. `adam_lite` contains `adam_lite.urdf`, `adam_lite.xml`, `meshes/`, and `scene.xml`. The repository licence is unset. Read `adam_license.txt` in the tree before copying a mesh.

### 5.5 ROBOTIS AI Worker and OP3

AI Worker: https://github.com/ROBOTIS-GIT/ai_worker

Apache-2.0. ROS 2 workspace with `ffw_description` for the URDF, plus bringup, MoveIt, and teleop. This is a product description, not an open manufacturing CAD set.

OP3: https://github.com/ROBOTIS-GIT/ROBOTIS-OP3

Apache-2.0 ROS packages for the older hobby humanoid. A MuJoCo description is indexed separately by `robot_descriptions.py`. The CAD release for OP3 is not this repository. ROBOTIS publishes manuals on https://emanual.robotis.com/.

### 5.6 iCub

https://github.com/robotology/icub-models

Official URDF and SDF. CC BY-SA 4.0. Models are named robots (`iCubGazeboV2_5`, `iCubGazeboV2_7`, `iCubWaterloo11`, and others). The URI pattern is `package://iCub/robots/<name>/model.urdf`. Some Gazebo variants inflate damping and inertia so ODE will run. Those inertias are not measured hardware masses. The repository does not include the SolidWorks source.

### 5.7 Reachy 2

https://github.com/pollen-robotics/reachy2_core

Apache-2.0 ROS 2 workspace. `reachy_description` is the URDF, meshes, and xacro. `reachy_gazebo` is the simulator. An older 2021 description lives at https://github.com/pollen-robotics/reachy_description (Foxy-era). Neither repository is a STEP dump of the current robot.

### 5.8 InMoov-derived URDF

https://github.com/Lucy-Robotics/inmoov_urdf

GPL-3.0 for the package code. The README attributes the InMoov-derived meshes to Gael Langevin under CC BY-NC 4.0, and keeps the original STL set, an `InMoov.urdf`, and a PDF under `archive/`. The package targets ROS 2 Jazzy. Non-commercial mesh terms rule it out as a donor for this project’s CAD.

### 5.9 LimX TRON1

https://github.com/limxdynamics/tron1-robot-description

ROS description package. Top level is `pointfoot` and `wheellegged`, so these are lower-body platforms, not a 20-plus-DOF humanoid with arms. MuJoCo and the low-level SDK sit in https://github.com/limxdynamics/tron1-mujoco-sim. An Isaac Lab locomotion extension is https://github.com/limxdynamics/tron1-rl-isaaclab (Apache-2.0). Use these when the question is “how did LimX package a biped URDF”, not when the question is “where is a full humanoid STEP file”.

### 5.10 A package index

https://github.com/robot-descriptions/robot_descriptions.py

This is not a robot. It is a catalogue of description packages already converted for MuJoCo and other loaders. Humanoid rows checked in the README include Adam Lite, Berkeley Humanoid, Booster T1, Unitree G1, H1, H1_2, Fourier GR-1 and N1, ROBOTIS OP3 (MJCF), ToddlerBot, and the toy MuJoCo humanoid. The format and licence columns in that README are a useful cross-check. The files themselves still live in the upstream repositories above.

The MuJoCo humanoid (27 DOF) and the “simple humanoid” (29 DOF) in that table are benchmark mechanisms. They have no mechanical design to copy.

---

## 6. What to open first for a Phase 2 leg study

Order, if the goal is a solid model rather than a walking demo:

1. AGILOped `CAD/AGILOped.STEP`, one file, MIT, a research biped with a full STEP.
2. Asimov 1 `mechanical/ASV1/`, part-level STEP and STL with a URDF beside it, CERN-OHL-S-2.0.
3. Poppy’s 2015 release zip, if the need is a complete SolidWorks assembly of a smaller Dynamixel humanoid.
4. QingLoong STEP and PDF, if the need is shop drawings of a full-size robot. Build a URDF yourself, and do not trust the 2192 mm size line.
5. Pioneer’s URDF and STL, if the need is a 6 DOF leg with published peak torques and an honest gap where the payload should be. The Onshape model is not public.
6. Berkeley Humanoid Lite’s Onshape, if the need is a cheap printable gearbox humanoid and CC BY-SA is acceptable.
7. Unitree or Booster URDF, if the need is a commercial kinematic tree to compare against. Those meshes are not a design to machine.

Skip for HR hardware: ToddlerBot and InMoov meshes (non-commercial), JX1 (no licence, and unbuilt), ERGOS (unproven, hobby servos), K-Bot until the CAD submodule is actually in the clone and the MIT-versus-GPL software line is resolved.

---

## 7. File sheet for every shortlisted robot

Each sheet uses only figures found in that repository or on the manufacturer page linked beside the number. Where a kilogram payload is absent, the sheet says so. An arm load is not a leg payload. Pioneer’s full sheet is section 2. This section does not repeat it.

Raw image links point at the file in the repository so the picture and the CAD stay in the same place.

### 7.1 Asimov 1

![Asimov 1](https://raw.githubusercontent.com/menloresearch/asimov-1/main/assets/asimov-v1.jpg)

| Item | Published value |
| --- | --- |
| Size | 1.2 m, 35 kg, from the repository README |
| Actuated DOF | 25: 6 per leg, 5 per arm, waist yaw, 2 in the neck |
| Structure | 7075 aluminium and MJF PA12 |
| Payload | Not stated in the README |
| Licence | CERN-OHL-S-2.0 |

| Kind | Where |
| --- | --- |
| STEP and STL | `mechanical/ASV1/*/FABRICATION/`, split into `ALU_7075` and `MJF_PA12`. 176 fabrication solids were in the tree |
| URDF | `sim-model/asimov_1_25dof/urdf/asimov_1_25dof.urdf` and `sim-model/asimov_1_27dof/urdf/asimov_1_27dof.urdf` |
| MuJoCo | Matching files under each `sim-model/*/xml/` |
| SolidWorks | Not in the repository |
| Other pictures | `mechanical/accessories/display_hands/docs/hands_front.jpg`, `mechanical/accessories/shoes/docs/shoes_onrobot.jpg` |

Docs: https://docs.menlo.ai/asimov/1

### 7.2 JX1

![JX1 left-leg walk plot](https://raw.githubusercontent.com/nickthelegend/thenar-jx1/main/calculations/results/iter2_C_cad_masses/walk_nominal_left_leg.png)

![JX1 assembly step](https://raw.githubusercontent.com/nickthelegend/thenar-jx1/main/docs/assembly/step_01.png)

Nothing in this repository has been built. `docs/final_robot_specification.md` labels every number. The mass line is `ESTIMATED`.

| Item | Value in that spec |
| --- | --- |
| Height, zero pose | 1.230 m, calculated from CAD |
| Mass | 33.61 kg, CAD volume times documented density, plus datasheet actuator masses |
| DOF | 23: legs 12, waist 1, arms 8, neck 2 |
| Leg | Thigh 0.27 m, shin 0.3 m, ankle to sole 0.05 m, hip spacing 0.2 m. Foot 0.21 × 0.095 m |
| Kinematics | Hip yaw–roll–pitch, intersecting. Knee pitch. Two-motor parallel ankle |
| Carried payload | Not stated. The spec is a torque margin against walking, squat, and an edge-of-foot static case |

Actuators in that file, peak / rated, and the requirement peak from `calculations/results/iter2_C_cad_masses/requirements.yaml`:

| Joint | Motor | Peak / rated | Requirement peak |
| --- | --- | --- | --- |
| Hip yaw | RobStride RS06 | 36 / 11 N·m | 55.5 N·m |
| Hip roll | RobStride RS03 | 60 / 20 N·m | 64.6 N·m |
| Hip pitch | RobStride RS04 | 120 / 40 N·m | 119.9 N·m |
| Knee | RobStride RS04 | 120 / 40 N·m | 91.3 N·m |
| Ankle motor | RobStride RS06 | 36 / 11 N·m | 39.1 N·m |

Their own fast-walk case (0.79 m/s) exceeds the hip yaw and hip roll peaks after the 1.5× factor. Nominal walk and squat meet the margins. That is a simulation result, not a measured payload.

| Kind | Where |
| --- | --- |
| SolidWorks | `CAD/`, including `JX1_Robot`, `JX1_LowerBody`, `JX1_UpperBody` assemblies and `.SLDPRT` parts |
| STEP, PDF, STL | `manufacturing/` |
| URDF / xacro | ROS 2 description. The spec says 29 links and 23 revolute joints |
| MuJoCo | Generated from the CAD. The spec’s standing check held within 5.242° |
| Licence | No `LICENSE` file |

### 7.3 ERGOS

![ERGOS render](https://raw.githubusercontent.com/Bryanh002/ERGOS-Dynamic-Humanoid-Platform/main/docs/images/ERGOS-Rendered-images/ERGOS-Rendered-image.png)

![ERGOS architecture](https://raw.githubusercontent.com/Bryanh002/ERGOS-Dynamic-Humanoid-Platform/main/docs/images/Architecture-Diagrams/ERGOS_System_Architecture.png)

| Item | What the repository says |
| --- | --- |
| DOF | 20, 3D-printed, belt-driven Feetech STS servos |
| Payload | Not stated |
| Status | Design V1.4. Walking is the stated goal, not a reported result |
| Licence | MIT |

| Kind | Where |
| --- | --- |
| SolidWorks | `mechanical/ERGOS_V1.4/Assemblies/Final_Robot_Assembly.SLDASM`, plus `Ankle_Assembly_Left.SLDASM`, `Ankle_Assembly_Right.SLDASM`, hip housings, and `mechanical/ERGOS_Tether_V1/` |
| STEP | Exported next to that CAD |
| URDF | Not found in the tree checked on 7 Dec 2026 |
| STL | Printables are part of the mechanical tree; the renders above are PNG, not meshes |

### 7.4 AGILOped

![AGILOped](https://raw.githubusercontent.com/gficht/AGILOped_model/main/AGILOped.png)

Paper: Ficht, Denninger, Behnke, IEEE ICARM 2025, https://arxiv.org/html/2509.09364. Figures below are from that paper, not from a payload test.

| Item | Paper |
| --- | --- |
| Height and mass | 110 cm, 14.5 kg |
| DOF | 10 actuators, 12 joints. Each leg has five joints and four actuators |
| Actuator | 10 × MyActuator RMD X6-40, 18 N·m rated, 40 N·m peak |
| Hip flexion / knee | Table I lists 40 N·m and 80 N·m, and marks both as joint-configuration-dependent |
| Leg mass | Movable leg, excluding hip yaw in the torso, 3.51 kg, of which 1.77 kg is actuators. Shank, ankle, foot, and parallel rods 0.56 kg |
| Payload | Not stated. The paper reports walking, jumping, impact, and get-up |
| Price in the paper | About 6,380 USD without a Jetson, 6,580–8,380 USD with one |
| Licence of the model repo | MIT |

The leg is a hybrid chain. Three hip actuators (yaw, roll, pitch) and one knee actuator sit at the hip. Double four-bar parallelograms set hip, knee, and a passive ankle pitch so the foot stays level with the torso. The foot uses elastic plates and a foaming TPU sole.

| Kind | Where |
| --- | --- |
| STEP | `CAD/AGILOped.STEP` |
| STL | `nimbro_op_model/mesh/nimbro_new/`, including `left_hip_link.STL`, `left_thigh_link.STL`, `left_shank_link.STL`, `left_knee_link.STL`, `left_ankle_link.STL` |
| URDF / xacro | `nimbro_op_model/robots/nimbro_new.urdf` and `nimbro_new.xacro` |
| SolidWorks | Not in the repository |

### 7.5 Unitree Qmini

![Qmini](https://raw.githubusercontent.com/unitreerobotics/Qmini/main/images/Qmini.jpeg)

![Qmini modules](https://raw.githubusercontent.com/unitreerobotics/Qmini/main/images/Qmini_modules.png)

A small 3D-printed biped, not a full-size humanoid with arms. The README says 11 Unitree 8010 motors: 10 for locomotion and 1 in the neck for expansion. Assembly is given as 3–5 hours after printing. The reference computer is a Raspberry Pi 4. Payload is not stated.

| Kind | Where |
| --- | --- |
| STEP | `STEP_file/Qmini_v1_0.STEP.zip`, `STEP_file/Qmini_v2_0.STEP.zip` |
| STL and URDF | `urdf/meshes/*.STL`, `urdf/Qmini.urdf` |
| Drawings | `Qmini_DIY.pdf` |
| SolidWorks | Not in the repository |
| Simulation picture | `images/Qmini_simulation.gif` |

### 7.6 QingLoong / OpenLoong

https://github.com/loongOpen/OpenLoong-Hardware

No render was in the tree. The public files are shop drawings.

The README states 43 DOF, 80 kg, walking at least 5 km/h, payload at least 20 kg, and battery life at least 3 hours. Those are the project’s claims. The same README prints 2192 × 1850 × 300 mm, which is not a standing body size. Do not use that line as the robot’s height.

| Kind | Count checked on `main` |
| --- | --- |
| STEP | 226, under `QingLoong V2.5/`, including waist, chest, head, and leg parts |
| PDF drawings | 329 |
| URDF, STL, SolidWorks | None found |

Example path: `QingLoong V2.5/en/QingLoong V2.5 - 3D File/TA00-03-00-Waist Component - 3D File/TA00-03-0001-Waist Bracket1.STEP`. SPDX is unset.

### 7.7 Poppy Humanoid

![Poppy Humanoid](https://raw.githubusercontent.com/poppy-project/poppy-humanoid/master/doc/img/poppy-humanoid-github.jpg)

25 Robotis Dynamixel actuators, 3D-printed structure. The README’s build cost is about 8,000–9,000 USD, about 60% of it the actuators. Hardware is CC BY-SA. Software is GPL v3. Payload is not stated in the README. Joint torque is whatever Dynamixel is fitted, not a CubeMars-class leg.

| Kind | Where |
| --- | --- |
| URDF | `hardware/URDF/robots/Poppy_Humanoid.URDF` |
| SolidWorks, STEP, Parasolid, STL | Release https://github.com/poppy-project/poppy-humanoid/releases/tag/Official_1.0_Hardware_release |
| SolidWorks zip | `Poppy_Humanoid_Solidworks_full_model.zip`, 257.5 MB |
| STEP | `Poppy_Humanoid.STEP`, 180 MB |
| Parasolid | `Poppy_Humanoid.x_b`, 45.5 MB |
| Print STL | `STL_3D_printed_parts.zip`, 42.6 MB |

Git LFS copies downloaded from the web UI of the source tree are empty. Use the release.

### 7.8 Berkeley Humanoid Lite

Paper: https://arxiv.org/pdf/2504.17249. The asset repository has STL and URDF, not a PNG of the whole robot.

| Item | Paper |
| --- | --- |
| Height and mass | 0.8 m, 16 kg |
| Arms | 5 DOF each, plus grippers, in the manipulation section |
| Actuators | Two 3D-printed cycloidal sizes, 6512 and 5010, direct drive, no extra linkages |
| Supply and computer | 24 V in the actuator tests. Intel N95 in the torso. 6S 4000 mAh pack, about 30 minutes, or a tether |
| Payload | Not stated |
| Adult-scale variant | Figure 5 of the paper lengthens the legs with carbon-fibre tube and draws a 7 DOF leg. That is an alternate layout, not the default Lite |

| Kind | Where |
| --- | --- |
| STL | `data/robots/berkeley_humanoid/berkeley_humanoid_lite/meshes/`, including `leg_left_ankle_pitch_visual.stl` and the arm links |
| URDF | `.../urdf/berkeley_humanoid_lite.urdf` |
| MJCF and USD | Same asset tree. Export scripts call onshape-to-robot |
| Parametric CAD | Public Onshape, linked from https://berkeley-humanoid-lite.gitbook.io/docs/releases with the BOM and the print files |
| SolidWorks | Not in the git tree |
| Licence | Assets CC BY-SA 4.0. Code in the parent repo is MIT |

Code repository: https://github.com/HybridRobotics/berkeley-humanoid-lite

### 7.9 ToddlerBot

![ToddlerBot](https://raw.githubusercontent.com/hshi74/toddlerbot/main/docs/_static/banner.png)

Project page: https://toddlerbot.github.io/. The README does not state a height or a total mass.

| Item | Project page |
| --- | --- |
| Active DOF | 30: 7 per arm, 6 per leg, 2 in the neck, 2 in the waist |
| Hands | Compliant palm or a parallel-jaw gripper |
| Lift test | 1,484 g, described as 40% of total weight, added as screws in a printed cup until the robot fell |
| Walk endurance | 19 minutes before overheating affected stability, on the walking policy they report |
| Payload as a rated specification | Not published. The 1,484 g figure is that one test |

| Kind | Where |
| --- | --- |
| Onshape | https://cad.onshape.com/documents/565bc33af293a651f66e88d2 |
| STL | MakerWorld https://makerworld.com/en/models/1733983 and the design files covered by the README licence |
| URDF and MJCF | In https://github.com/hshi74/toddlerbot |
| SolidWorks | Not in the repository |
| Licence | Code MIT. Design, including Onshape and STL, CC BY-NC-SA |

### 7.10 K-Bot

![K-Bot](https://raw.githubusercontent.com/kscalelabs/kbot/main/assets/pics/e.webp)

https://github.com/kscalelabs/kbot. Public alpha. The README does not state height, mass, DOF, or payload. Do not fill those from a third-party table.

| Kind | What was in the root tree |
| --- | --- |
| Pictures | `assets/pics/a.webp` through `f.webp` |
| Hardware licence | `LICENSE-HW`, CERN-OHL-S, which the README also states |
| Software licence | `LICENSE` is detected as MIT. The README also says GPL v3 unless a file says otherwise. Read both |
| STEP / STL / URDF / SolidWorks | Not in the root. `mechanical/` is a README. Submodules in `.gitmodules` are `kos-kbot`, `ksim-kbot`, and `kbot-inference` |

### 7.11 Unitree G1, H1, H1-2, H2, and R1

These repositories ship URDF and meshes. They do not ship SolidWorks or STEP. The numbers are from the Unitree pages linked in the table, read on 7 Dec 2026. “Arm maximum load” is the phrase Unitree uses. None of these pages states a separate leg payload in kilograms.

![G1 29 DOF model](https://raw.githubusercontent.com/unitreerobotics/unitree_mujoco/main/unitree_robots/g1/images/g1_29dof.png)

![H1 model](https://raw.githubusercontent.com/unitreerobotics/unitree_mujoco/main/unitree_robots/h1/H1.png)

![H1-2 model](https://raw.githubusercontent.com/unitreerobotics/unitree_mujoco/main/unitree_robots/h1_2/h1_2.png)

| Model | Page | Size and mass | Leg | Torque the page states | Arm load the page states |
| --- | --- | --- | --- | --- | --- |
| G1 | https://www.unitree.com/g1 | 1320 × 450 × 200 mm standing, about 35 kg with battery | 6 DOF. Thigh + calf 0.6 m. Knee 0–165°. Hip P ±154°, R −30 to +170°, Y ±158° | Knee maximum 90 N·m on G1, 120 N·m on G1 EDU | About 2 kg on G1, about 3 kg on G1 EDU |
| H1 | https://www.unitree.com/h1 | About 180 cm, about 47 kg. Thigh and calf 400 mm each | 5 DOF: hip × 3, knee, ankle × 1 | Knee about 360 N·m, hip about 220 N·m, ankle about 59 N·m | Not stated. Arm joint torque about 75 N·m |
| H1-2 | same page | About 178 cm, about 70 kg. Total 27 DOF | 6 DOF: hip × 3, knee, ankle × 2 | Knee about 360 N·m, hip about 220 N·m, ankle about 75 × 2 N·m | Peak about 21 kg, rated about 7 kg |
| H2 | https://www.unitree.com/H2/ | 1820 × 456 × 218 mm, about 70 kg. 31 DOF. Thigh + calf 1045 mm | 6 DOF | Maximum leg-joint torque 360 N·m | Peak about 15 kg, rated about 7 kg |
| R1 | https://support.unitree.com/home/en/R1_developer | 1230 × 357 × 190 mm standing, about 27 kg (about 29 kg on Basic and EDU) | 6 DOF. Lower + upper leg 0.6 m | Not stated on that page | About 3–5 kg |

G1 total DOF is 23 on the base model and 23–43 on EDU, which adds a 7 DOF three-finger hand and optional waist and wrist axes. Waist on the base G1 is 1 DOF.

| Kind | Where |
| --- | --- |
| MuJoCo | https://github.com/unitreerobotics/unitree_mujoco under `unitree_robots/g1/` (`g1_23dof.xml`, `g1_29dof.xml`), `h1/h1.xml`, `h1_2/h1_2_handless.xml`, `h2/h2_mujoco.xml`, `r1/` |
| More pictures | `unitree_robots/g1/images/g1_23dof.png`, `g1_29dof_with_hand.png`, `g1_dual_arm.png` |
| ROS URDF and STL | https://github.com/unitreerobotics/unitree_ros |
| Licence | BSD-3-Clause on both repositories |
| SolidWorks, STEP | Not in these trees |

### 7.12 Fourier GR-1, and the later GR-2 / GR-3 pages

![GR-1 T1 URDF render](https://raw.githubusercontent.com/FFTAI/Wiki-GRx-Models/master/pictures/gr1t1_model.png)

![GR-1 T2 URDF render](https://raw.githubusercontent.com/FFTAI/Wiki-GRx-Models/master/pictures/gr1t2_model.png)

The git repository is URDF and STL. Licence GPL-3.0. No SolidWorks and no STEP were in `Wiki-GRx-Models`.

| Kind | Path |
| --- | --- |
| GR-1 URDF | `GRX/GR1/gr1t1/urdf/`, `GRX/GR1/gr1t2/`, and `GR1_legacy/GR1/GR1T1/`, `GR1T2/` |
| Hand | `Dexterous_hand/fourier_hand_6dof/urdf/fourier_left_hand_6dof.urdf` and the right-hand file. Meshes are STL |
| MJCF converter | https://github.com/FFTAI/Wiki-GRx-MJCF converts a URDF. It is not the model set |

GR-2 and GR-3 numbers below are from Fourier’s own pages, not from that git tree. A URDF for those two was not in `Wiki-GRx-Models` at this check. Both call the load a single-arm payload.

| Model | Source | Size and mass | Legs | Load and torque |
| --- | --- | --- | --- | --- |
| GR-2 | https://www.fftai.com/pdf/en/gr2.pdf | 1750 × 552 × 275 mm, about 63 kg. Up to 53 actuators with the 12 DOF hand | 6 DOF. Lower limb 465 + 378 mm. Hip pitch ±150°, roll −34° to 90°, yaw −40° to 90°. Knee −5° to 135° | Single-arm about 3 kg. Hip maximum torque listed as 436 N·m |
| GR-3 | https://support.fftai.com/en/gr3/getting-started/general-information | 1642 × 552 × 292 mm, about 71 kg, up to 55 actuators | 6 DOF. Lower + upper leg 425 + 408 mm | Single-arm about 3 kg. Maximum joint peak torque 440 N·m |

### 7.13 Booster T1, K1, and T2

https://github.com/BoosterRobotics/booster_assets. BSD-3-Clause. No PNG, no STEP, and no SolidWorks in the tree. Payload is not in the repository.

| Kind | Path |
| --- | --- |
| T1 URDF | `robots/T1/T1_23dof.urdf`, `T1_29dof.urdf`, `T1_locomotion.urdf` |
| T1 MuJoCo | `T1_23dof.xml`, `T1_23dof_parallel.xml`, `T1_locomotion.xml` |
| T1 STL | `robots/T1/meshes/` |
| K1 | `robots/K1/K1_22dof.urdf`, `K1_locomotion.urdf`, and STL named `Left_Hip_Pitch.STL`, `Left_Hip_Roll.STL`, `Left_Hip_Yaw.STL`, `Left_Shank.STL`, `Left_Foot.STL`, plus the ankle cross and crank links |
| T2 | `robots/T2/` |
| Motions | `motions/` |

### 7.14 PND Adam

![Adam Lite](https://raw.githubusercontent.com/pndbotics/pnd_models/main/adam_lite/imgs/adam_lite.png)

Wiki, updated 2025-12-03: https://wiki.pndbotics.com/en/robot/humanoid_robot/. The wiki does not state a carried payload in kilograms. It does state joint torque limits.

| Model | Height | Mass | Total DOF | Legs |
| --- | --- | --- | --- | --- |
| Adam Lite | 1.67 m | 60 kg | 25 | 6: hip × 3, knee, ankle × 2 |
| Adam Standard | 1.67 m | 61 kg | 29 | same 6 |
| Adam SP | 1.67 m | 62 kg | 41 | same 6 |
| Adam Pro | 1.67 m | 63 kg | 43 | same 6 |

The same table lists knee about 340 N·m, hip about 340 N·m, ankle about 46 N·m, and arm about 60 N·m, for every column. Walking speed is given as 1.5 m/s maximum. Battery 1172 W·h, 46.2 V, 25 A. Waist is 3 DOF on all four. Lite arms are 5 DOF and use a spherical hand. Standard arms are 7 DOF. SP and Pro add a dexterous hand.

Adam Lite joint actuators and limits from that page:

| Joint | Actuator | Limit |
| --- | --- | --- |
| Hip pitch | PND-130A-7F-7-P | ±2.2276 rad |
| Hip roll | PND-80-20-50-S | +1.6581 to −0.7854 rad |
| Hip yaw | PND-60-17-30-S | ±0.8290 rad |
| Knee | PND-130-7F-P | +2.4435 to 0 rad |
| Ankle pitch | PND-50-6F5S-P | +0.4276 to −1.0472 rad, linked |
| Ankle roll | PND-50-6F5S-P | ±0.4887 rad, linked |

| Kind | Where |
| --- | --- |
| URDF and MJCF | `adam_lite/adam_lite.urdf`, `adam_lite/adam_lite.xml`, and the same pattern under `adam_standard`, `adam_sp`, `adam_u`, `adam_inspire`, `adam_lite_agx`, `adam_sp_agx_ir` |
| Meshes | DAE, for example `adam_inspire/meshes/anklePitchLeft.dae`. 494 mesh, URDF, and xacro paths were in the tree |
| Pictures | `adam_lite/imgs/adam_lite.png`, `adam_standard/imgs/adam_standard.png`, `adam_sp/imgs/adam_sp.png` |
| SolidWorks, STEP | Not in the repository |
| Licence | Unset on the repo. Read `adam_license.txt` |

### 7.15 ROBOTIS AI Worker

https://github.com/ROBOTIS-GIT/ai_worker. Apache-2.0. This is a wheeled upper body, not a biped. `ffw_description` contains follower xacro for several `ffw_bg2`, `ffw_bh5`, `ffw_sg2`, and `ffw_sh5` revisions, plus `w1_follower` and `w2_follower`. Meshes include `arm_l_link1.stl` through `arm_l_link7.stl`, the matching right arm, `head_link1.stl`, `head_link2.stl`, and swerve-base STL under `meshes/common/follower/ffw_swerve/`. No SolidWorks, no STEP, and no leg payload, because there is no leg. 187 mesh and xacro paths were in the tree. No PNG render was in the tree.

OP3, the older hobby humanoid, is a different repository: https://github.com/ROBOTIS-GIT/ROBOTIS-OP3. That tree is ROS packages, not this CAD set.

### 7.16 iCub

https://github.com/robotology/icub-models. CC BY-SA 4.0. No PNG and no STEP or SolidWorks. Meshes are DAE.

Leg meshes include `iCub/meshes/dae/l_hip_1.dae`, `l_hip_2.dae`, `l_hip_3.dae`, `l_upper_leg.dae`, `l_lower_leg.dae`, `l_ankle_1.dae`, `l_ankle_2.dae`, and `l_foot.dae`, with right-side copies. 340 DAE and model files were in the tree.

URDF pattern: `package://iCub/robots/<name>/model.urdf`. Names include `iCubGazeboV2_5`, `iCubGazeboV2_7`, and `iCubWaterloo11`. The Gazebo variants increase some damping and inertia so ODE will run. Those inertia values are not weighed masses. Payload is not in the repository README.

### 7.17 Reachy 2

https://github.com/pollen-robotics/reachy2_core. Apache-2.0. Default branch `develop`. No PNG, no STL, no STEP, and no SolidWorks in the tree that was listed. Meshes are DAE.

| Kind | Path |
| --- | --- |
| Visual meshes | `reachy_description/meshes/torso_visual.dae`, `upper_arm_visual.dae`, `forearm_visual.dae`, `head_visual.dae`, `mobile_base_visual.dae` |
| URDF | `reachy_description/urdf/arm.urdf.xacro` and the gripper xacro |
| Base | `mobile_base_visual.dae`. This description is an upper body on a mobile base, not a biped leg |

The 2021 description is a separate repository, https://github.com/pollen-robotics/reachy_description. A kilogram payload was not read from either repository.

### 7.18 InMoov-derived URDF

https://github.com/Lucy-Robotics/inmoov_urdf. No PNG in the tree. 592 STL, DAE, and URDF paths were counted.

| Kind | Where |
| --- | --- |
| Original STL | `archive/meshes/stl/` |
| URDF | Package `inmoov_urdf`, ROS 2 Jazzy, with xacro and DAE for the description used by Lucy |
| SolidWorks, STEP | Not in this repository |
| Licence | Package code GPL-3.0. The README attributes the InMoov-derived meshes to Gael Langevin under CC BY-NC 4.0 |

### 7.19 LimX TRON1

![TRON1 point-foot](https://raw.githubusercontent.com/limxdynamics/tron1-robot-description/master/docs/images/pf.png)

![TRON1 sole](https://raw.githubusercontent.com/limxdynamics/tron1-robot-description/master/docs/images/sf.png)

This is a lower-body platform. The description repo’s top level is `pointfoot` and `wheellegged`. It is not a full humanoid STEP set, and the README that was opened does not state a payload.

| Kind | Where |
| --- | --- |
| Pictures | `docs/images/pf.png`, `sf.png`, `wf.png`, `wl.png`, `hero.png` |
| STL and URDF | `pointfoot/PF_P441A/meshes/` (`abad`, `hip`, `knee`, `foot`, both sides) and `pointfoot/PF_P441A/urdf/robot.urdf` |
| xacro | `pointfoot/PF_P441A/xacro/leg.xacro` and `robot.xacro`. `PF_P441B` repeats the set |
| Count | 209 STL, URDF, and xacro paths |
| SolidWorks, STEP | Not in the paths listed |
| MuJoCo | https://github.com/limxdynamics/tron1-mujoco-sim |
| Isaac Lab | https://github.com/limxdynamics/tron1-rl-isaaclab |

### 7.20 The description index

https://github.com/robot-descriptions/robot_descriptions.py is a catalogue, not a robot. Its humanoid table names Adam Lite, Berkeley Humanoid, Booster T1, Unitree G1, H1, and H1_2, Fourier GR-1 and N1, ROBOTIS OP3 as MJCF, and ToddlerBot, each with a format and a licence. Use it to find a loader. Use the sheets above for the files.

---

## 8. History

| Version | Date | Notes |
| --- | --- | --- |
| 0.1 | 2026-12-07 | Pioneer mechanical design, the missing SolidWorks tree, leg torques and estimated masses, and the other public humanoid file sets checked the same day |
| 0.2 | 2026-12-07 | A file sheet for every shortlisted robot: picture, published size and load, and the SolidWorks, STEP, STL, URDF, and MuJoCo paths |
