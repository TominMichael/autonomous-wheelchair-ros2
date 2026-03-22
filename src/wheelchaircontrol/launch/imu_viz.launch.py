import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    
    # Path to RViz config
    # We assume the config is in the src directory effectively for the user's workflow
    # But usually it should be installed. For now, we point to the source path if convenient
    # or better, just use the one we are about to create.
    # Since we are writing to src/wheelchaircontrol/config/imu_viz.rviz, let's use that path
    # relative to the package share if we were building, but here we can just hardcode or find it.
    # For safety in this dev environment, we will use the absolute path we know.
    
    rviz_config_path = '/home/tomin/wheelchair_ws/src/wheelchaircontrol/config/imu_viz.rviz'

    return LaunchDescription([
        # 1. micro-ROS Agent
        Node(
            package='micro_ros_agent',
            executable='micro_ros_agent',
            name='micro_ros_agent',
            arguments=['serial', '--dev', '/dev/ttyUSB0'],
            output='screen'
        ),

        # 2. Madgwick Filter to generate orientation from raw IMU data
        Node(
            package='imu_filter_madgwick',
            executable='imu_filter_madgwick_node',
            name='imu_filter',
            output='screen',
            parameters=[{
                'use_mag': False,
                'publish_tf': True,
                'world_frame': 'enu',
                'fixed_frame': 'odom',
            }],
            remappings=[
                ('/imu/data_raw', '/imu'),  # Input raw data from ESP32
                ('/imu/data', '/imu/filtered') # Output with orientation
            ]
        ),

        # 3. RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            output='screen'
        )
    ])
