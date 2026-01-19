#!/bin/bash

# Script to push wheelchair project to GitHub
# Repository: https://github.com/TominMichael/autonomous-wheelchair-ros2.git

echo "=========================================="
echo "Pushing Wheelchair Project to GitHub"
echo "=========================================="
echo ""

# Navigate to workspace
cd /home/tomin/wheelchair_ws/src

# Step 1: Configure Git identity
echo "Step 1: Configuring Git identity..."
read -p "Enter your email: " user_email
read -p "Enter your name (default: TominMichael): " user_name
user_name=${user_name:-TominMichael}

git config user.email "$user_email"
git config user.name "$user_name"
echo "✓ Git identity configured"
echo ""

# Step 2: Remove nested .git directories
echo "Step 2: Removing nested git repositories..."
rm -rf wheelchair/.git
rm -rf wheelchaircontrol/.git
rm -rf micro_ros_msgs/.git
rm -rf micro_ros_setup/.git
rm -rf sllidar_ros2/.git
rm -rf temp_repo_check/.git
rm -rf bot/.git
echo "✓ Nested repositories removed"
echo ""

# Step 3: Re-add all files
echo "Step 3: Adding all files to git..."
git add .
echo "✓ Files added"
echo ""

# Step 4: Commit
echo "Step 4: Creating commit..."
git commit -m "Initial commit: Autonomous wheelchair ROS2 project with navigation, SLAM, and motor control"
echo "✓ Commit created"
echo ""

# Step 5: Push to GitHub
echo "Step 5: Pushing to GitHub..."
echo "Repository: https://github.com/TominMichael/autonomous-wheelchair-ros2.git"
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✓ SUCCESS! Project uploaded to GitHub"
    echo "=========================================="
    echo "View your repository at:"
    echo "https://github.com/TominMichael/autonomous-wheelchair-ros2"
else
    echo ""
    echo "=========================================="
    echo "⚠ Push failed. You may need to force push."
    echo "=========================================="
    echo "Run this command to force push:"
    echo "git push -u origin main --force"
fi
