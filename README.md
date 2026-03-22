<div align="center">
  <h1>Autonomous Wheelchair (ROS 2) ♿🤖</h1>
  <p><i>A fully autonomous, self-driving wheelchair powered by ROS 2, custom ESP32 firmware, and micro-ROS.</i></p>
  
  <p>
    <img src="https://img.shields.io/badge/ROS%202-Humble%2FIron-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS 2 Badge"/>
    <img src="https://img.shields.io/badge/C%2B%2B-00599C?style=for-the-badge&logo=c%2B%2B&logoColor=white" alt="C++ Badge"/>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Badge"/>
    <img src="https://img.shields.io/badge/Hardware-ESP32-E7352C?style=for-the-badge&logo=espressif&logoColor=white" alt="ESP32 Badge"/>
  </p>

  <br>
  <img src="images/autonomous_wheelchair_full_build.JPEG" alt="Full Build of the Autonomous Wheelchair" width="600"/>
  <br><br>
</div>

---

## 📖 Overview

The **Autonomous Wheelchair ROS 2** project transforms a standard motorized wheelchair into a fully autonomous robotic platform. Leveraging the robust ROS 2 (Robot Operating System) ecosystem, the wheelchair is capable of real-time spatial mapping (SLAM), intelligent obstacle avoidance, and dynamic global/local path planning. 

The system relies on a hybrid architecture: a high-level host computer manages heavy computational tasks (Nav2, Slam Toolbox), while a custom-designed **ESP32** baseboard handles hard-real-time motor control, odometry calculations, and IMU sensor fusion via **micro-ROS**.

## ✨ Key Features

- **Advanced Navigation (Nav2):** Utilizes the ROS 2 navigation stack for smooth and reliable dynamic obstacle avoidance and footprint clearance.
- **Continuous 2D SLAM:** Employs an RPLIDAR and `slam_toolbox` for real-time corridor mapping and environment localization.
- **Custom Embedded Controller:** A custom PCB/Perfboard solution powered by an ESP32 microcontroller, dual BTS7960 high-power motor drivers, and a voltage regulation circuit.
- **Seamless micro-ROS Integration:** Direct publisher/subscriber communication between the ESP32 firmware and the ROS 2 host—bypassing traditional serial bridging overhead.
- **Closed-Loop PID Control:** Precise velocity control using high-resolution wheel encoders and an MPU6050 IMU for orientation stabilization.

---

## 🏗️ System Architecture

### Hardware Stack
The low-level hardware relies on an embedded ecosystem fully mounted on the wheelchair chassis:
* **Compute:** Host PC / SBC (Single Board Computer) running Ubuntu and ROS 2.
* **Microcontroller:** ESP32 (NodeMCU) running micro-ROS.
* **Motor Drivers:** 2x BTS7960 High-Current Motor Driver Modules.
* **Sensors:** 
  * SLAMTECH RPLIDAR (Connected via USB to Host).
  * MPU6050 6-DOF IMU (Connected via I2C to ESP32).
  * Quadrature Wheel Encoders.
* **Power:** Step-down buck converters for logic-level logic and high-discharge batteries for traction motors.

### Software Stack (Packages)
- `wheelchair/`: The core ROS 2 package. Contains the URDF, Nav2 parameters, SLAM configuration, costmap definitions, launch architectures, and high-level Python scripts (joystick/keyboard teleop).
- `wheelchaircontrol/`: PlatformIO C++ firmware representing the base controller. Compiles the micro-ROS agent, manages hardware interrupts for odometry, computes PID outputs, and interfaces with the IMU.
- `sllidar_ros2/`: The official driver package for the RPLIDAR sensor.

---

## 📸 Visual Showcase

<div align="center">
  <table>
    <tr>
      <td align="center"><b>Custom Hardware Controller</b></td>
      <td align="center"><b>RViz 2: SLAM & Mapping</b></td>
      <td align="center"><b>Nav2: Costmap Inflation</b></td>
    </tr>
    <tr>
      <td><img src="images/hardware_controller_board.jpg" width="250" alt="Hardware Controller Board"/></td>
      <td><img src="images/rviz_slam_mapping_demo.png" width="250" alt="RViz SLAM Mapping Demo"/></td>
      <td><img src="images/navigation_costmap_inflation.png" width="250" alt="Navigation Costmap Inflation"/></td>
    </tr>
    <tr>
      <td><small><i>ESP32, BTS7960 Drivers, and Power Regulation mapping physical I/O to ROS topics.</i></small></td>
      <td><small><i>Real-time LIDAR mapping of hallways and dynamic obstacle tracking in RViz.</i></small></td>
      <td><small><i>Local and global costmaps inflating obstacles to ensure the wheelchair footprint clears walls.</i></small></td>
    </tr>
  </table>
</div>

---

## 🚀 Getting Started

### Prerequisites

* **OS:** Ubuntu 20.04 (Foxy) or Ubuntu 22.04 (Humble/Iron)
* **ROS 2:** Standard Desktop Install
* **Micro-ROS Base:** Ensure the `micro-ROS-Agent` is installed on your host machine to bridge the ESP32 connection.

### Installation & Build

1. **Clone the repository:**
   ```bash
   mkdir -p ~/wheelchair_ws/src
   cd ~/wheelchair_ws/src
   git clone https://github.com/TominMichael/autonomous-wheelchair-ros2.git .
   ```

2. **Install ROS dependencies:**
   ```bash
   cd ~/wheelchair_ws
   rosdep install --from-paths src --ignore-src -r -y
   ```

3. **Build the ROS 2 Workspace:**
   ```bash
   colcon build --symlink-install
   ```

4. **Flash the ESP32 Firmware:**
   Open the `src/wheelchaircontrol/` directory in VSCode with the **PlatformIO** extension. Connect your ESP32 via USB and click **Upload**.

### Launching the System

1. **Source the workspace:**
   ```bash
   source ~/wheelchair_ws/install/setup.bash
   ```

2. **Start the Micro-ROS Agent:**
   ```bash
   # Adjust serial port/baudrate based on your configuration
   ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0
   ```

3. **Launch the Core Robot Stack:**
   Launch the SLAM node, LiDAR drivers, static transforms, and the URDF description:
   ```bash
   ros2 launch wheelchair real_navigation.launch.py
   # Or use the provided bash scripts in src/wheelchair/scripts/
   ```

4. **Teleoperation:**
   Drive the wheelchair manually to map the environment:
   ```bash
   ros2 run wheelchair wheelchair_joystick.py
   ```

---

## 👨‍💻 Author
**Tomin Michael**

*If you find this project interesting or helpful, feel free to drop a ⭐ on the repository!*
