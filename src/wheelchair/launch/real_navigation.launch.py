import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_wheelchair = get_package_share_directory('wheelchair')
    pkg_nav2_bringup = get_package_share_directory('nav2_bringup')
    
    # Paths to configuration files
    urdf_file_path = os.path.join(pkg_wheelchair, 'urdf', 'diff_robot.urdf')
    ekf_config_path = os.path.join(pkg_wheelchair, 'config', 'ekf.yaml')
    nav2_params_path = os.path.join(pkg_wheelchair, 'config', 'nav2_params.yaml')
    map_yaml_file = os.path.join(pkg_wheelchair, 'maps', 'my_map.yaml')
    rviz_config_path = os.path.join(pkg_wheelchair, 'config', 'slam_viz.rviz')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    lidar_port = LaunchConfiguration('lidar_port', default='/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0')
    map_file = LaunchConfiguration('map', default=map_yaml_file)
    params_file = LaunchConfiguration('params_file', default=nav2_params_path)
    
    # Read URDF file
    with open(urdf_file_path, 'r') as urdf:
        robot_desc = urdf.read()

    # Include Nav2 Bringup (AMCL localization + navigation stack)
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_nav2_bringup, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'map': map_file,
            'params_file': params_file,
        }.items(),
    )

    return LaunchDescription([
        # Declare launch arguments
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time (set to false for real robot)'),
        
        DeclareLaunchArgument(
            'map',
            default_value=map_yaml_file,
            description='Full path to map yaml file'),
        
        DeclareLaunchArgument(
            'params_file',
            default_value=nav2_params_path,
            description='Full path to Nav2 parameters file'),
        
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
                'robot_description': robot_desc,
                'use_sim_time': use_sim_time
            }]
        ),
        
        # 2. Joint State Publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # 3. EKF Node (fuses IMU + Odometry)
        Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_node',
            output='screen',
            parameters=[ekf_config_path, {'use_sim_time': use_sim_time}],
            remappings=[('/odometry/filtered', '/odom_fused')]
        ),
        
        # 4. Slamtec RPLIDAR A1M8 Node (for obstacle detection)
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
        
        # 4a. Scan Angle Filter (180° front-facing)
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
        
        # 4b. Static Transform Publisher (base_link -> laser)
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser_tf',
            arguments=['0.0', '0.0', '0.225', '0', '0', '0', 'base_link', 'laser'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        
        # 6. AMCL Localization (Publishes map -> odom transform)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_nav2_bringup, 'launch', 'localization_launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'map': map_file,
                'params_file': params_file,
                'autostart': 'true'
            }.items()
        ),
        
        # 8. Navigation Stack (Controller, Planner, BT, Recoveries)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(pkg_nav2_bringup, 'launch', 'navigation_launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'params_file': params_file,
                'autostart': 'true'
            }.items()
        ),
        
        # 8. RViz2 Visualization
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            parameters=[{'use_sim_time': use_sim_time}],
            output='screen'
        ),
    ])
