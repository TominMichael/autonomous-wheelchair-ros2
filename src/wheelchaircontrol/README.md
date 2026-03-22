# ROS 2 Autonomous Wheelchair Firmware

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![PlatformIO](https://img.shields.io/badge/PlatformIO-Build-orange)
![ROS 2: Humble](https://img.shields.io/badge/ROS%202-Humble-blue)
![Status: Development](https://img.shields.io/badge/Status-Development-green)

This repository contains the firmware for the **Autonomous Wheelchair Project**. It runs on an ESP32 microcontroller and interfaces with ROS 2 (Humble) via `micro-ROS`. The firmware handles low-level motor control, odometry calculation, and sensor fusion (IMU + Encoders).

## 🚀 Features

- **micro-ROS Integration**: Communicates directly with the ROS 2 graph over Serial/WiFi.
- **Differential Drive Control**: Real-time PWM generation for dual-motor setup.
- **Odometry**: Accurate position tracking using encoder feedback ($x, y, \theta$).
- **IMU Sensor Fusion**: Reads MPU6050 accelerometer/gyroscope data for improved orientation.
- **Safety Mechanisms**:
  - Command timeout logic (stops motors if connection lost).
  - Acceleration/Velocity limits.
  - Emergency Stop support.
- **Debug Interface**: LED status indicators and Serial debugging.

## 🛠️ Hardware Requirements

| Component | Specification | Description |
|-----------|---------------|-------------|
| **Microcontroller** | ESP32 DOIT DevKit V1 | Main controller running micro-ROS. |
| **Motor Driver** | IBT-2 (BTS7960) | High-power H-Bridge for wheelchair motors (x2). |
| **Motors** | Rhino 12V DC Planetary | High Precision Encoder, Metal Gears, 18000 RPM Base Motor. |
| **IMU** | MPU6050 | 6-DOF Accelerometer & Gyroscope. |
| **Encoders** | Integrated |  High Precision Encoder (part of Rhino motor). |

### Pinout Configuration

| Component | Pin Function | ESP32 GPIO |
|-----------|--------------|------------|
| **Motor Left** | PWM (L/R) | `4`, `5` |
| | Enable (L/R) | `2`, `15` |
| **Motor Right**| PWM (L/R) | `12`, `23` |
| | Enable (L/R) | `14`, `27` |
| **Encoder Left**| A / B | `34`, `35` |
| **Encoder Right**| A / B | `32`, `33` |
| **IMU** | SDA | `21` |
| | SCL | `22` |
| **Status LED** | LED | `2` (Built-in) |

> **Note**: Pin definitions can be modified in `src/robot_config.h`.

## 📦 Software Dependencies

- **PlatformIO** (VSCode Extension recommended)
- **ROS 2 Humble**
- **Libraries** (Automatically installed via `platformio.ini`):
  - `micro_ros_platformio`
  - `Adafruit MPU6050`
  - `Adafruit Unified Sensor`

## 🔧 Installation & Build

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/TominMichael/ros2-autonomous-wheelchair.git
   cd ros2-autonomous-wheelchair
   ```

2. **Open in PlatformIO**:
   Open the folder in VSCode. PlatformIO should automatically detect the `platformio.ini` file.

3. **Build Firmware**:
   Run the build task in PlatformIO or use CLI:
   ```bash
   pio run
   ```

4. **Upload to ESP32**:
   Connect ESP32 via USB and run:
   ```bash
   pio run --target upload
   ```

## 📡 Usage

1. **Start micro-ROS Agent** (on Host PC/Raspberry Pi):
   ```bash
   ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0
   ```

2. **Reset ESP32**:
   Press the **EN** button on the ESP32. You should see the agent connect.

3. **Verify Topics**:
   ```bash
   ros2 topic list
   # Should show:
   # /cmd_vel
   # /odom/unfiltered
   # /imu
   ```

4. **Control Robot**:
   Publish velocity commands:
   ```bash
   ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}, angular: {z: 0.0}}"
   ```

## 📂 Project Structure

```
├── include/        # Header files
├── lib/            # Private libraries
├── src/            # Source files
│   ├── main.cpp          # Main loop & micro-ROS callbacks
│   ├── motor_control.cpp # Motor driver logic
│   ├── odometry.cpp      # Odometry math & kinematics
│   ├── imu_handler.cpp   # MPU6050 sensor wrapper
│   └── robot_config.h    # Pinout & Constants
└── platformio.ini  # Build configuration
```

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

1. Fork the repo.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

## ✍️ Authors

- **Tomin Michael** - *Initial Work*
