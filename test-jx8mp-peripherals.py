"""Build and validate the MYD-JX8MP M7 peripheral example set.

The build result checks that each example produces one non-empty ELF and BIN.
Hardware-only checks can be enabled with ``--rpmsg-host``.
"""

import argparse
import csv
import os
from pathlib import Path
import shlex
import subprocess
import sys


# These examples have a complete evkmimx8mp board port in SDK 26.09.00. The
# two I2C board-to-board pairs are build checks for both firmware roles. They
# need a second board and a wired bus for a runtime transfer test.
PROJECTS = {
    "gpio_led": "driver_examples/igpio/led_output",
    "gpt_timer": "driver_examples/gpt/timer",
    "uart_polling": "driver_examples/iuart/polling",
    "i2c_polling_master": "driver_examples/ii2c/polling_b2b_transfer/master",
    "i2c_polling_slave": "driver_examples/ii2c/polling_b2b_transfer/slave",
    "i2c_interrupt_master": "driver_examples/ii2c/interrupt_b2b_transfer/master",
    "i2c_interrupt_slave": "driver_examples/ii2c/interrupt_b2b_transfer/slave",
    "ecspi_loopback": "driver_examples/ecspi/ecspi_loopback",
    "flexcan_loopback": "driver_examples/flexcan/loopback_transfer",
    "sai_interrupt_transfer": "driver_examples/sai/interrupt_transfer",
    "sdma_memory_to_memory": "driver_examples/sdma/memory_to_memory",
    "sdma_scatter_gather": "driver_examples/sdma/scatter_gather",
    "edma_memory_to_memory": "driver_examples/dma3/memory_to_memory",
    "watchdog": "driver_examples/wdog01",
    "enet_txrx": "driver_examples/enet/txrx_transfer",
    "pwm": "driver_examples/ipwm",
    "tmu_temperature": "driver_examples/tmu_2/temperature_polling",
}


def build(sdk, output, name, source_path):
    source = sdk / "examples" / source_path
    if not (source / "CMakeLists.txt").is_file():
        raise FileNotFoundError(f"missing example: {source}")

    work = output / "build" / name
    work.mkdir(parents=True)
    configure = [
        "cmake",
        "-S",
        str(source),
        "-B",
        str(work),
        "-G",
        "Ninja",
        "-Dboard=evkmimx8mp",
        "-DENABLE_ALL_DRIVERS=False",
        f"-DSdkRootDirPath={sdk}",
        "-DHINT=False",
        "-DWEST=TRUE",
        "-DCONFIG_TOOLCHAIN=armgcc",
        f"-DPython3_EXECUTABLE={sys.executable}",
        "-DCMAKE_BUILD_TYPE=debug",
    ]
    log_path = work / "build.log"
    with log_path.open("w") as log:
        for command in (configure, ["cmake", "--build", str(work), "--parallel", "8"]):
            print(*command, file=log, flush=True)
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)

    elf_files = [path for path in work.glob("*.elf") if path.is_file()]
    if len(elf_files) != 1:
        raise ValueError(f"expected one ELF in {work}, found {len(elf_files)}")
    elf = elf_files[0]
    if elf.stat().st_size == 0:
        raise ValueError(f"empty ELF for {name}")
    binary = elf.with_suffix(".bin")
    if not binary.is_file() or binary.stat().st_size == 0:
        raise ValueError(f"missing or empty BIN for {name}")
    return elf.stat().st_size, binary.stat().st_size


def rpmsg_script():
    return """set -eu
device=$1
payload=$2
timeout=$3
test -c "$device"
stty -F "$device" raw -echo -icanon min 0 time 0 || true
exec 3<>"$device"
printf '%s' "$payload" >&3
response=''
if ! IFS= read -r -N "${#payload}" -t "$timeout" response <&3; then
    printf 'timeout waiting for RPMSG echo on %s\\n' "$device" >&2
    exit 2
fi
if [ "$response" != "$payload" ]; then
    printf 'RPMSG echo mismatch, got %s\\n' "$response" >&2
    exit 3
fi
printf 'RPMSG echo passed on %s\\n' "$device"
"""


def test_rpmsg(host, user, device, payload, timeout):
    target = f"{user}@{host}" if user else host
    command = [
        "ssh",
        "-o",
        "ConnectTimeout=8",
        target,
        "bash",
        "-s",
        "--",
        shlex.quote(device),
        shlex.quote(payload),
        shlex.quote(str(timeout)),
    ]
    result = subprocess.run(
        command,
        input=rpmsg_script(),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode:
        output = result.stdout.strip()
        raise ValueError(output or f"ssh exited with status {result.returncode}")


def is_within(path, parent):
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new output directory")
    parser.add_argument(
        "--sdk", type=Path, default=Path(__file__).resolve().parent / "mcuxsdk"
    )
    parser.add_argument(
        "--only", nargs="+", choices=sorted(PROJECTS), help="limit the project set"
    )
    parser.add_argument("--rpmsg-host", help="run the RPMSG tty echo test over SSH")
    parser.add_argument("--rpmsg-user", default="root")
    parser.add_argument("--rpmsg-device", default="/dev/ttyRPMSG30")
    parser.add_argument("--rpmsg-payload", default="jx8mp-rpmsg-test")
    parser.add_argument("--rpmsg-timeout", type=float, default=3.0)
    args = parser.parse_args()

    sdk = args.sdk.resolve()
    output = args.output.resolve()
    if not (sdk / "examples/_boards/evkmimx8mp").is_dir():
        parser.error(f"missing evkmimx8mp board port under {sdk}")
    if not os.getenv("ARMGCC_DIR"):
        parser.error("source env-jx8mp.sh or set ARMGCC_DIR")
    if is_within(output, sdk):
        parser.error("choose a new output directory outside mcuxsdk")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error("choose an empty output directory")
    selected = args.only or list(PROJECTS)
    if len(selected) != len(set(selected)):
        parser.error("do not select the same project more than once")

    output.mkdir(parents=True, exist_ok=True)
    failed = False
    with (output / "report.tsv").open("w", newline="") as stream:
        report = csv.writer(stream, delimiter="\t", lineterminator="\n")
        report.writerow(["project", "path", "status", "elf_bytes", "bin_bytes", "detail"])
        for name in selected:
            source_path = PROJECTS[name]
            try:
                elf_size, bin_size = build(sdk, output, name, source_path)
                row = [name, source_path, "PASS", elf_size, bin_size, "ELF/BIN valid"]
            except (FileNotFoundError, OSError, subprocess.CalledProcessError, ValueError) as error:
                if isinstance(error, subprocess.CalledProcessError):
                    detail = (
                        f"build command failed with status {error.returncode}, "
                        f"see build/{name}/build.log"
                    )
                else:
                    detail = f"{type(error).__name__}: {error}"
                print(f"{name}: {detail}", file=sys.stderr)
                row = [name, source_path, "FAIL", "", "", detail]
                failed = True
            report.writerow(row)
            stream.flush()
            print("\t".join(str(value) for value in row), flush=True)

        if args.rpmsg_host:
            try:
                test_rpmsg(
                    args.rpmsg_host,
                    args.rpmsg_user,
                    args.rpmsg_device,
                    args.rpmsg_payload,
                    args.rpmsg_timeout,
                )
                row = ["rpmsg_tty", args.rpmsg_device, "PASS", "", "", "echo matched"]
            except (OSError, subprocess.CalledProcessError, ValueError) as error:
                detail = f"{type(error).__name__}: {error}"
                print(f"rpmsg_tty: {detail}", file=sys.stderr)
                row = ["rpmsg_tty", args.rpmsg_device, "FAIL", "", "", detail]
                failed = True
            report.writerow(row)
            stream.flush()
            print("\t".join(str(value) for value in row), flush=True)

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
