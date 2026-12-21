
if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.model)
    mcux_component_version(0.24.1)
    mcux_add_source(
        SOURCES models/NXP/version_1/*.h
                models/NXP/version_1/*.bin
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        INCLUDES models/NXP/version_1
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.hifi4)
    mcux_component_version(0.24.1)
    mcux_add_source(
        SOURCES RT685_HiFi4/rdsp_utilities_public/rdsp_memory_utils_public/*.c
                RT685_HiFi4/rdsp_utilities_public/rdsp_memory_utils_public/*.h
                RT685_HiFi4/lib/include/public/*.h
                Doc/*.pdf
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_library(
        LIBS RT685_HiFi4/lib/libvoicespot.a
        TOOLCHAINS xcc xtensa
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        INCLUDES RT685_HiFi4/lib/include
                 RT685_HiFi4/rdsp_utilities_public/rdsp_memory_utils_public
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.fusionf1)
    mcux_component_version(0.24.1)
    mcux_add_source(
        SOURCES RT595_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public/*.c
                RT595_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public/*.h
                RT595_FusionF1/lib/include/public/*.h
                Doc/*.pdf
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_library(
        LIBS RT595_FusionF1/lib/libvoicespot.a
        TOOLCHAINS xcc xtensa
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        INCLUDES RT595_FusionF1/lib/include
                 RT595_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm7_RT106x)
    mcux_component_version(0.24.1)
    mcux_add_library(
        LIBS ARM_CortexM7/lib/libvoicespot.a
        TOOLCHAINS mcux
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS mcux
        INCLUDES ARM_CortexM7/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm7_RT1170)
    mcux_component_version(0.24.1)
    mcux_add_library(
        LIBS ARM_CortexM7/lib/libvoicespot.a
        TOOLCHAINS mcux
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS mcux
        INCLUDES ARM_CortexM7/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm4_iMX8MM)
    mcux_component_version(0.24.1)
    mcux_add_library(
        LIBS ARM_CortexM4/lib/libvoicespot.a
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS armgcc
        INCLUDES ARM_CortexM4/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm7_iMX8MP)
    mcux_component_version(0.24.1)
    mcux_add_library(
        LIBS ARM_CortexM7/lib/libvoicespot.a
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS armgcc
        INCLUDES ARM_CortexM7/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm7_iMX95)
    mcux_component_version(0.24.2)
    mcux_add_library(
        LIBS i.MX95_CortexM7/lib/libvoicespot.a
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS armgcc
        INCLUDES i.MX95_CortexM7/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.cm33)
    mcux_component_version(0.24.1)
    mcux_add_armgcc_configuration(
        CC  "-DVOICE_SPOT"
    )
    mcux_add_source(
        SOURCES Doc/*.pdf
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_source(
        SOURCES ARM_CortexM33/lib/include/public/*.h
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_source(
        SOURCES ARM_CortexM33/rdsp_utilities_public/include/*.h
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_library(
        LIBS ARM_CortexM33/lib/libvoicespot.a
        TOOLCHAINS armgcc
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS armgcc
        INCLUDES ARM_CortexM33/lib/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        TOOLCHAINS armgcc
        INCLUDES ARM_CortexM33/rdsp_utilities_public/include
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()

if(CONFIG_MCUX_COMPONENT_middleware.voice_spot.fusionf1_imx8ULP)
    mcux_component_version(0.24.1)
    mcux_add_xtensa_configuration(
        CC  "-DVOICE_SPOT"
    )
    mcux_add_source(
        SOURCES iMX8ULP_FusionF1/lib/include/public/*.h
                iMX8ULP_FusionF1/rdsp_utilities_public/include/*.h
                iMX8ULP_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public/*.c
                iMX8ULP_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public/*.h
                Doc/*.pdf
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_library(
        LIBS iMX8ULP_FusionF1/lib/libvoicespot.a
        TOOLCHAINS xcc xtensa
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
    mcux_add_include(
        INCLUDES iMX8ULP_FusionF1/lib/include
                 iMX8ULP_FusionF1/rdsp_utilities_public/include
                 iMX8ULP_FusionF1/rdsp_utilities_public/rdsp_memory_utils_public
        BASE_PATH ${SdkRootDirPath}/middleware/audio_voice/components/voice_spot/
    )
endif()
