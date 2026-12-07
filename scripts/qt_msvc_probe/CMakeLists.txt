cmake_minimum_required(VERSION 3.21)
project(MEGAQtMSVCPreflight LANGUAGES CXX)

# Isolated real C++ compilation against the SAME Qt and MSVC toolchain
# used by the MEGAsync target; no vcpkg or upstream build required.
if(NOT MSVC)
    message(FATAL_ERROR "MEGA Qt/MSVC preflight requires MSVC")
endif()
if(NOT DEFINED MEGA_COMPAT_MODE OR
   NOT MEGA_COMPAT_MODE MATCHES "^(baseline|stl4043)$")
    message(FATAL_ERROR "MEGA_COMPAT_MODE must be baseline or stl4043")
endif()

if(NOT MEGA_QT_MAJOR MATCHES "^(5|6)$")
    message(FATAL_ERROR "MEGA_QT_MAJOR must be declared by source inspection")
endif()
if(MEGA_QT_MAJOR STREQUAL "6")
    find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui Network Qml Quick QuickControls2 QuickWidgets Svg LinguistTools StateMachine)
    set(MEGA_QT_LIB Qt6::Core)
    set(MEGA_QT_CORE_VERSION ${Qt6Core_VERSION})
    set(MEGA_QT_CORE_DIR ${Qt6Core_DIR})
else()
    find_package(Qt5 5.15 REQUIRED COMPONENTS Core)
    set(MEGA_QT_LIB Qt5::Core)
    set(MEGA_QT_CORE_VERSION ${Qt5Core_VERSION_STRING})
    set(MEGA_QT_CORE_DIR ${Qt5Core_DIR})
endif()
add_executable(MEGAQtMSVCPreflight probe.cpp)
target_link_libraries(MEGAQtMSVCPreflight PRIVATE ${MEGA_QT_LIB})
target_compile_features(MEGAQtMSVCPreflight PRIVATE cxx_std_17)
target_compile_options(MEGAQtMSVCPreflight PRIVATE /WX)

if(MEGA_COMPAT_MODE STREQUAL "stl4043" AND MEGA_QT_MAJOR STREQUAL "5")
    # Do not turn off /WX or suppress C4996 as a whole.
    target_compile_definitions(MEGAQtMSVCPreflight PRIVATE
        _SILENCE_STDEXT_ARR_ITERS_DEPRECATION_WARNING)
endif()

# Record the actual identities from CMake, never guessed from folder names.
file(WRITE "${CMAKE_BINARY_DIR}/probe-environment.txt"
    "compiler=${CMAKE_CXX_COMPILER}\n"
    "compiler_version=${CMAKE_CXX_COMPILER_VERSION}\n"
    "qt_version=${MEGA_QT_CORE_VERSION}\n"
    "qt_core_dir=${MEGA_QT_CORE_DIR}\n"
    "generator=${CMAKE_GENERATOR}\n"
    "mode=${MEGA_COMPAT_MODE}\n")
