# generated from ament/cmake/core/templates/nameConfig.cmake.in

# prevent multiple inclusion
if(_covision_drone_spot_micro_CONFIG_INCLUDED)
  # ensure to keep the found flag the same
  if(NOT DEFINED covision_drone_spot_micro_FOUND)
    # explicitly set it to FALSE, otherwise CMake will set it to TRUE
    set(covision_drone_spot_micro_FOUND FALSE)
  elseif(NOT covision_drone_spot_micro_FOUND)
    # use separate condition to avoid uninitialized variable warning
    set(covision_drone_spot_micro_FOUND FALSE)
  endif()
  return()
endif()
set(_covision_drone_spot_micro_CONFIG_INCLUDED TRUE)

# output package information
if(NOT covision_drone_spot_micro_FIND_QUIETLY)
  message(STATUS "Found covision_drone_spot_micro: 0.1.0 (${covision_drone_spot_micro_DIR})")
endif()

# warn when using a deprecated package
if(NOT "" STREQUAL "")
  set(_msg "Package 'covision_drone_spot_micro' is deprecated")
  # append custom deprecation text if available
  if(NOT "" STREQUAL "TRUE")
    set(_msg "${_msg} ()")
  endif()
  # optionally quiet the deprecation message
  if(NOT ${covision_drone_spot_micro_DEPRECATED_QUIET})
    message(DEPRECATION "${_msg}")
  endif()
endif()

# flag package as ament-based to distinguish it after being find_package()-ed
set(covision_drone_spot_micro_FOUND_AMENT_PACKAGE TRUE)

# include all config extra files
set(_extras "")
foreach(_extra ${_extras})
  include("${covision_drone_spot_micro_DIR}/${_extra}")
endforeach()
