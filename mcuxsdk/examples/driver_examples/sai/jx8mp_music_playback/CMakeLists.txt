# SPDX-License-Identifier: BSD-3-Clause

cmake_minimum_required(VERSION 3.22.0)

include(${SdkRootDirPath}/cmake/extension/mcux.cmake)

project(jx8mp_music_playback LANGUAGES C CXX ASM
    PROJECT_BOARD_PORT_PATH ${board_root}/${board}/driver_examples/sai/interrupt_transfer)

if(NOT board STREQUAL "evkmimx8mp" OR NOT CONFIG_TOOLCHAIN STREQUAL "armgcc"
   OR NOT CMAKE_BUILD_TYPE STREQUAL "debug")
    message(FATAL_ERROR "Build this remoteproc example with evkmimx8mp, armgcc and debug")
endif()

include(${SdkRootDirPath}/CMakeLists.txt)

mcux_add_include(
    BASE_PATH ${SdkRootDirPath}
    INCLUDES ${board_root}/${board}/driver_examples/sai/interrupt_transfer
             middleware/multicore/remoteproc
)

set(pcm "${CMAKE_CURRENT_SOURCE_DIR}/song-clip.pcm")
configure_file(playback_pcm.S.in playback_pcm.S @ONLY)
set_source_files_properties("${CMAKE_CURRENT_BINARY_DIR}/playback_pcm.S"
    PROPERTIES OBJECT_DEPENDS "${pcm}")

target_sources(${MCUX_SDK_PROJECT_NAME} PRIVATE
    playback.c "${CMAKE_CURRENT_BINARY_DIR}/playback_pcm.S")
target_compile_definitions(${MCUX_SDK_PROJECT_NAME} PRIVATE BOARD_SAI3_MCLK_HZ=12288000U)
target_link_options(${MCUX_SDK_PROJECT_NAME} PRIVATE
    -Wl,--section-start=.playback_pcm=0x80200000
    -Wl,--section-start=.playback_trace=0x80f00000
)
