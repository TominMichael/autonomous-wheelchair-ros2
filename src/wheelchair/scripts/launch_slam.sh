#!/bin/bash
# Launch script for SLAM

echo "================================================"
echo "  Wheelchair Robot - SLAM Launcher  "
echo "================================================"
echo ""

# Check for USB devices
if [ ! -e /dev/ttyUSB0 ] || [ ! -e /dev/ttyUSB1 ]; then
    echo "⚠️  WARNING: Could not find both /dev/ttyUSB0 and /dev/ttyUSB1"
    echo "   Ensure BOTH ESP32 and RPLIDAR are connected."
    echo ""
    ls -l /dev/ttyUSB* 2>/dev/null || echo "   No USB devices found"
    echo ""
fi

# Set permissions
echo "Setting USB permissions..."
sudo chmod 666 /dev/ttyUSB* 2>/dev/null

# Source workspace
echo "Sourcing ROS 2 workspace..."
cd /home/tomin/wheelchair_ws
source install/setup.bash

echo ""
echo "✅ Starting SLAM system..."
echo ""
echo "IMPORTANT: micro-ROS agent will start in this terminal."
echo "           SLAM launch will open in a new terminal."
echo ""
echo "================================================"
echo ""

# Start micro-ROS agent in background
echo "Starting micro-ROS Agent on /dev/ttyUSB0..."
gnome-terminal -- bash -c "cd /home/tomin/wheelchair_ws && source install/setup.bash && ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200; exec bash"

# Wait a moment for agent to initialize
sleep 2

# Launch SLAM in new terminal
echo "Launching SLAM system..."
gnome-terminal -- bash -c "cd /home/tomin/wheelchair_ws && source install/setup.bash && ros2 launch wheelchair real_slam.launch.py lidar_port:=/dev/ttyUSB1; exec bash"

echo ""
echo "✅ Both terminals launched!"
echo "   Terminal 1: micro-ROS Agent"
echo "   Terminal 2: SLAM System"
