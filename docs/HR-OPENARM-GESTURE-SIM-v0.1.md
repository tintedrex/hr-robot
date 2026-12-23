# OpenArm 2.0 Arm Gesture Simulation

| Field | Value |
| --- | --- |
| Document ID | HR-OPENARM-GESTURE-SIM |
| Version | 0.1 |
| Status | Other document. Not part of the requirement set |
| Authors | Amina and Zuha |
| Source | OpenArm 2.0 Arm Gesture Simulation |
| Target | OpenArm 2.0 bimanual simulation in RViz with MoveIt 2 |

## 1. Introduction

This document describes our task: simulating arm gestures on the OpenArm 2.0 bimanual (two-arm) robot. All of the work was done in simulation using RViz with MoveIt 2. We created gestures for the arms and built a control dashboard so that the simulation and the saved gestures can be run from one window.

## 2. Objectives

- Simulate arm gestures on the OpenArm 2.0 model.
- Create three gestures: Hi (wave), Thumbs Up and Handshake.
- Build a dashboard to start and stop the simulation, run saved gestures and use system controls.

## 3. Tools Used

| Tool | Purpose |
| --- | --- |
| ROS 2 | Framework that connects the robot software components |
| MoveIt 2 | Motion planning and execution for the arms |
| RViz | 3D visualisation of the robot and its motion |
| Python | Dashboard application (`openarm_gui.py`) |

The RViz configuration used is `openarm_bimanual_moveit_config/config/openarm_v2.0/moveit.rviz`.

## 4. Gestures

The screenshots below show the robot in RViz. The blue arms are the interactive MoveIt markers in a resting, arms-down position. The dark grey arm shows the gesture motion of the arm on the left side of the screen.

### 4.1 Hi (Wave)

The arm is raised and stretched out to the side to greet someone. It is saved in the dashboard as **Wave Hi**.

![Figure 1: Hi (wave) gesture](images/openarm-gesture-sim/hi-wave.png)

### 4.2 Thumbs Up

The arm is folded upward near the shoulder to signal approval. It is saved in the dashboard as **Thumbs Up**. The end effector is a two-finger gripper, so the gesture imitates a thumbs up through the arm pose.

![Figure 2: Thumbs up gesture](images/openarm-gesture-sim/thumbs-up.png)

### 4.3 Handshake

The elbow bends and the forearm moves toward a handshake position. From this camera angle the forearm overlaps the upper arm. It is saved in the dashboard as **Handshake**.

![Figure 3: Handshake gesture](images/openarm-gesture-sim/handshake.png)

## 5. Control Dashboard

The **OpenArm 2.0 Control Dashboard** brings the main operations into one window. It has three tabs at the bottom (Start, Saved Motions and Controls) and a status bar that shows the last executed action.

**Requirement:** all the dashboard tabs work only after the bimanual (both arms) module has been installed.

### 5.1 Running the Dashboard

Open a terminal and run:

```bash
python3 ~/openarm_gui.py &
```

The `&` runs the dashboard in the background, so the terminal stays free for other commands.

### 5.2 Start Tab

- **Start RViz / MoveIt 2** launches the simulation.
- **Stop Simulation** closes it.

![Figure 4: Start tab](images/openarm-gesture-sim/start-tab.png)

### 5.3 Saved Motions Tab

Saved gestures are loaded automatically and each has its own Run button. The list currently shows Handshake, New Gesture, Thumbs Up and Wave Hi.

- **Refresh** reloads the list.
- **+ Add New** is used to add another gesture.

![Figure 5: Saved Motions tab](images/openarm-gesture-sim/saved-motions.png)

### 5.4 Controls Tab

| Button | Use |
| --- | --- |
| Check Active Actions & Controllers | Shows whether the required actions and controllers are running |
| Fix Connection (Restart ROS 2 Daemon) | Restarts the ROS 2 daemon when there are connection problems |
| Open Motions Folder | Opens the folder containing the saved motions |

![Figure 6: Controls tab](images/openarm-gesture-sim/controls-tab.png)

## 6. How to Use the System

1. Run the dashboard command in a terminal.
2. On the Start tab, click **Start RViz / MoveIt 2** and wait for RViz to load.
3. Open the Saved Motions tab.
4. Click the **Run** button of the required gesture and watch the motion in RViz.
5. If something does not respond, use the Controls tab to check the controllers or restart the ROS 2 daemon.
6. When finished, click **Stop Simulation** on the Start tab.

## 7. Running Without the Dashboard

The gestures can also be run directly from two terminals.

### Step 1: Start RViz / MoveIt 2 (Terminal 1)

Open a new terminal (`Ctrl + Alt + T`) and run:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch openarm_bimanual_moveit_config demo.launch.py
```

Verify: RViz2 opens and shows the OpenArm 2.0 robot. Keep this terminal open in the background.

### Step 2: Check the Connection (Terminal 2)

Open a second terminal or a new tab and run:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 action list
```

Verify: the list includes `/right_joint_trajectory_controller/follow_joint_trajectory`.

If the list is empty, run the commands below, wait 2 seconds after the restart, then check again:

```bash
ros2 daemon stop && ros2 daemon start
ros2 action list
```

### Step 3: Run a Gesture (Terminal 2)

Hi (Wave):

```bash
python3 ~/wave_hi.py
```

If the file is saved inside `~/openarm_motions/`, run `python3 ~/openarm_motions/wave_hi.py` instead.

Thumbs Up:

```bash
python3 ~/openarm_motions/thumbs_up.py
```

Handshake:

```bash
python3 ~/openarm_motions/handshake.py
```

Verify: the terminal prints `Sending ... trajectory...`, the right arm performs the gesture in RViz, and the output ends with `... finished!`.

### Shutting Down

1. Terminal 2: nothing needs to be closed. The prompt returns after each gesture finishes.
2. Terminal 1: press `Ctrl + C` to stop RViz and the ROS 2 simulation cleanly.

## 8. Conclusion

We simulated the Hi, Thumbs Up and Handshake gestures on the OpenArm 2.0 model using RViz and MoveIt 2. The dashboard makes these gestures easy to run without typing separate commands each time, and new gestures can be added to it later. A possible next step is testing the gestures on physical hardware, with joint limits and safety checks done first.
