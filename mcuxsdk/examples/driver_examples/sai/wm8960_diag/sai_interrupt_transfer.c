/*
 * Copyright (c) 2016, Freescale Semiconductor, Inc.
 * Copyright 2016-2020, 2025 NXP
 *
 * SPDX-License-Identifier: BSD-3-Clause
 */

#include "app.h"
#include "board.h"
#include "fsl_debug_console.h"
#include "fsl_sai.h"
#include "music.h"
#include "fsl_codec_common.h"

/*******************************************************************************
 * Definitions
 ******************************************************************************/
#ifndef DEMO_CODEC_INIT_DELAY_MS
#define DEMO_CODEC_INIT_DELAY_MS (1000U)
#endif
#ifndef DEMO_CODEC_VOLUME
#define DEMO_CODEC_VOLUME 100U
#endif
/*******************************************************************************
 * Prototypes
 ******************************************************************************/
extern void BOARD_SAI_RXConfig(sai_transceiver_t *config, sai_sync_mode_t sync);
/*******************************************************************************
 * Variables
 ******************************************************************************/
sai_handle_t txHandle           = {0};
static volatile bool isFinished = false;
static volatile status_t callbackStatus;
extern codec_config_t boardCodecConfig;
codec_handle_t codecHandle;

/*******************************************************************************
 * Code
 ******************************************************************************/
static void callback(I2S_Type *base, sai_handle_t *handle, status_t status, void *userData)
{
    callbackStatus = status;
    isFinished = true;
}

void DelayMS(uint32_t ms)
{
    for (uint32_t i = 0; i < ms; i++)
    {
        SDK_DelayAtLeastUs(1000, SystemCoreClock);
    }
}

/*!
 * @brief Main function
 */
int main(void)
{
    sai_transfer_t xfer;
    uint32_t temp = 0;
    sai_transceiver_t saiConfig;

    BOARD_InitHardware();

    PRINTF("MCUX SDK version: %s\r\n", MCUXSDK_VERSION_FULL_STR);

    PRINTF("SAI example started!\n\r");

#if defined(BOARD_Codec_I2C_ReleaseBus)
    BOARD_Codec_I2C_ReleaseBus();
#endif

    /* SAI init */
    SAI_Init(DEMO_SAI);
    PRINTF("SAI3 root %d mux %d div %d/%d gate 0x%08x select 0x%08x MCLK %d\r\n",
           CLOCK_IsRootEnabled(kCLOCK_RootSai3), CLOCK_GetRootMux(kCLOCK_RootSai3),
           CLOCK_GetRootPreDivider(kCLOCK_RootSai3), CLOCK_GetRootPostDivider(kCLOCK_RootSai3),
           AUDIOMIX->CLKEN0, AUDIOMIX->SAI3_MCLK_SEL, DEMO_AUDIO_MASTER_CLOCK);
#ifdef JX8MP_TEST_ENABLE_MCLK1
    CLOCK_EnableClock(kCLOCK_Sai3_Mclk1);
    PRINTF("SAI3 MCLK1 enabled, gate 0x%08x\r\n", AUDIOMIX->CLKEN0);
#endif
    SAI_TransferTxCreateHandle(DEMO_SAI, &txHandle, callback, NULL);
    /* I2S mode configurations */
    SAI_GetClassicI2SConfig(&saiConfig, DEMO_AUDIO_BIT_WIDTH, kSAI_Stereo, 1U << DEMO_SAI_CHANNEL);
    saiConfig.syncMode    = DEMO_SAI_TX_SYNC_MODE;
    saiConfig.masterSlave = DEMO_SAI_MASTER_SLAVE;
    SAI_TransferTxSetConfig(DEMO_SAI, &txHandle, &saiConfig);

    /* set bit clock divider */
    SAI_TxSetBitClockRate(DEMO_SAI, DEMO_AUDIO_MASTER_CLOCK, DEMO_AUDIO_SAMPLE_RATE, DEMO_AUDIO_BIT_WIDTH,
                          DEMO_AUDIO_DATA_CHANNEL);
    /* sai rx configurations */
    BOARD_SAI_RXCONFIG(&saiConfig, DEMO_SAI_RX_SYNC_MODE);
    /* master clock configurations */
    BOARD_MASTER_CLOCK_CONFIG();

#if defined DEMO_BOARD_CODEC_INIT
    DEMO_BOARD_CODEC_INIT();
#else
    status_t codecStatus = CODEC_Init(&codecHandle, &boardCodecConfig);
    PRINTF("CODEC_Init status=%d\r\n", (int)codecStatus);
    if (codecStatus != kStatus_Success)
    {
        while (1) {}
    }
    codecStatus = CODEC_SetVolume(&codecHandle, kCODEC_PlayChannelHeadphoneLeft | kCODEC_PlayChannelHeadphoneRight,
                                  DEMO_CODEC_VOLUME);
    PRINTF("CODEC_SetVolume status=%d\r\n", (int)codecStatus);
    if (codecStatus != kStatus_Success)
    {
        while (1) {}
    }
#endif
    /* delay for codec output stable */
    DelayMS(DEMO_CODEC_INIT_DELAY_MS);

    /*  xfer structure */
    temp          = (uint32_t)music;
    xfer.data     = (uint8_t *)temp;
    xfer.dataSize = MUSIC_LEN;
    status_t transferStatus = SAI_TransferSendNonBlocking(DEMO_SAI, &txHandle, &xfer);
    PRINTF("SAI transfer status=%d TCSR=0x%08x TCR3=0x%08x TCR4=0x%08x\r\n",
           (int)transferStatus, DEMO_SAI->TCSR, DEMO_SAI->TCR3, DEMO_SAI->TCR4);
    for (uint32_t waitMs = 0U; waitMs < 2000U && !isFinished; ++waitMs)
    {
        DelayMS(1U);
    }
    PRINTF("SAI finished=%d TCSR=0x%08x TCR3=0x%08x TCR4=0x%08x\r\n",
           isFinished, DEMO_SAI->TCSR, DEMO_SAI->TCR3, DEMO_SAI->TCR4);

    PRINTF("TCR2=0x%08x MCR=0x%08x callback status=%d\r\n",
           DEMO_SAI->TCR2, DEMO_SAI->MCR, (int)callbackStatus);
    if (isFinished && callbackStatus == kStatus_SAI_TxIdle)
    {
        PRINTF("SAI TX completed\r\n");
    }
    else
    {
        PRINTF("SAI TX did not complete\r\n");
    }
    SAI_TransferTerminateSend(DEMO_SAI, &txHandle);
    while (1)
    {
    }
}
