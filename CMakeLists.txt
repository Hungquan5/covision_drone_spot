cmake_minimum_required(VERSION 3.8)
project(covision_drone_spot_micro)

# ────────────────────────────────────────────────
# Compiler flags
# ────────────────────────────────────────────────
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ────────────────────────────────────────────────
# Find dependencies
# ────────────────────────────────────────────────
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# ROS2 core
find_package(rclcpp REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(nav_msgs REQUIRED)

# ros2_control
find_package(controller_manager REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(ros2_control REQUIRED)

# Gazebo Fortress (Ignition)
find_package(ros_ign_bridge REQUIRED)
find_package(ros_ign_gazebo REQUIRED)

# ────────────────────────────────────────────────
# C++ Nodes
# ────────────────────────────────────────────────

# --- Drone velocity commander node ---
add_executable(drone_velocity_commander
  src/drone_velocity_commander.cpp
)
ament_target_dependencies(drone_velocity_commander
  rclcpp
  std_msgs
  geometry_msgs
)
target_include_directories(drone_velocity_commander PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)

# --- Sensor bridge node ---
add_executable(sensor_bridge
  src/sensor_bridge.cpp
)
ament_target_dependencies(sensor_bridge
  rclcpp
  sensor_msgs
  nav_msgs
)
target_include_directories(sensor_bridge PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)

# ────────────────────────────────────────────────
# Install C++ executables
# ────────────────────────────────────────────────
install(TARGETS
  drone_velocity_commander
  sensor_bridge
  DESTINATION lib/${PROJECT_NAME}
)

# ────────────────────────────────────────────────
# Install C++ headers (only if the folder exists)
# ────────────────────────────────────────────────
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/include/")
  install(DIRECTORY include/
    DESTINATION include
  )
endif()

# ────────────────────────────────────────────────
# Python nodes  (ament_python handles the install)
# ────────────────────────────────────────────────
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${PROJECT_NAME}/__init__.py")
  ament_python_install_package(${PROJECT_NAME})
endif()

# Install Python scripts only if they exist
foreach(_script scripts/drone_controller.py scripts/takeoff_node.py scripts/keyboard_flight.py)
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${_script}")
    install(PROGRAMS ${_script}
      DESTINATION lib/${PROJECT_NAME}
    )
  endif()
endforeach()

# ────────────────────────────────────────────────
# Install directories (only those that exist)
# ────────────────────────────────────────────────
foreach(_dir launch config models worlds meshes scripts)
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${_dir}/")
    install(DIRECTORY ${_dir}/
      DESTINATION share/${PROJECT_NAME}/${_dir}
    )
  endif()
endforeach()

if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/spot_mini_mini/mini_ros/urdf/")
  install(DIRECTORY spot_mini_mini/mini_ros/urdf/
    DESTINATION share/${PROJECT_NAME}/spot_mini_mini/mini_ros/urdf
  )
endif()

if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/spot_mini_mini/mini_ros/stl/")
  install(DIRECTORY spot_mini_mini/mini_ros/stl/
    DESTINATION share/${PROJECT_NAME}/spot_mini_mini/mini_ros/stl
  )
endif()

# ────────────────────────────────────────────────
# Register model / resource paths with Gazebo
# (Fortress uses IGN_GAZEBO_RESOURCE_PATH)
# ────────────────────────────────────────────────
set(_dsv_in "${CMAKE_CURRENT_SOURCE_DIR}/env-hooks/${PROJECT_NAME}.dsv.in")
if(EXISTS "${_dsv_in}")
  ament_environment_hooks("${_dsv_in}")
endif()

# ────────────────────────────────────────────────
# Tests
# ────────────────────────────────────────────────


ament_package()