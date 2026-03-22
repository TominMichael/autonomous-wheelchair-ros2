#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    """
    Launch file for real-world SLAM with Slamtec RPLIDAR A1M8
    
    NOTE: Start micro-ROS agent FIRST in a separate terminal:
        ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
    
    This launch file starts:
    1. Robot State Publisher (URDF and TF)
    2. Slamtec RPLIDAR A1M8 driver
    3. Static transform publisher (base_link -> laser)
    4. EKF for sensor fusion
    5. SLAM Toolbox for mapping
    6. RViz2 for visualization
    """
    
    pkg_wheelchair = get_package_share_directory('wheelchair')
    
    # Paths to configuration files
    urdf_file_path = os.path.join(pkg_wheelchair, 'urdf', 'diff_robot.urdf')
    ekf_config_path = os.path.join(pkg_wheelchair, 'config', 'ekf.yaml')
    slam_config_path = os.path.join(pkg_wheelchair, 'config', 'slam_toolbox_params.yaml')
    rviz_config_path = os.path.join(pkg_wheelchair, 'config', 'slam_viz.rviz')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    lidar_port = LaunchConfiguration('lidar_port', default='/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0')
    
    return LaunchDescription([
        # Declare launch arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time (set to false for real robot)'),
        
        DeclareLaunchArgument(
            'lidar_port',
            default_value='/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0',
            description='Serial port for RPLIDAR A1M8'),
        
        # 1. Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'robot_description': open(urdf_file_path).read()
            }]
        ),
        
        # 2. Joint State Publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # 3. Slamtec RPLIDAR A1M8 Node
        Node(
            package='sllidar_ros2',
            executable='sllidar_node',
            name='sllidar_node',
            parameters=[{
                'channel_type': 'serial',
                'serial_port': lidar_port,
                'serial_baudrate': 115200,  # A1M8 uses 115200 baud
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True,
                'scan_mode': 'Standard'  # A1M8 standard mode
            }],
            remappings=[('scan', 'scan_raw')],
            output='screen'
        ),
        
        # 3a. Scan Angle Filter (Python-based, avoids YAML parser issues)
        Node(
            package='wheelchair',
            executable='scan_angle_filter.py',
            name='scan_angle_filter',
            parameters=[{
                'lower_angle': -1.5708,  # -90 degrees
                'upper_angle': 1.5708    # +90 degrees
            }],
            output='screen'
        ),
        
        # 4. Static Transform Publisher (base_footprint -> laser)
        # Adjust xyz values based on actual LiDAR mounting position
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser_tf',
            arguments=['0.0', '0.0', '0.225', '0', '0', '0', 'base_link', 'laser'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # 5. EKF Node (fuses IMU + Odometry)
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config_path, {'use_sim_time': use_sim_time}],
            remappings=[('/odometry/filtered', '/odom_fused')]
        ),
        
        # 6. SLAM Toolbox
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[
                slam_config_path,
                {'use_sim_time': use_sim_time}
            ]
        ),
        
        # 7. RViz2 Visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'
        )
    ])
