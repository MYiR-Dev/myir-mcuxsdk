# MYD-JX8MP M7 音乐播放测试

示例通过 SAI3 和 WM8960 播放一段 18 秒的双声道音乐。PCM 取自本次板测使用的
`song.mp3` 第 8 到 26 秒，格式为 48 kHz、16 位、小端、双声道。构建时 PCM
和播放代码会链接到同一个 ELF，12.288 MHz MCLK 由 M7 配置。

## 在开发板上验证

使用 MYD-JX8MP RPMSG 设备树。该设备树将 SAI3 和 I2C3 留给 M7，并保留
从 `0x80000000` 开始的 16 MiB M7 DDR 区域。将耳机插入底板的耳机口。
把 `jx8mp_music_playback_cm7.elf` 复制到开发板，然后用 root 执行以下命令。
如果 M7 当前在运行其他示例，先停止对应业务和固件。如果 debugfs 尚未挂载，
先执行 `mount -t debugfs debugfs /sys/kernel/debug`。

```sh
(
    set -eu
    rproc=/sys/class/remoteproc/remoteproc0
    if [ "$(cat "$rproc/state")" != offline ]; then
        echo 'Stop the current M7 firmware before running the test.' >&2
        exit 1
    fi
    previous_fw=$(cat "$rproc/firmware")
    install -m 0644 jx8mp_music_playback_cm7.elf /lib/firmware/
    restore_firmware() {
        if [ "$(cat "$rproc/state")" = running ]; then
            echo stop > "$rproc/state"
        fi
        printf '%s\n' "$previous_fw" > "$rproc/firmware"
    }
    trap restore_firmware EXIT
    echo jx8mp_music_playback_cm7.elf > "$rproc/firmware"
    echo start > "$rproc/state"
    sleep 22
    cat /sys/kernel/debug/remoteproc/remoteproc0/trace0
)
```

启动后约一秒开始播放。听到音乐且显示
`Playback complete (status=0, FIFO errors=0)` 即通过。脚本结束时会停止
测试固件并恢复之前的固件名。

## 从 SDK 源码构建

在 SDK 仓库根目录使用已配置 Arm GNU Toolchain 的构建环境。

```sh
source env-jx8mp.sh
out=$(mktemp -d /tmp/jx8mp-music.XXXXXX)
cmake -S mcuxsdk/examples/driver_examples/sai/jx8mp_music_playback \
    -B "$out" -G Ninja \
    -Dboard=evkmimx8mp -DENABLE_ALL_DRIVERS=False -DSdkRootDirPath="$PWD/mcuxsdk" \
    -DHINT=False -DWEST=TRUE -DCONFIG_TOOLCHAIN=armgcc \
    -DPython3_EXECUTABLE="$(command -v python3)" -DCMAKE_BUILD_TYPE=debug
cmake --build "$out"
```

产物位于 `$out/jx8mp_music_playback_cm7.elf`。remoteproc 根据 ELF
段地址把代码加载到 TCM，把 PCM 和 trace 分别加载到保留 DDR 的
`0x80200000` 和 `0x80f00000`。
