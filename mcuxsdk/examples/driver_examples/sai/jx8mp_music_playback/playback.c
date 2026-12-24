/* SPDX-License-Identifier: BSD-3-Clause */

#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#include "app.h"
#include "board.h"
#include "fsl_codec_common.h"
#include "fsl_sai.h"
#include "remoteproc.h"

#define HEADPHONE_VOLUME 80U
#define POLL_INTERVAL_MS 10U
#define PLAYBACK_TIMEOUT_MS 25000U

extern const uint8_t playback_pcm_start[];
extern const uint8_t playback_pcm_end[];
extern codec_config_t boardCodecConfig;

static sai_handle_t txHandle;
static codec_handle_t codecHandle;
static volatile bool txDone;
static volatile uint32_t fifoErrors;

__attribute__((section(".playback_trace"), aligned(64)))
static char playbackTrace[256] = "M7 music playback starting\n";

struct playback_resource_table
{
    struct resource_table header;
    uint32_t traceOffset;
    struct fw_rsc_trace trace;
};

__attribute__((section(".resource_table"), used))
const struct playback_resource_table resource_table = {
    .header = {.ver = 1, .num = 1},
    .traceOffset = offsetof(struct playback_resource_table, trace),
    .trace = {
        .type = RSC_TRACE,
        .da = (uint32_t)playbackTrace,
        .len = sizeof(playbackTrace),
        .name = "jx8mp-music",
    },
};

static void txCallback(I2S_Type *base, sai_handle_t *handle, status_t status, void *userData)
{
    if (status == kStatus_SAI_TxIdle)
    {
        txDone = true;
    }
    else if (status == kStatus_SAI_TxError)
    {
        ++fifoErrors;
    }
}

static status_t play(void)
{
    sai_transceiver_t saiConfig;
    sai_transfer_t xfer = {
        .data = (uint8_t *)playback_pcm_start,
        .dataSize = (uintptr_t)playback_pcm_end - (uintptr_t)playback_pcm_start,
    };

    SAI_Init(DEMO_SAI);
    SAI_TransferTxCreateHandle(DEMO_SAI, &txHandle, txCallback, NULL);
    SAI_GetClassicI2SConfig(&saiConfig, DEMO_AUDIO_BIT_WIDTH, kSAI_Stereo, 1U << DEMO_SAI_CHANNEL);
    saiConfig.syncMode = DEMO_SAI_TX_SYNC_MODE;
    saiConfig.masterSlave = DEMO_SAI_MASTER_SLAVE;
    SAI_TransferTxSetConfig(DEMO_SAI, &txHandle, &saiConfig);
    SAI_TxSetBitClockRate(DEMO_SAI, DEMO_AUDIO_MASTER_CLOCK, DEMO_AUDIO_SAMPLE_RATE,
                         DEMO_AUDIO_BIT_WIDTH, DEMO_AUDIO_DATA_CHANNEL);
    BOARD_MASTER_CLOCK_CONFIG();

    status_t status = CODEC_Init(&codecHandle, &boardCodecConfig);
    if (status != kStatus_Success)
    {
        return status;
    }
    status = CODEC_SetVolume(&codecHandle, kCODEC_PlayChannelHeadphoneLeft | kCODEC_PlayChannelHeadphoneRight,
                             HEADPHONE_VOLUME);
    if (status != kStatus_Success)
    {
        return status;
    }
    SDK_DelayAtLeastUs(1000000U, SystemCoreClock);

    (void)snprintf(playbackTrace, sizeof(playbackTrace), "Playing %u bytes of stereo PCM\n",
                   (unsigned int)xfer.dataSize);
    __DSB();
    status = SAI_TransferSendNonBlocking(DEMO_SAI, &txHandle, &xfer);
    if (status != kStatus_Success)
    {
        return status;
    }
    for (uint32_t elapsed = 0; elapsed < PLAYBACK_TIMEOUT_MS && !txDone; elapsed += POLL_INTERVAL_MS)
    {
        SDK_DelayAtLeastUs(POLL_INTERVAL_MS * 1000U, SystemCoreClock);
    }
    if (!txDone)
    {
        SAI_TransferAbortSend(DEMO_SAI, &txHandle);
        return kStatus_Timeout;
    }
    return fifoErrors == 0U ? kStatus_Success : kStatus_SAI_TxError;
}

int main(void)
{
    BOARD_InitHardware();
    status_t status = play();
    (void)snprintf(playbackTrace, sizeof(playbackTrace), "Playback %s (status=%d, FIFO errors=%u)\n",
                   status == kStatus_Success ? "complete" : "failed", (int)status, (unsigned int)fifoErrors);
    __DSB();

    for (;;)
    {
        __WFI();
    }
}
