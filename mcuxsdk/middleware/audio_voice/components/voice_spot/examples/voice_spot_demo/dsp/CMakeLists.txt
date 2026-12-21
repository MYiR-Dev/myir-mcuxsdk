#
# Copyright 2024 NXP
#
# SPDX-License-Identifier: BSD-3-Clause

cmake_minimum_required(VERSION 3.22.0)

include(${SdkRootDirPath}/cmake/extension/mcux.cmake)

project(dsp_voice_spot_demo LANGUAGES C CXX ASM PROJECT_BOARD_PORT_PATH middleware/audio_voice/components/voice_spot/examples/_boards/${board}/voice_spot_demo)

include(${SdkRootDirPath}/CMakeLists.txt)
mcux_add_source(
    SOURCES main_dsp.c
)

include(${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/examples/_boards/${board}/voice_spot_demo/${core_id}/reconfig.cmake OPTIONAL)

include(${SdkRootDirPath}/examples/dsp_examples/${core_id}.cmake)
