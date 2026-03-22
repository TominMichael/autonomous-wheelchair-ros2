cmake_minimum_required(VERSION 3.12)
project(wheelchair)

# Workaround for jsoncpp cmake policy error
if(POLICY CMP0048)
  cmake_policy(SET CMP0048 NEW)
endif()

# Fix for jsoncpp/ignition policy error
set(CMAKE_POLICY_VERSION_MINIMUM "3.5")

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find dependencies
find_package(ament_cmake REQUIRED)
find_package(gazebo_ros REQUIRED)
find_package(gazebo_ros_pkgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

# Install directories with proper permissions
install(DIRECTORY launch meshes models urdf worlds maps
    DESTINATION share/${PROJECT_NAME}/
)

install( DIRECTORY config/
         DESTINATION share/${PROJECT_NAME}/config)

install(PROGRAMS
  scripts/keyboard_map_saver.py
  scripts/wheelchair_keyboard.py
  scripts/wheelchair_joystick.py
  scripts/scan_angle_filter.py
  scripts/launch_slam.sh
  scripts/test_a1m8.sh
  DESTINATION lib/${PROJECT_NAME}
)
         


if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
