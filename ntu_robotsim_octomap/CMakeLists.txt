cmake_minimum_required(VERSION 3.5)

project(ntu_robotsim_octomap)

find_package(ament_cmake REQUIRED)

# ROS2 build
install(DIRECTORY
  config
  models
  worlds
  launch
  rviz
  scripts
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/piecewise_exploration.py
  DESTINATION lib/${PROJECT_NAME}
)

# setup the environmental hooks for the Gazebo resource path
ament_environment_hooks("${CMAKE_CURRENT_SOURCE_DIR}/hooks/gz_sim_resource_path.dsv.in")

ament_package()
