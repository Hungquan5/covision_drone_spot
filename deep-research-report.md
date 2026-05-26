# Executive Summary  
UAV–UGV co-vision systems leverage the complementary strengths of aerial and ground robots to achieve richer situational awareness and mapping than either alone【33†L95-L103】【11†L99-L108】.  A drone (UAV) provides a **global/top-down view** for broad area scanning and strategic planning, while a quadruped (UGV) provides **detailed ground-level perception** and physical interaction.  In practice, the UAV rapidly builds a coarse map of the environment (e.g. using photogrammetry or LiDAR) to identify regions of interest, and the UGV then navigates to those regions for fine inspection or task execution【33†L107-L115】【37†L1283-L1291】. This hybrid approach has proven effective in applications like search-and-rescue and precision agriculture, where UAVs survey wide areas (detecting targets or hazards) and UGVs perform localized tasks (inspect damage, collect samples)【33†L95-L103】【37†L1283-L1291】.  

Modern research emphasizes **shared world models and collaborative SLAM**, where UAVs and UGVs fuse their sensor data into a common map.  For example, Liu *et al.* (2025) demonstrate a distributed SLAM method that aligns UAV and UGV maps via iterative semantic feature matching and graph optimization【18†L74-L83】【18†L95-L100】.  The team data (RGB, LiDAR, IMU, GPS) is merged to produce a consistent 3D map and robust localization across platforms.  Open datasets like GA3T highlight this synergy: a Husky UGV (LiDAR+stereo cameras) and Autel EVO II UAV (RGB+thermal) collected synchronized data in forests to support cross-view perception and mapping【11†L99-L108】【11†L143-L152】.  In summary, co-vision systems embody **hierarchical perception and planning**: high-level (UAV) guidance and coarse mapping, combined with low-level (UGV) detail sensing and interaction, coordinated via shared data and communication. 

# Goals and Use Cases  
- **Enhanced Situational Awareness:** Provide combined aerial/ground views for comprehensive mapping and surveillance. For example, in search-and-rescue the UAV scans for survivors or hazards from above while the UGV approaches for close-up inspection【33†L95-L103】【6†L1188-L1196】.  
- **Efficient Exploration & Mapping:** Cover large areas quickly with the UAV, then send the UGV to map or sample specific locations. In precision agriculture, a UAV may identify stressed plants from above and direct a UGV to collect soil or leaf samples on-site【37†L1283-L1291】【37†L1307-L1315】.  
- **Robust Navigation in Complex Terrain:** Use the UAV’s overview to plan safe paths for the UGV, especially in GPS-denied or obstacle-rich environments. The UGV can trust a pre-built global map for high-level planning and use its own sensors for local obstacle avoidance【33†L107-L115】【8†L781-L790】.  
- **Industrial Inspection:** Inspect infrastructure (bridges, powerlines, buildings) more efficiently by combining aerial imaging with ground-based scanners【37†L1386-L1395】【37†L1397-L1405】. The UAV identifies accessible inspection points; the UGV then maneuvers to those points or supports the UAV (e.g. as a mobile charging station) for prolonged missions.  
- **Surveillance & Security:** Continuously monitor environments by having the UAV patrol wide areas and the UGV respond to anomalies. For instance, UAVs can cover perimeter surveillance while a quadcopter-rover team cooperates to investigate detections.  
- **Emergency Response & Environmental Monitoring:** In wildfires or natural disasters, UAVs detect fire fronts or flood extents, and UGVs can survey on the ground or deploy sensors. Collaborative planning (e.g. path planning in wildfire) benefits from hierarchical assignment of UAV/UGV tasks【6†L1188-L1196】.  

# System Architecture  

```mermaid
flowchart LR
  subgraph Drone["UAV (Drone)"]
    D_sensors[(Cameras, LiDAR, IMU, GPS)]
    D_compute[(Onboard Computer)]
  end
  subgraph SharedMap["Shared World Model"]
    GlobalMap[(3D Map / SLAM Backend)]
    GlobalPlanner[(Global Planner)]
  end
  subgraph UGV["UGV (Quadruped)"]
    G_sensors[(Cameras, LiDAR, IMU, Encoders)]
    G_compute[(Onboard Computer)]
  end
  D_sensors --> D_compute
  G_sensors --> G_compute
  D_compute -->|“UAV -> Map: pose, pointcloud, detections”| GlobalMap
  G_compute -->|“UGV -> Map: pose, pointcloud, observations”| GlobalMap
  GlobalMap -->|“Global plan & targets”| D_compute
  GlobalMap -->|“Global plan & targets”| G_compute
  Drone ---|“Wireless Link”| UGV
```

**Description:** The UAV and UGV each have dedicated sensors (cameras, LiDAR, IMUs, etc.) and onboard processors. Both send their pose and sensor-derived data (e.g. point clouds, images, semantic detections) to a common world model (e.g. a pose-graph SLAM backend or shared occupancy map). The world model fuses data from both agents to maintain a global map. The Global Planner uses this map to assign waypoints or tasks to each robot. Communications (e.g. Wi-Fi, mesh radio) link the two robots for data exchange.  This setup supports **bi-directional flow**: the UAV contributes high-altitude views, the UGV contributes local detail, and each uses the fused map for navigation and planning. 

# Hardware Platforms  

| Platform / Model          | Type        | Weight (kg) | Payload Cap. | Flight Time / Battery | Sensors (built-in)              | Pros                                        | Cons                                      |
|---------------------------|-------------|------------:|-------------|-----------------------|---------------------------------|---------------------------------------------|--------------------------------------------|
| **DJI Matrice 350 RTK**   | Quadcopter  | ~3.9 (airframe) | 2.7 kg     | ~35–55 min (no payload) | IMU, RTK GPS, Obj. Avoidance, Zenmuse payloads | High endurance and payload; enterprise RTK; weather-resistant IP55【29†L5-L8】. | Expensive (~$15–20k); heavy; complex setup. |
| **DJI Mavic 3E / M30T**   | Quadcopter  | ~0.9       | ~0.2 kg     | ~30–40 min             | 4/3″ RGB cam, (thermal on M30T)   | Compact, long flight, built-in precise camera. | Small payload; no LiDAR; less rugged.    |
| **Autel Dragonfish**      | VTOL hybrid | ~6.0       | ~0.5 kg     | >2 hours (fixed-wing)  | IMU, GPS                         | Very long range/endurance (VTOL + fixed wing) | Fixed-wing maneuvering; heavy; costly.    |
| **WingtraOne Gen II**     | VTOL fixed-wing | ~6.5   | 0.6 kg     | ~55 min               | PPK GPS, optional multispectral  | High-endurance mapping; stable photogrammetry | Large takeoff/landing area; pricey.       |
| **Skydio X2**             | Quadcopter  | ~1.3       | 0.27 kg     | ~35 min               | 360° vision (AI), thermal option | Excellent obstacle avoidance (AI); portable. | Payload limited; expensive; corporate SDK. |
| **DJI Matrice 300 RTK**   | Quadcopter  | ~6.3       | 2.7 kg     | ~45 min (no payload)    | Dual IMUs/Baros, 6x vision cams   | Triple payload mount, long flight; enterprise features. | Heavier; pricier; complex. |

| Platform / Model           | Weight (kg) | Max Load (kg) | Locomotion | Onboard Sensors                         | Pros                                           | Cons                                    |
|----------------------------|------------:|--------------:|-----------|------------------------------------------|------------------------------------------------|-----------------------------------------|
| **Boston Dynamics Spot Pro** | ~30       | ~14           | Quadruped | 3D LIDAR (Velodyne), stereo depth cam, IMU | Very robust, proven in field (Scan, GGR projects); extensible payloads【37†L1328-L1336】 | Very high cost (~$74k); closed-source API; heavy. |
| **ANYbotics ANYmal B**      | ~32       | ~15           | Quadruped | 3D LIDAR (Velodyne VLP-16), stereo cam, IMU, GPS | Integrated SLAM software, waterproof; open research platform. | Expensive (~$80k); large and power-hungry. |
| **Unitree A1 / Go1**        | ~10       | ~20           | Quadruped | IMU; (optional RealSense camera)        | Affordable (~$3k–$5k), agile, hackable.        | Limited sensors; precision and durability lower; no built-in LiDAR. |
| **Ghost Robotics Vision 60** | ~30       | ~14           | Quadruped | SWIR thermal camera (MESA), IMU        | Rugged military-grade; advanced sensors.       | Very expensive; not widely available.  |
| **Spot Micro Clones**       | ~2        | ~0            | Quadruped | *DIY* (no built-in sensors)             | Low-cost educational/building project【37†L1330-L1338】. | Extremely limited capability; no real payload. |

*Trade-offs:*  Rotary-wing UAVs (quadcopters) like DJI models excel at vertical takeoff/landing and agile flight, but have lower endurance and payload.  VTOL fixed-wing designs (e.g. Wingtra) offer much longer flight times at the cost of larger form factor.  For ground robots, industrial quadrupeds (Spot, ANYmal) carry heavy sensors (LiDAR, IMU) and tackle rough terrain, while smaller/open units (Unitree) are cheaper and agile but have fewer built-ins.  **Key factors** include payload capacity (for sensors/batteries), autonomy (built-in autonomy vs DIY), and ruggedness (weather-proofing, obstacle avoidance). 

# Sensor Suite  

| Sensor Type  | Example Models / Tech         | Specs / Range              | Purpose                              | Notes                                     |
|--------------|-------------------------------|---------------------------|--------------------------------------|-------------------------------------------|
| **LiDAR (3D)**    | Velodyne VLP-16, Ouster OS1/64, Hesai Pandar | 0.1–100 m range; 300k–2M pts/s | Dense 3D mapping, obstacle avoidance【11†L61-L70】 | Heavy (1–3 kg); power ~10–20W; precise distance. |
| **RGB Camera**    | Sony IMX477 (12.3 MP), FLIR Boson (thermal), Basler 4K cam  | 4K @30fps, global shutter option | High-res imagery (visual inspection); RGB/Thermal imaging | Global shutter avoids motion blur; thermal helps night/heat detection【11†L69-L78】.  |
| **Stereo / RGB-D**| ZED2 (stereo), Intel RealSense D455 | Depth to ~10m; 720p to 4K RGB  | Range sensing (short-medium); 3D reconstruction | Good for indoor/outdoor <10m; fails in bright sun (stereo). |
| **IMU**           | VectorNav VN-100, Xsens MTi  | Gyro/Accel; 200–1000 Hz update  | Attitude estimation, VIO (visual-inertial odometry)  | High-rate fusion with cameras/LiDAR for SLAM. |
| **GNSS / RTK**    | u-blox ZED-F9P RTK kit        | ~1 cm accuracy (RTK enabled) | Absolute localization for both UAV and UGV | Requires base station or network. Essential for outdoor geo-referencing. |
| **Wheel / Joint Encoders** | -                   | -                         | Dead-reckoning on UGV (if wheeled/quadruped) | Useful for leg odometry; must fuse with IMU/LiDAR. |
| **Laser Altimeter** | Garmin LIDAR-Lite        | ~2–40 m                  | Precise altitude (for drone)         | More accurate than barometer; range-limited. |
| **UWB / RF Rangefinders** | Decawave DWM1000      | ~10m real-time ranging    | Relative localization (UGV ↔ UAV)    | For cases where GPS denied; requires anchors/tags. |
| **Thermal / Multispectral** | Teledyne FLIR Tau 2   | 640×512 @30Hz thermal    | Fire/survivor detection; vegetation stress | Expensive; adds weight. |
| **Audio / Gas Sensors** | e.g. gas detector modules | ppm sensitivity        | Hazard detection (fire, gas leaks)   | Specialized missions (e.g. “sniff and stuff”). |

*Recommended Specs:* High-resolution global-shutter RGB cameras (4K, 30+ FPS) for detailed imagery; 3D LiDAR with ≥100m range and >300k points/s for mapping; modern IMUs (200–500 Hz) to tightly integrate motion; and an RTK-capable GNSS (with base station or correction service) for <10cm global accuracy. If working indoors, add ultra-wideband or visual-inertial positioning (VIO). 

# Software Stack  

- **Operating System & Middleware:** Ubuntu 20.04 LTS (or 22.04 LTS) with ROS 2 (e.g. Humble Hawksbill or later) as the robotics middleware. ROS2’s DDS (e.g. Fast-DDS) provides publish/subscribe for multi-robot communication. Real-time kernels (RT-PREEMPT) or frameworks like Micro-ROS may be used for hard real-time on embedded controllers.  
- **Flight Autopilot:** PX4 or ArduPilot for UAV control, with MAVLink and MAVROS/MAVSDK interfaces to ROS2. These handle low-level flight control (stabilization, sensors) and expose high-level commands (waypoints, velocity) to the onboard computer. PX4 v1.14+ supports companion computers via MAVROS on ROS2.  
- **SLAM & Localization:** 
  - *UAV:* Visual-inertial or LiDAR SLAM. Options include RTAB-Map (RGB-D SLAM), ORB-SLAM3 (stereo/RGB-D), VINS-Fusion, or LiDAR-inertial LOAM variants (A-LOAM, Lego-LOAM, LIO-SAM)【18†L74-L83】.  
  - *UGV:* Similar SLAM stack (if UGV also has LiDAR or stereo camera). For rough terrain, 2.5D SLAM (e.g. Google Cartographer 3D or OctoMap-based) can suffice.  
  - *Multi-Robot:* Frameworks like **Kimera-Multi** (distributed metric-semantic SLAM) or the recent Drones (MDPI) method【18†L74-L83】 for cross-domain loop closures. A central map server (e.g. rtabmap_ros in multi-master mode) can merge maps from each robot.  
- **Perception:** Standard libraries (OpenCV, PCL) for image/point-cloud processing. Pretrained neural nets (YOLOv8, Detectron, etc.) for object detection on both drones and UGV cameras. The Segment Anything Model (SAM) or Swin-Transformers for semantic segmentation. Training can use PyTorch or TensorFlow. ROS2 wrappers (ros_ packages) allow integration.  
- **Mapping & World Model:** OctoMap or Voxblox for dense 3D occupancy grids; Voxblox+ ESDF for planning. Semantic maps (identifying objects) can be built with the above detectors. Shared map storage can use Redis or MongoDB (as in ROSPlan) or custom ROS2 graph-server node.  
- **Planning & Control:** 
  - *Local Navigation:* ROS2 Navigation (Nav2) stack for UGV path planning (global A*/graph, local DWA or TEB). For UGV leg control, custom IK or reinforcement-learned policies (like locomotion RL) may run on an onboard unit (e.g. PyTorch C++).  
  - *Global Task Planner:* ROSPlan or BehaviorTree.CPP for mission logic. For complex tasks, Behavior Trees or state machines define sequences (e.g. “scan”, “approach target”, “inspect”). Market-based task allocation or MDP solvers (if tasks have costs) can assign UAV/UGV tasks. The CoPCS approach【26†L223-L232】 suggests learning-based planners (GNNs) for synchronized UAV-UGV planning, but simpler greedy/hybrid planners are common.  
  - *APIs & Tools:* For Spot, the official SDK (REST/LCM); for PX4/Ardupilot, MAVROS interfaces. Use Rviz2 for visualization; QGroundControl or DJI Pilot for UAV telemetry. Git, Docker/Colcon for building packages.  
- **Communication & Networking:** ROS2’s DDS (UDP) is used for inter-robot messages. For cameras and raw data, video streams (e.g. GStreamer or WebRTC) may be used. Standard protocols: 802.11ac Wi-Fi, with UDP/TCP; or specialized (e.g. 900MHz SiK radio for commands). For security, SROS2 (DDS security) or VPN tunnels can encrypt channels.  
- **Simulation Environments:** Gazebo/Ignition (with SITL PX4), NVIDIA Isaac Sim (physically realistic), PyBullet/Flare, or AirSim for drone-in-environment. ROS2-compatible models (Spot, husky, quadcopter) exist. Simulation allows integration testing of SLAM, planning, and multi-robot comms.  

# Data Fusion and Shared World Model  

Efficient fusion of UAV and UGV data is critical. Common approaches include:  
- **Centralized Map Server:** Both robots publish odometry and point-cloud/keyframe data to a central map server (ROS node or external DB). A back-end (e.g. GTSAM) performs joint pose-graph optimization. For example, Liu *et al.* partition the global pose graph and solve distributedly【18†L88-L96】, but conceptually one can run a centralized SLAM back-end that ingests all observations.  
- **Inter-Robot Loop Closures:** When the UAV and UGV observe the same feature or area, detect cross-view loop closures. The 2025 “Drones” paper proposes matching semantic landmarks between air/ground images to compute transformation and refine the fused map【18†L74-L83】【18†L95-L100】. In practice, this may involve feature descriptors (ORB, SuperPoint) plus semantics (class labels) to associate keyframes between robots.  
- **Multi-Sensor Fusion:** Fuse LiDAR+camera+IMU on each robot locally via extended Kalman filters or graph-based factors. Then fuse robot-specific maps. E.g. UGV LiDAR map + UAV camera-based DEM can be merged by aligning terrain features.  
- **Map Merging Methods:** Occupancy grids from each robot can be stitched by aligning coordinate frames (e.g. using GNSS or manual fiducials). Point clouds can be merged by applying estimated poses. Pseudocode for map merging:  
  ```python
  def fuse_local_map(global_map, local_map, local_pose, transform):
      # transform local_map into global frame
      aligned_cloud = transform_pointcloud(local_map, transform*local_pose)
      global_map.insert_point_cloud(aligned_cloud)
      return global_map
  ```  
- **Asynchronous Updates:** Often UAV mapping runs at slower rates (sweeping the sky) while UGV streams data continuously. A practical setup is: UAV updates the global map periodically (e.g. after each hover scan), while UGV sends its local map incrementally. The shared map is updated as data arrives, and TF transforms ensure consistency.  
- **Map Representation:** Choose compact maps to save bandwidth. For instance, share only feature landmarks (SLAM features) or compressed occupancy. Alternatively, use topological or semantic graphs【24†L1430-L1440】. Sparse semantic maps (labeled obstacles) allow the UGV to navigate without constant raw data exchange.  

# Communication  

- **Links & Network:** Use long-range wireless (802.11ac/ax Wi-Fi, 5GHz mesh, or cellular 4G/5G) for high-bandwidth streams (video, point-cloud). A separate low-rate radio (900MHz) can handle telemetry/failsafe. Typical bandwidth needs: HD video (~5–10 Mbps), LiDAR (~15–30 Mbps), telemetry/SLAM updates (<1 Mbps).  Ensure line-of-sight or directional antennas if needed for range.  
- **Protocols:** ROS2 over DDS (typically UDP) is the backbone for data exchange. For UAV command/control, MAVLink (via MAVROS) is used. Use TCP for file transfers or confirmations, UDP for streaming sensor data.  
- **Latency:** Aim for <100 ms round-trip for critical teleop/feedback. Design tasks so UGV autonomy does not require continuous low-latency link (it can wander using local SLAM if comm is lost).  
- **Security:** Encrypt communications if on public spectrum. ROS2 SROS2 provides DDS security (authentication, encryption). VPNs or SSH tunnels can secure channels. Authenticate devices to prevent spoofing.  
- **Robustness:** Support multi-hop or mesh networking if direct UAV⇔UGV range is limited. Plan for occasional disconnections: e.g., if comm drops, each vehicle continues its current task autonomously, and rejoins sync later.  

# Autonomy Levels and Coordination  

- **Autonomy Levels:** The system can operate from tele-operated to fully autonomous. *Tele-op:* UAV/UGV controlled by a human via joystick (with co-vision feedback). *Supervised:* High-level commands (e.g. “scan building”) issued by human, low-level execution by robots. *Full autonomy:* Missions and coordination are handled onboard with minimal human intervention.  
- **Coordination Strategies:**  
  - *Centralized (Master-Slave):* One agent (often UAV or a base station) acts as mission commander, assigning waypoints/tasks to the other. For example, a master node collects detections from the drone and dispatches the UGV to investigate.  
  - *Decentralized:* UAV and UGV each have local planners and negotiate tasks via consensus or message passing. This scales better but is more complex to implement.  
  - *Leader-Follower:* A simple case is the drone as leader: it explores and signals the UGV to follow its path or move to points of interest. The UGV adjusts to the leader’s commands but can avoid obstacles locally.  
  - *Behavior Trees / State Machines:* Define behaviors such as “Explore → Detect → Assign → Investigate → Report”. A behavior tree can manage mission logic with parallel and sequential tasks. Pseudo-code example:  
    ```  
    loop:
      UAV.explore_next_sector()
      if UAV.detects_target():
         UGV.target = UAV.target_location
         UGV.navigate_to_target()
         UGV.inspect_survivor()
         report_results()
      continue until mission complete  
    ```  
- **Task Allocation:** Use simple heuristics or formal methods. For fixed roles (one drone, one rover), usually “drone scouts, rover inspects”. In more complex teams, use auctions or MILP for assign tasks (e.g. multi-UAV/multi-UGV). The CoPCS framework【26†L223-L232】 illustrates learning a synchronized multi-robot scheduler considering energy constraints.  
- **Energy and Recharging:** Account for battery life. Strategies include having UGVs carry extra batteries or charge UAVs on-site【8†L826-L835】, or setting waypoints to land on mobile charging stations.  
- **Failure Modes:** Implement safety behaviors: if drone loses GPS, it hovers and recovers; if UGV is stuck, it stops and alerts. Collision avoidance (e.g. don’t overfly the UGV at low altitude) should be in place.  

# Training and Simulation  

- **Simulators:**  
  - *Gazebo/Ignition (ROS2):* Widely used for multi-robot with physics.  Plugins exist for PX4 SITL (drone) and Spot/ANYmal models (ground). Good for early integration testing.  
  - *NVIDIA Isaac Sim:* High-fidelity physics and vision (optical, LiDAR). Supports Unity/Unreal. Good for photorealistic data collection (useful for training perception networks).  
  - *AirSim:* Specialized for UAV simulation with photorealistic camera output. Can simulate co-robots via modifications.  
  - *PyBullet / CoppeliaSim:* Fast, less realistic, but easy for algorithm prototyping.  
  - *Unity (with ROSBridge):* For custom environments or VR.  
- **Datasets:**  
  - *GA3T Dataset*【11†L61-L70】【11†L143-L152】: A real-world air-ground dataset with synced LiDAR, stereo, RGB, thermal, IMU, GPS in off-road environments. Use it to train/validate perception and map fusion.  
  - *MIDGARD* (CVUT MRS group): indoor multi-robot vision data (less overlap with UAV).  
  - *Arctic or Forest Datasets:* For outdoor off-road scenes (e.g. University of Michigan’s Forest datasets).  
  - *KITTI, EuRoC MAV:* Single-robot but good for benchmarking SLAM sub-modules.  
  - *SubT Challenge Logs:* DARPA Subterranean data includes UAV and UGV logs in cave/mine.  
  - *Synthetic:* CARLA (urban), Habitat (indoor), use with modified scenarios.  
- **Training:** For machine learning, simulate data can bootstrap networks (e.g. synthetic images of infrastructure for detection). Domain randomization helps. Fine-tune on any real-world captures. Use ROS2 bag files to replay sensor streams for algorithm testing. 

# Evaluation Metrics  

- **Mapping Accuracy:** Quantify map precision (e.g. RMSE of pointcloud alignment to ground truth). Use benchmarks like ATE/RPE (absolute/relative trajectory error) for SLAM.  
- **Coverage Metrics:** Percentage of area surveyed, or grid coverage percentage.  
- **Mission Time:** Total time to complete a task (including flights and travels). Compare cooperative vs solo.  
- **Task Success Rate:** For target detection/inspection tasks, measure recall/precision (e.g. how many simulated victims found).  
- **Communication Quality:** Fraction of time each link was connected; latency statistics; bandwidth usage.  
- **Energy Efficiency:** Total energy consumed (battery usage) by UAV and UGV. Evaluate strategies that save energy (e.g. UGV-assisted charging).  
- **Robustness:** How often system recovers from failures (e.g. loss of odometry, sensor dropouts).  
- **Real-time Performance:** Compute time for SLAM updates and planning, to ensure they meet deadlines.  
- **Qualitative:** Visual inspect maps for completeness; operator workload if any tele-op used.  

# Implementation Roadmap  

```mermaid
gantt
    title UAV-UGV Co-Vision Project Timeline
    dateFormat  YYYY-MM-DD
    section Procurement & Setup
    Acquire and Assemble Hardware      :a1, 2026-06-01, 2w
    Install & Test Sensor Suites       :a2, 2026-06-15, 2w
    Setup Computing (ROS2 PCs)        :a3, 2026-06-29, 2w
    section Core Development
    Develop UAV SLAM and Mapping      :b1, 2026-07-13, 4w
    Develop UGV SLAM and Mapping      :b2, 2026-08-10, 4w
    Implement Communication Link      :b3, 2026-09-07, 3w
    Implement Shared World Model     :b4, 2026-09-28, 4w
    section Integration & Planning
    High-level Planner & Tasking      :c1, 2026-10-26, 3w
    Behavior Tree and Autonomy Logic  :c2, 2026-11-16, 3w
    section Testing & Evaluation
    Simulated Test (Gazebo / Datasets):d1, 2026-12-07, 3w
    Field Trials and Iteration        :d2, 2027-01-04, 4w
    Final Reporting and Documentation :d3, 2027-02-01, 2w
```

Each phase has clear deliverables: hardware assembled, baseline SLAM running on each robot, integration of data fusion, etc.  Key milestones include first end-to-end map (mid Sept), basic coop behavior (Oct), and full system trials (Dec).  Iterative testing should identify risks (sensor calibration errors, comm loss, plan failures) early.  Contingencies: simulated back-ups if hardware delays; modular software design to allow parallel development of UAV/UGV stacks.  

# Code Snippets  

*Pseudocode for Data Fusion (UGV perspective receiving UAV map):*  
```python
# Assume uav_pose and uav_map are received from UAV
transform_to_ugv_frame = getTransform(frame_uav_map, frame_ugv_map)
aligned_cloud = transformPointCloud(uav_map.cloud, transform_to_ugv_frame)
ugv_global_map.insertPointCloud(aligned_cloud)
```

*High-Level Planner (simplified):*  
```python
while mission_active:
    if not drone.is_exploring:
        drone.explore_next()
    targets = drone.scan_for_targets()
    for tgt in targets:
        assign_target_to_nearest_ugv(tgt)
    for ugv in UGVs:
        if ugv.has_target():
            ugv.goto(ugv.assigned_target)
            if ugv.at_target():
                ugv.perform_inspection()
                report(ugv.target_data)
    sleep(0.1)  # loop rate
```

*Behavior Tree Outline (YAML-style):*  
```yaml
root:
  Sequence:
    - Explore(UAV)
    - Detect(Target)
    - Parallel:
        - Navigate(UGV, target)
        - ContinueExplore(UAV)
    - Inspect(UGV, target)
```
These illustrate how the UAV continuously explores, signals any detections, and delegates UGV actions accordingly. 

# Checklists  

**Hardware Procurement:**  
- [ ] UAV platform (with spare batteries)  
- [ ] Quadruped robot (or kit) + charger  
- [ ] LiDAR units (with mounts) for UAV and UGV  
- [ ] Cameras (RGB, thermal) and lens setups  
- [ ] High-accuracy GPS/RTK units + base station  
- [ ] Computing: Rugged laptops or embedded PCs (NVIDIA Jetson / Intel NUC) for UAV/UGV  
- [ ] Networking gear (Wi-Fi access points, antennas)  

**Software Setup:**  
- [ ] Install Ubuntu 20.04/22.04 on each PC  
- [ ] Install ROS2 (Humble/Iron) on all systems (set up multi-machine network)  
- [ ] Install PX4 SITL and MAVROS for UAV testing  
- [ ] Clone SLAM and Navigation repositories (Cartographer, RTAB-Map, Nav2, etc.)  
- [ ] Configure TF frames: `world/map`, `drone/base_link`, `ugv/base_link`  
- [ ] Setup logging and data capture (rosbags)  

**Development & Testing:**  
- [ ] Verify individual sensors (cameras/LiDAR) with ROS drivers  
- [ ] Test UAV takeoff/landing and basic waypoint flight in SITL  
- [ ] Test UGV mobility and local obstacle avoidance in Gazebo  
- [ ] Run single-robot SLAM tests (e.g. UAV mapping an open field; UGV mapping a room)  
- [ ] Validate communication: ping between drone and UGV ROS masters  
- [ ] Test map merging with recorded data (offline)  
- [ ] Integrate a simple target-detection loop (mark a target in sim, ensure UGV goes there)  
- [ ] Establish safety check (e.g. emergency stop on disconnect)  

**Simulation Checklist:**  
- [ ] Set up Gazebo world with obstacles/targets  
- [ ] Configure multi-robot launch (drone + rover + ground control station)  
- [ ] Run coordinated mission (drone explores, rover follows) in sim  
- [ ] Validate SLAM consistency between robots in sim (compare map sizes)  

**Evaluation & Iteration:**  
- [ ] Collect metrics (accuracy, time, coverage) from test runs  
- [ ] Iterate on perception (e.g. filter false detections)  
- [ ] Address failure cases (e.g. re-route if target unreachable)  
- [ ] Optimize bandwidth (disable unneeded topics, compress images)  
- [ ] Ensure documentation and version control (Git) are up to date  

# Related Research & Sources  

- **Surveys & Reviews:** A recent survey highlights the advantages of UAV-UGV teams (global aerial vs local ground) and catalogs coordination strategies【4†L189-L198】【6†L1188-L1196】. An arXiv survey in robotics discusses UAV mapping for UGV navigation, emphasizing that “UAVs quickly perceive large-scale information, establishing a coarse-grained map for UGV navigation”【33†L107-L115】.  
- **Datasets:** The GA3T dataset (2024) provides synchronized UAV (RGB+thermal) and UGV (LiDAR+stereo) data for collaborative perception【11†L61-L70】【11†L143-L152】. The MIDGARD dataset offers multi-robot vision sequences (indoor). Agricultural datasets (e.g. from RHEA project) pair aerial NDVI data with ground measurements【37†L1307-L1315】.  
- **Algorithms:** Kimera-Multi (MIT, 2021) is a distributed metric-semantic multi-robot SLAM system. The Drones (MDPI) 2025 paper introduces semantic-aided alignment of UAV/UGV SLAM maps【18†L74-L83】【18†L95-L100】. LIO-SAM (2020) and FAST-LIO2 (2021) are high-performance LiDAR-inertial SLAM systems for real-time mapping. BehaviorTree.CPP is a common library for behavior trees.  
- **Industry Examples:** Boston Dynamics Spot has been demonstrated in factories and construction sites paired with drones【8†L779-L788】. The FREEDOM agricultural robot (2023) uses a crawler to launch/charge a UAV for extended surveys【37†L1331-L1339】. The RHEA project (EU) used drones plus tractors for crop management【37†L1290-L1298】. Drone manufacturers (DJI, Skydio) provide SDKs for integration, and robotics platforms (ROS-Industrial) often include UAV/UGV modules.  

**Sources:** The above information is drawn from recent literature and industry data. Key references include MDPI journals on UAV-UGV collaboration【4†L189-L198】【6†L1188-L1196】【37†L1283-L1291】, the GA3T dataset description【11†L61-L70】【11†L143-L152】, and Drones journal on cross-domain SLAM【18†L74-L83】【18†L95-L100】, among others. These primary sources ensure up-to-date guidance on system design.