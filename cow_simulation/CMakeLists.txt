cmake_minimum_required(VERSION 3.8)
project(cow_simulation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake QUIET)
if(ament_cmake_FOUND)
  find_package(ament_cmake REQUIRED)
  ament_package()
endif()