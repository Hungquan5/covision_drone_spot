````md
# UAV + SpotMicro CoVision Project — Development Phase 1
## ROS2 + Gazebo Integration First (No AI Yet)

---

# 1. Project Goal

This phase focuses on building a stable robotic infrastructure before adding AI.

Main objective:

- Build a cooperative drone + quadruped simulation
- Use ROS2 and Gazebo
- Hardcode simple behaviors first
- Ensure communication pipeline is stable
- Create reusable architecture for future AI systems

---

# 2. Why Start Without AI

Most robotics projects fail because:
- AI added too early
- middleware unstable
- communication unclear
- debugging impossible

Correct order:

```text
Simulation
→ Communication
→ Control
→ Coordination
→ Mapping
→ AI
````

The system foundation is more important than intelligence at the beginning.

---

# 3. System Overview

```text
                ┌───────────────────┐
                │      DRONE        │
                │  Global Observer  │
                └────────┬──────────┘
                         │
                  ROS2 Topics/TF
                         │
 ┌───────────────────────┴───────────────────────┐
 │                                               │
 │              Shared World Model               │
 │                                               │
 │ map / tf / poses / occupancy grid / commands  │
 │                                               │
 └───────────────────────┬───────────────────────┘
                         │
                ┌────────┴─────────┐
                │   SPOTMICRO      │
                │ Local Executor   │
                └──────────────────┘
```

---

# 4. Technology Stack

| Component     | Choice                     |
| ------------- | -------------------------- |
| OS            | Ubuntu 22.04               |
| Middleware    | ROS2 Humble                |
| Simulator     | Gazebo Fortress / Harmonic |
| Visualization | RViz2                      |
| Build System  | colcon                     |
| Language      | Python + C++               |
| Physics       | Ignition Physics           |

---

# 5. Repository Structure

```text
covision_system/
│
├── src/
│   ├── drone_pkg/
│   ├── spotmicro_pkg/
│   ├── shared_msgs/
│   ├── world_pkg/
│   ├── navigation_pkg/
│   ├── coordination_pkg/
│   └── launch_pkg/
│
├── models/
├── worlds/
├── configs/
├── scripts/
└── docs/
```

---

# 6. Development Roadmap

---

# Stage 1 — ROS2 Foundation

## Objective

Learn ROS2 communication and robot architecture.

---

## Need To Learn

### Core Concepts

* Nodes
* Topics
* Services
* Actions
* TF tree
* Launch files
* Lifecycle nodes

---

## Must Practice

* Publish robot pose
* Subscribe to command topics
* Broadcast transforms
* Simulate sensors
* Create launch systems

---

# Stage 2 — SpotMicro Simulation

## Objective

Spawn and control quadruped in Gazebo.

---

## Tasks

### A. Import Robot

Use:

* URDF
* Xacro

---

### B. Simulate Sensors

* IMU
* LiDAR
* Camera

---

### C. Add Controllers

Using:

* ros2_control
* joint_state_broadcaster
* velocity controllers

---

## First Hardcoded Behaviors

### Forward Movement

```python
if target_x > current_x:
    move_forward()
```

---

### Obstacle Avoidance

```python
if lidar_front < threshold:
    rotate_left()
```

No AI yet.

Only:

* finite state machine
* rule-based control

---

# Stage 3 — Drone Simulation

## Objective

Drone acts as global observer.

---

## Recommended Stack

### Option 1

PX4 + Gazebo

### Option 2

Simple quadrotor plugin

---

## Drone Features

### Patrol Waypoints

```python
waypoints = [
    (0,0,5),
    (5,0,5),
    (5,5,5)
]
```

---

## Drone Responsibilities

Publish:

* drone pose
* robot position
* global waypoint
* obstacle alerts

---

# Stage 4 — Shared Coordinate System

## Objective

Ensure all robots share same spatial understanding.

---

## TF Tree

```text
map
 ├── drone_base
 └── spot_base
```

---

## Important Knowledge

Learn:

* map frame
* odom frame
* base_link
* sensor frames
* tf2 transforms

---

## Common Robotics Problem

Many robotics bugs come from:

* incorrect transforms
* rotated frames
* inconsistent coordinates

This stage is critical.

---

# Stage 5 — Drone + Spot Communication

## Objective

Drone guides SpotMicro.

---

## Communication Topics

### Drone Publishes

```text
/drone/global_target
/drone/robot_position
/drone/obstacle_alert
```

---

### SpotMicro Publishes

```text
/spot/status
/spot/current_pose
/spot/local_obstacle
```

---

## Example Logic

### Drone Side

```python
if robot_far_from_goal:
    publish_new_waypoint()
```

---

### Spot Side

```python
follow_waypoint()
```

---

# Stage 6 — Shared Mapping

## Objective

Create collaborative environment understanding.

---

## First Version

Use:

* static obstacles
* simple occupancy grid

Drone:

* knows full environment

Spot:

* only local sensing

This creates:

* global-local collaboration

---

## Future Upgrade

Later add:

* SLAM
* semantic mapping
* dynamic obstacle updates

---

# Stage 7 — Cooperative Behaviors

Combine all components.

---

# Scenario 1 — Search and Navigate

Drone:

* sees target
* sends waypoint

Spot:

* walks to target

---

# Scenario 2 — Obstacle Warning

Drone:

* detects blocked route

Spot:

* reroutes locally

---

# Scenario 3 — Drone Follow

Drone:

* tracks SpotMicro from sky

Spot:

* executes mission

---

# 7. Important Knowledge Areas

---

# Robotics

Need to learn:

* kinematics
* quadruped gait
* PID control
* sensor fusion
* SLAM
* path planning

---

# ROS2

Important topics:

* QoS
* tf2
* rosbag
* DDS communication
* launch systems

---

# Simulation

Need:

* Gazebo plugins
* physics tuning
* collision systems
* sensor simulation

---

# Navigation

Later learn:

* Nav2
* A*
* RRT
* frontier exploration

---

# 8. Recommended Development Timeline

---

## Week 1

ROS2 basics

---

## Week 2

Spawn SpotMicro

---

## Week 3

Basic walking control

---

## Week 4

Spawn drone

---

## Week 5

Coordinate transforms

---

## Week 6

Drone + Spot communication

---

## Week 7

Shared occupancy map

---

## Week 8

Cooperative navigation

---

# 9. Recommended First Environment

Keep simulation simple.

---

## Good First World

```text
Flat terrain
+ walls
+ boxes
+ simple obstacles
```

---

## Avoid Initially

Do NOT start with:

* forests
* stairs
* crowds
* uneven terrain
* complex physics

---

# 10. Minimal System Inputs/Outputs

---

# SpotMicro

## Inputs

* IMU
* LiDAR

---

## Outputs

* cmd_vel
* gait commands

---

# Drone

## Inputs

* GPS
* IMU
* downward camera

---

## Outputs

* waypoint commands

---

# 11. Future AI Expansion

After infrastructure stable.

---

# Phase 2

Add:

* object detection
* segmentation
* tracking

---

# Phase 3

Add:

* reinforcement learning
* autonomous planning
* world models

---

# Phase 4

Add:

* collaborative reasoning
* multi-agent intelligence
* embodied AI systems

---

# 12. First Major Milestone

The first successful system should achieve:

```text
Drone patrols overhead
↓
Drone sends waypoint
↓
SpotMicro walks there
↓
Spot avoids obstacle
↓
Both visible in RViz + Gazebo
```

If this works:

* architecture is stable
* communication works
* simulation pipeline correct

This is more important than AI at the beginning.

---

# 13. Recommended Learning Resources

---

## ROS2

* ROS2 Humble Documentation
* Articulated Robotics tutorials

---

## Gazebo

* Gazebo Harmonic tutorials

---

## PX4

* PX4 SITL documentation

---

## Quadruped Robotics

* SpotMicro open-source projects

---

# 14. Final Strategy

Correct development order:

```text
Simulation
→ Stable communication
→ Rule-based behavior
→ Shared mapping
→ Cooperative navigation
→ AI perception
→ Planning
→ Multi-agent intelligence
```

Avoid:

```text
AI first
→ unstable system
→ debugging nightmare
```

This project is fundamentally:

* distributed robotics
* collaborative perception
* embodied navigation
* hierarchical world understanding

```
```
