cmake_minimum_required(VERSION 2.8.3)

project(robot_model)

find_package(catkin REQUIRED COMPONENTS
  urdf
  xacro
  gazebo_ros
  gazebo_ros_control
  gazebo_plugins
)
catkin_package()
include_directories(
# include
  ${catkin_INCLUDE_DIRS}
)

find_package(roslaunch)

foreach(dir config launch meshes urdf xacro worlds)
	install(DIRECTORY ${dir}/
		DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/${dir})
endforeach(dir)
