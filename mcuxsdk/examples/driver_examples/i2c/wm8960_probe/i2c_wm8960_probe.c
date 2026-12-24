#include "board.h"
#include "app.h"
#include "fsl_debug_console.h"
#include "fsl_i2c.h"

int main(void)
{
    uint8_t data[2] = {0U, 0U};
    i2c_master_transfer_t transfer = {
        .slaveAddress = 0x1AU,
        .direction = kI2C_Write,
        .subaddress = 0,
        .subaddressSize = 0,
        .data = data,
        .dataSize = sizeof(data),
        .flags = kI2C_TransferDefaultFlag,
    };
    status_t status;

    BOARD_InitHardware();
    PRINTF("WM8960 I2C probe start\r\n");
    status = I2C_MasterTransferBlocking(BOARD_CODEC_I2C, &transfer);
    PRINTF("WM8960 I2C write status=%d\r\n", (int)status);
    while (1)
    {
    }
}
