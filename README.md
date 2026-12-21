# MYD-JX8MP M7 SDK 26.09.00

Source: NXP SDK_26_09_00_MIMX8ML8xxxKZ.zip, SHA-256
`9ab675a268816f5dd948a08eb575a944317f5e22d4e5da721ab8944f18044e04`.
The vendor source, manifests, licenses and SBOM are preserved. This is a
single-repository SDK snapshot, not a set of nested Git checkouts.
Do not run west update in it. Review component licenses before redistribution.

## Build inside the JX8MP container

Tested with Python 3.10, Arm GNU Toolchain 14.2.Rel1, CMake 3.30.9,
Ninja 1.13.0 and West 1.5.0. The container already has the tools below
`$HOME/toolchains`. To recreate the Python environment on Ubuntu 22.04:

```bash
python3 -m venv --without-pip "$HOME/toolchains/m7-venv"
/usr/bin/pip3 install --target "$HOME/toolchains/m7-venv/lib/python3.10/site-packages" -r requirements-jx8mp.txt
```

Extract Arm GNU Toolchain under `$HOME/toolchains` or set ARMGCC_DIR to
its root. In a fresh shell, run from this repository:

```bash
source env-jx8mp.sh
out=$(mktemp -d "$HOME/bsp/jx8mp-test.XXXXXX")
python3 build-jx8mp.py "$out/demos" --experimental-ddr-audio
```

The build uses CMake/Ninja without a West workspace or network access.
The evkmimx8mp board selects its M7 automatically. Every run requires a
new output directory. See report.tsv for entry points, sizes and BIN hashes.
The firmware directory contains the seven SDK-supported pairs. Omit the
experimental flag to build only these. The extra DDR audio pair is isolated
in experimental/: NXP excludes ddr_debug for this demo. Linking is not
evidence of working low-power audio or equivalence to the vendor binaries.
Check memory ownership, RPMsg, UART4 and audio on hardware before release.

## Reproduce the West regression

From the repository root after sourcing the environment, register the
local manifest once on a new clone. No project fetch is needed.

```bash
west init -l manifests
cd mcuxsdk
for cfg in debug ddr_debug; do
    west list_project -p examples -b evkmimx8mp -t armgcc -c "$cfg" -o "$out/$cfg.json" || exit 1
    python3 ../regress-west.py "$out/$cfg.json" "$out/$cfg" || exit 1
done
```

The baseline is 65 debug and 15 ddr_debug builds, each with a nonempty
BIN and ELF. This counts configurations, not distinct applications.
See the [NXP CLI guide](https://docs.mcuxpresso.nxp.com/mcuxsdk/latest/gsd/run_project.html)
and [audio notes](mcuxsdk/examples/_boards/evkmimx8mp/demo_apps/sai_low_power_audio/example_board_readme.md).
