# Copyright 2025 Enactic, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

cmake_minimum_required(VERSION 3.8)
project(openarm_description)

# Keep directory symlinks as links when ament scans files for a symlink
# install. This must precede find_package(ament_cmake), which registers that
# scan.
install(CODE "cmake_policy(SET CMP0009 NEW)")

find_package(ament_cmake REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(model_contracts test TIMEOUT 180)
endif()

# Exclude each product's documentation previews by their asset-relative directory.
# Textures in vendor image directories are runtime assets.
file(
  GLOB component_previews CONFIGURE_DEPENDS
  RELATIVE "${CMAKE_CURRENT_SOURCE_DIR}/assets"
  "${CMAKE_CURRENT_SOURCE_DIR}/assets/*/*/.preview")
set(preview_excludes)
foreach(preview IN LISTS component_previews)
  list(
    APPEND
    preview_excludes
    PATTERN
    "${preview}"
    EXCLUDE
    PATTERN
    "${preview}/*"
    EXCLUDE)
endforeach()
install(
  DIRECTORY assets
  DESTINATION share/${PROJECT_NAME}
  ${preview_excludes})

foreach(install_dir launch presets rviz scripts)
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${install_dir}")
    install(DIRECTORY ${install_dir} DESTINATION share/${PROJECT_NAME})
  endif()
endforeach()

install(FILES urdf/openarm.urdf.xacro urdf/component.urdf.xacro
        DESTINATION share/${PROJECT_NAME}/urdf)

ament_package()
