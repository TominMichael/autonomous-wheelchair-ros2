<div align="center">
  <h1>🤖 AI-Powered Autonomous Smart Wheelchair (ROS 2)</h1>
  <p><b>A next-generation, self-driving wheelchair platform bridging robust ROS 2 navigation with hard-real-time embedded control.</b></p>
  
  <p>
    <img src="https://img.shields.io/badge/ROS%202-Humble%2FIron-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS 2 Badge"/>
    <img src="https://img.shields.io/badge/C%2B%2B-00599C?style=for-the-badge&logo=c%2B%2B&logoColor=white" alt="C++ Badge"/>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Badge"/>
    <img src="https://img.shields.io/badge/Hardware-ESP32-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32 Badge"/>
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License Badge"/>
  </p>
</div>

---

## 📖 Overview
**Problem:** Traditional motorized wheelchairs require constant manual joystick operation, making mobility difficult for individuals with severe motor impairments. Autonomous healthcare robotics are often prohibitively expensive.

**Solution:** This project retrofits a standard motorized wheelchair into a fully autonomous, intelligent mobility platform. By leveraging the open-source **ROS 2** ecosystem alongside custom-designed, low-cost electronics.

**Innovation:** The core breakthrough is a seamless hybrid architecture. A high-level host manages heavy computational tasks (Nav2, Slam Toolbox), while a custom **ESP32** baseboard running **micro-ROS** handles hard-real-time motor interrupts, IMU sensor fusion, and closed-loop PID control over a synchronized network.

---

## 🚀 Demo & Preview

<div align="center">
  <img src="images/autonomous_wheelchair_full_build.JPEG" alt="AI Wheelchair Prototype" width="700"/>
  <p><i>The complete AI-Powered Autonomous Wheelchair prototype equipped with LiDAR, ESP32 control board, and robust motorized chassis.</i></p>
</div>

---

## ✨ Key Features

- 🗺️ **State-of-the-Art SLAM:** Employs `slam_toolbox` combined with 2D LiDAR for rapid, real-time spatial mapping and cm-level accurate localization.
- 🎯 **Advanced Navigation (Nav2):** Dynamic obstacle avoidance, footprint inflation, and optimal path planning in complex, unpredictable indoor environments.
- ⚡ **micro-ROS Integration:** Direct, real-time node communication between the ESP32 microcontroller and the ROS 2 host—eliminating traditional serial bridging latency.
- ⚙️ **Real-Time PID Control:** High-frequency, closed-loop velocity control utilizing high-resolution quadrature encoders for precise wheel odometry.
- 🧠 **Smart Sensor Fusion:** Hardware-level integration of an MPU6050 IMU for orientation stabilization and accurate heading calculations.

---

## 🏗️ System Architecture

Data flows from the high-level ROS 2 host (providing `/cmd_vel` target velocities) down through the micro-ROS agent directly into the ESP32. The ESP32 computes PID outputs and drives the motors, continuously feeding back encoder odometry and IMU data to the host.

### 💻 Software Architecture
The repository is split into dedicated packages for clear concern separation:
1. **Robotic Host (Ubuntu/ROS 2):** Runs Map Server, AMCL, Nav2 Planners/Controllers, and `sllidar_ros2` drivers.
2. **Micro-ROS Agent:** Bridges the XRCE-DDS protocol to standard RTPS for the ROS 2 graph.
3. **Firmware (C++/PlatformIO):** Executes on bare-metal ESP32. Features hardware timer interrupts, PID loops, and node publishing.

### 🔩 Hardware Architecture
| Component | Function / Description | Interface / Protocol |
|-----------|------------------------|----------------------|
| **ESP32 NodeMCU** | Central embedded controller handling real-time compute. | micro-ROS (Serial/Wi-Fi) |
| **Dual BTS7960**  | High-current 43A motor drivers for traction motors. | PWM & GPIO |
| **RPLIDAR A1**    | 360-degree 2D laser scanner for obstacle detection. | USB (to Host) |
| **MPU6050 IMU**   | 6-DOF accelerometer/gyro for heading and stability. | I2C |
| **Encoders**      | Quadrature magnetic wheel encoders for odometry. | Hardware Interrupts |

---

## 📂 Project Structure

```text
wheelchair_ws/
├── src/
│   ├── wheelchair/                 # Core ROS 2 Package (Nav2, SLAM, Launch, URDF)
│   │   ├── config/                 # YAML configuration (nav2_params, slam_toolbox)
│   │   ├── launch/                 # Modular Python launch files
│   │   ├── models/ & urdf/         # Robot visual/collision descriptions
│   │   └── scripts/                # High-level Python controllers (Joystick, Teleop)
│   │
│   ├── wheelchaircontrol/          # ESP32 Firmware (PlatformIO)
│   │   ├── src/                    # C++ source (main, pid, encoder, imu_handler)
│   │   └── platformio.ini          # Build and dependency configuration
│   │
│   └── sllidar_ros2/               # Official RPLIDAR driver package
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites
- **OS:** Ubuntu 20.04 (Foxy) or 22.04 (Humble/Iron).
- **ROS 2:** Standard Desktop Install configuration.

### 1. Build the Workspace
Clone the repository and build the high-level ROS 2 packages:
```bash
# Create workspace
mkdir -p ~/wheelchair_ws/src
cd ~/wheelchair_ws/src

# Clone the repository
git clone https://github.com/TominMichael/autonomous-wheelchair-ros2.git .

# Move back to workspace root and install dependencies
cd ~/wheelchair_ws
rosdep update && rosdep install --from-paths src --ignore-src -r -y

# Build the packages
colcon build --symlink-install
```

### 2. Flash the Embedded Firmware
1. Open the `src/wheelchaircontrol/` directory in VSCode with the **PlatformIO** extension. 
2. Connect your ESP32 via USB.
3. Click the **Upload** button to compile and flash the micro-ROS firmware.

---

## 🕹️ Usage & Launch

### 1. Start the Micro-ROS Agent
Initialize the bridging network that allows the ESP32 to communicate with the ROS 2 host.
```bash
# Don't forget to source your workspace first!
source ~/wheelchair_ws/install/setup.bash

# Run the serial agent (adjust /dev/ttyUSB0 to match your ESP32 port)
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -v6
```

### 2. Launch Autonomous Navigation & SLAM
Bring up the LiDAR, state publishers, and the Nav2 + SLAM stack simultaneously:
```bash
ros2 launch wheelchair real_navigation.launch.py
```

### 3. Manual Teleoperation (Optional)
To map a new environment manually, run the joystick node:
```bash
ros2 run wheelchair wheelchair_joystick.py
```

---

## 📊 Results & Performance

- **Mapping Precision:** Consistent cm-level grid recreation in structured indoor environments without significant drift.
- **Dynamic Obstacle Avoidance:** Seamless recalculation of paths upon detecting moving entities (people, doors opening) with a tuned inflation layer ensuring safe clearance parameters.
- **Motor Control:** Smooth start/stop velocity trapping, avoiding sudden jerks, ensuring passenger comfort and safety.

---

## 🔮 Future Work

- [ ] **Voice Assistant Integration:** Adding NLP models for hands-free destination commands ("Take me to the kitchen").
- [ ] **Mobile App Interface:** A React Native or Flutter app acting as an interface for summoning the wheelchair remotely.
- [ ] **AI Vision Features:** Camera integration for user-face tracking and advanced semantic scene processing (identifying specific furniture/objects).

---

## 📸 Visual Showcase

<div align="center">
  <table>
    <tr>
      <td align="center"><b>Custom Hardware Base</b></td>
      <td align="center"><b>Live SLAM Mapping</b></td>
      <td align="center"><b>Nav2 Costmap Inflation</b></td>
    </tr>
    <tr>
      <td><img src="images/hardware_controller_board.jpg" width="280" alt="Hardware Controller Board"/></td>
      <td><img src="images/rviz_slam_mapping_demo.png" width="280" alt="RViz SLAM Mapping Demo"/></td>
      <td><img src="images/navigation_costmap_inflation.png" width="280" alt="Navigation Costmap Inflation"/></td>
    </tr>
    <tr>
      <td><small><i>Neatly routed ESP32, BTS7960 Motor Drivers, and power circuits.</i></small></td>
      <td><small><i>Real-time LIDAR grid mapping of testing corridors shown in RViz.</i></small></td>
      <td><small><i>Clearance parameters inflating boundaries to keep the wheelchair safe.</i></small></td>
    </tr>
  </table>
</div>

---

## 👨‍💻 Author

**Tomin Michael**  
👨‍🔬 Robotics Engineer & Developer  
🔗 [GitHub Profile](https://github.com/TominMichael) | 💼 [LinkedIn Profile](#) 

---

## 📄 License
This project is licensed under the **MIT License**. See the `LICENSE` file for details.
