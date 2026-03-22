import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    
    # Get the package directory
    pkg_share = get_package_share_directory('wheelchair')

    # Path to RViz config
    rviz_config_path = os.path.join(pkg_share, 'config', 'imu_viz.rviz')

    return LaunchDescription([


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
