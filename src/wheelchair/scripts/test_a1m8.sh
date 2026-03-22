#!/bin/bash
# Quick test script for RPLIDAR A1M8
# Tests that the LiDAR is connected and responding

echo "========================================"
echo "  RPLIDAR A1M8 Connection Test"
echo "========================================"
echo ""

# Check available USB devices
echo "📡 Checking USB devices..."
if ls /dev/ttyUSB* 1> /dev/null 2>&1; then
    echo "✅ Found USB devices:"
    ls -l /dev/ttyUSB*
    echo ""
else
    echo "❌ No USB devices found!"
    echo "Please connect your RPLIDAR A1M8"
    exit 1
fi

# Ask which device to test
echo "Which device is your RPLIDAR A1M8?"
echo "  0) /dev/ttyUSB0"
echo "  1) /dev/ttyUSB1"
read -p "Enter choice (0 or 1): " choice

if [ "$choice" = "0" ]; then
    DEVICE="/dev/ttyUSB0"
elif [ "$choice" = "1" ]; then
    DEVICE="/dev/ttyUSB1"
else
    echo "Invalid choice"
    exit 1
fi

echo ""
echo "Using device: $DEVICE"
echo ""

# Set permissions
echo "🔓 Setting permissions..."
sudo chmod 666 $DEVICE

# Source workspace
echo "📦 Sourcing ROS 2 workspace..."
cd /home/tomin/wheelchair_ws
source install/setup.bash

echo ""
echo "✅ Starting RPLIDAR A1M8 test..."
echo "   Press Ctrl+C to stop"
echo ""
echo "========================================"
echo ""

# Launch A1 driver
ros2 launch sllidar_ros2 sllidar_a1_launch.py serial_port:=$DEVICE
