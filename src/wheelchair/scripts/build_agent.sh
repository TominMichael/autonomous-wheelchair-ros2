#!/bin/bash
cd /home/tomin/wheelchair_ws
echo "Cleaning micro_ros_agent build artifacts..."
rm -rf build/micro_ros_agent install/micro_ros_agent log/latest_build
rm -rf build/micro_ros_msgs install/micro_ros_msgs

echo "Building micro-ROS packages..."
colcon build --packages-select micro_ros_agent micro_ros_msgs micro_ros_setup wheelchair --symlink-install
