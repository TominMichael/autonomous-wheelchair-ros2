# Autonomous Wheelchair ROS 2

![Full Build](images/autonomous_wheelchair_full_build.JPEG)

This project is a complete software and firmware stack for an autonomous, self-driving wheelchair powered by ROS 2 (Robot Operating System). It implements navigation, obstacle avoidance, continuous SLAM mapping, and low-level custom motor control over micro-ROS.

## Features
- **ROS 2 Navigation (Nav2):** Utilizing the full ROS 2 navigation stack for smooth and reliable obstacle avoidance.
- **Custom Hardware Firmware:** Low-level ESP32-based controller handling dual BTS7960 high-power motor drivers, PID velocity control, and an MPU IMU.
- **Micro-ROS Integration:** Direct communication between the ESP32 firmware and the ROS 2 host via micro-ROS.
- **LIDAR & SLAM:** Employs an RPLIDAR and slam_toolbox for real-time 2D mapping and localization.

## Visualizing Navigation & Mapping

### Custom Hardware Electronics
The low-level hardware relies on an ESP32 microcontroller, dual BTS7960 high-power motor drivers, a buck converter for power regulation, and an IMU. Everything is mounted natively.

![Hardware Controller Board](images/hardware_controller_board.jpg)

### RViz Mapping
Real-time SLAM (Simultaneous Localization and Mapping) maps the environment accurately, building obstacle grids on the fly as the wheelchair drives.

![RViz SLAM Mapping Demo](images/rviz_slam_mapping_demo.png)

### Costmap Visualization
The ROS 2 navigation stack computes global and local costmaps. It ensures the wheelchair clears walls and obstacles while computing the optimal path down hallways.

![Navigation Costmap Inflation](images/navigation_costmap_inflation.png)


## Project Structure

- `src/wheelchair/`: The main ROS 2 package containing the URDF for the robot, Nav2 configurations, custom driver nodes (like joystick controls and laser filters), and launch files.
- `src/wheelchaircontrol/`: PlatformIO project containing the ESP32 firmware (C++). Handled via micro-ROS. Responsible for odometry processing, IMU handling, and precise PID output to the motors.
- `src/sllidar_ros2/`: The official driver package for the RPLIDAR sensor used to gather 2D laser scans.

## Getting Started

### Prerequisites
- Ubuntu 20.04/22.04 with a matching ROS 2 installation (Foxy, Humble, or Iron).
- `colcon` for building the workspace.
- `micro-ROS` agent setup on the host computer.

### Building
```bash
# Sourcing your ROS 2 distro (Humble Example)
source /opt/ros/humble/setup.bash

# Build the workspace
cd wheelchair_ws
colcon build

# Source the overlay
source install/setup.bash
```

## Authors
- **Tomin Michael**
