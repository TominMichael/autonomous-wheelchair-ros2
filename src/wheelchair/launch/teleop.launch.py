#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import launch.conditions

def generate_launch_description():
    """
    Launch file for wheelchair teleop control
    Supports both keyboard and joystick control
    
    Usage:
      Keyboard: ros2 launch wheelchair teleop.launch.py
      Joystick: ros2 launch wheelchair teleop.launch.py use_joystick:=true
    """
    
    pkg_wheelchair = get_package_share_directory('wheelchair')
    joystick_config = os.path.join(pkg_wheelchair, 'config', 'joystick_params.yaml')
    
    # Launch arguments
    use_joystick = LaunchConfiguration('use_joystick', default='false')
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_joystick',
            default_value='false',
            description='Use joystick instead of keyboard (requires gamepad)'),
        
        # Keyboard teleop node (default)
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='wheelchair_keyboard',
            output='screen',
            prefix='xterm -e',  # Opens in separate terminal window
            remappings=[('/cmd_vel', '/cmd_vel')],
            condition=launch.conditions.UnlessCondition(use_joystick)
        ),
        
        # Joy node (only if using joystick)
        Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            parameters=[{
                'autorepeat_rate': 20.0,
                'deadzone': 0.05
            }],
            condition=launch.conditions.IfCondition(use_joystick)
        ),
        
        # Joystick teleop node
        Node(
            package='teleop_twist_joy',
            executable='teleop_node',
            name='wheelchair_joystick',
            parameters=[joystick_config],
            output='screen',
            remappings=[('/cmd_vel', '/cmd_vel')],
            condition=launch.conditions.IfCondition(use_joystick)
        ),
    ])
