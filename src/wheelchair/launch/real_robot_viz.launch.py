import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    pkg_wheelchair = get_package_share_directory('wheelchair')

    # Path to the URDF file
    # Ensure this matches your actual URDF location
    urdf_file_path = os.path.join(pkg_wheelchair, 'urdf', 'diff_robot.urdf')
    
    # Path to the EKF config file
    ekf_config_path = os.path.join(pkg_wheelchair, 'config', 'ekf.yaml')

    # Path to the RViz config file
    rviz_config_path = os.path.join(pkg_wheelchair, 'urdf', 'rviz.rviz')

    return LaunchDescription([
        # 1. Robot State Publisher
        # Publishes the static TF tree (base_link -> sensors) from URDF
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'use_sim_time': False, 
                         'robot_description': open(urdf_file_path).read()}]
        ),

        # 2. Joint State Publisher (Optional, assumes fixed or published by firmware if needed)
        # Verify if your firmware publishes joint states. If not, this helps show the robot structure.
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': False}]
        ),

        # 3. EKF Node (Robot Localization)
        # Fuses /odom/unfiltered and /imu to publish /odometry/filtered and /tf (odom -> base_footprint)
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config_path, {'use_sim_time': False}],
            remappings=[('/odometry/filtered', '/odom_fused')] # Remap if you prefer a different topic name
        ),

        # 4. RViz2
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            parameters=[{'use_sim_time': False}],
            output='screen'
        )
    ])
