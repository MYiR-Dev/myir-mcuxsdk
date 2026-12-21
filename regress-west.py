"""Run all evkmimx8mp Arm GCC projects from a west list_project JSON file."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys


def run(row):
    project = row["project_file"]
    folder = out / project.replace("/", "_")
    folder.mkdir()
    cmd = ["west", "build", "-b", "evkmimx8mp", project, "--toolchain", "armgcc",
           "--config", row["target"], "-d", str(folder / "build"), *row["extra_build_args"]]
    with (folder / "build.log").open("w") as log:
        rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode
    good = not rc and any(elf.stat().st_size and elf.with_suffix(".bin").is_file()
                          and elf.with_suffix(".bin").stat().st_size
                          for elf in (folder / "build").glob("*.elf"))
    return f"{project}\t{'PASS' if good else 'FAIL'}\t{folder.name}/build.log"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = json.loads(args.projects.read_text())
    if not rows or len({r["project_file"] for r in rows}) != len(rows):
        parser.error("expected one configuration per unique project")
    out = args.output.resolve()
    out.mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=4) as pool, (out / "report.tsv").open("w") as report:
        failed = 0
        for line in pool.map(run, sorted(rows, key=lambda r: r["project_file"])):
            print(line, file=report, flush=True)
            failed += "\tFAIL\t" in line
    print(f"{len(rows)-failed}/{len(rows)} passed")
    sys.exit(bool(failed))
