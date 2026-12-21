"""Build the MYD-JX8MP M7 firmware set outside the SDK checkout."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys

from elftools.elf.elffile import ELFFile


APPS = {
    "hello_world": "demo_apps/hello_world",
    "rpmsg_lite_pingpong_rtos_linux_remote": "multicore_examples/rpmsg_lite_pingpong_rtos_linux/remote",
    "rpmsg_lite_str_echo_rtos": "multicore_examples/rpmsg_lite_str_echo_rtos/remote",
    "sai_low_power_audio": "demo_apps/sai_low_power_audio",
}


def verify(elf, binary, memory):
    base, size = (0, 0x20000) if memory == "TCM" else (0x80000000, 0x1000000)
    data = binary.read_bytes()
    with elf.open("rb") as stream:
        image = ELFFile(stream)
        entry = image.header.e_entry
        if image.header.e_machine != "EM_ARM" or not base <= entry < base + size:
            raise ValueError(f"invalid {memory} entry: {entry:#x}")
        table = image.get_section_by_name(".resource_table")
        if not table or not table.data():
            raise ValueError("missing resource table")
        if not 8 <= len(data) <= size or struct.unpack_from("<I", data, 4)[0] != entry:
            raise ValueError("unexpected BIN length or reset vector")
        return hex(entry), len(data), hashlib.sha256(data).hexdigest()


def build(sdk, out, name, memory, experimental):
    config = "debug" if memory == "TCM" else "ddr_debug"
    stem = f"imx8mp_m7_{memory}_{name}"
    work = out / "build" / stem
    work.mkdir(parents=True)
    cmd = ["cmake", "-S", str(sdk / "examples" / APPS[name]), "-B", str(work),
           "-G", "Ninja", "-Dboard=evkmimx8mp", "-DENABLE_ALL_DRIVERS=False",
           f"-DSdkRootDirPath={sdk}", "-DWEST=TRUE", "-DHINT=False",
           "-DCONFIG_TOOLCHAIN=armgcc", f"-DPython3_EXECUTABLE={sys.executable}",
           f"-DCMAKE_BUILD_TYPE={config}"]
    with (work / "build.log").open("w") as log:
        for args in (cmd, ["cmake", "--build", str(work), "--parallel", "8"]):
            print(*args, file=log, flush=True)
            subprocess.run(args, stdout=log, stderr=subprocess.STDOUT, check=True)
    elf, = work.glob("*.elf")
    binary = elf.with_suffix(".bin")
    result = verify(elf, binary, memory)
    dest = out / ("experimental" if experimental else "firmware")
    dest.mkdir(exist_ok=True)
    for src in (elf, binary):
        shutil.copyfile(src, dest / (stem + src.suffix))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new output directory")
    parser.add_argument("--sdk", type=Path, default=Path(__file__).resolve().parent / "mcuxsdk")
    parser.add_argument("--experimental-ddr-audio", action="store_true")
    args = parser.parse_args()
    sdk, out = args.sdk.resolve(), args.output.resolve()
    if not (sdk / "examples/_boards/evkmimx8mp").is_dir() or not os.getenv("ARMGCC_DIR"):
        parser.error("check SDK and ARMGCC_DIR")
    if out.exists() or out.is_relative_to(sdk):
        parser.error("choose a new directory outside mcuxsdk")
    out.mkdir(parents=True)
    failed = False
    with (out / "report.tsv").open("w", newline="") as stream:
        report = csv.writer(stream, delimiter="\t", lineterminator="\n")
        report.writerow(["app", "memory", "support", "build", "entry", "bytes", "bin_sha256"])
        for name in APPS:
            for memory in ("TCM", "DDR"):
                experimental = name == "sai_low_power_audio" and memory == "DDR"
                if experimental and not args.experimental_ddr_audio:
                    continue
                row = [name, memory, "experimental" if experimental else "sdk"]
                try:
                    result = build(sdk, out, name, memory, experimental)
                    row.extend(["PASS", *result])
                except (subprocess.CalledProcessError, OSError, ValueError) as error:
                    print(error, file=sys.stderr)
                    row.extend(["FAIL", "", "", ""])
                    failed = True
                report.writerow(row)
                stream.flush()
                print(*row[:6], flush=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
