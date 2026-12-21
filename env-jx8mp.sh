# Source from Bash inside the JX8MP build container.
export ARMGCC_DIR="${ARMGCC_DIR:-$HOME/toolchains/arm-gnu-toolchain-14.2.rel1-x86_64-arm-none-eabi}"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$HOME/toolchains/m7-venv/lib/python3.10/site-packages"
export PATH="$PYTHONPATH/bin:$HOME/toolchains/m7-venv/bin:$ARMGCC_DIR/bin:$PATH"
export CMAKE_BUILD_PARALLEL_LEVEL=5
