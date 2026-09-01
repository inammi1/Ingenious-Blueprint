"""Run the POC pipelines and save their real terminal output as UTF-8 evidence."""

from datetime import datetime
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = ROOT / "exports" / "poc_execution" / "POC_Execution_Log.txt"
COMMANDS = [
    ("01 Product drawing OCR extraction", [sys.executable, "scripts/poc_extract.py"]),
    (
        "02 PCB vector extraction",
        [
            sys.executable,
            "scripts/extract_layout_drawings.py",
            "--input-dir",
            "data/training data",
            "--glob",
            "15007E_*.pdf",
            "--dpi",
            "150",
        ],
    ),
    ("03 Automated validation", [sys.executable, "-m", "pytest", "tests", "-q"]),
]


def run_command(log_file, title, command):
    command_text = " ".join(command)
    heading = f"=== {title}: {command_text} ===\n"
    print(heading, end="")
    log_file.write(heading)
    completed = subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    print(completed.stdout, end="")
    log_file.write(completed.stdout)
    log_file.write(f"ExitCode={completed.returncode}\n")
    if completed.returncode:
        raise SystemExit(f"{title} failed with exit code {completed.returncode}")


def main():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("w", encoding="utf-8", newline="\n") as log_file:
        log_file.write(f"INGENIOUS BLUEPRINT | RECORDED POC EXECUTION | {datetime.now().isoformat(timespec='seconds')}\n")
        for title, command in COMMANDS:
            run_command(log_file, title, command)
        output_heading = "\n=== 04 Generated outputs ===\n"
        print(output_heading, end="")
        log_file.write(output_heading)
        for directory in (ROOT / "memory" / "drawing_graph", ROOT / "memory" / "project_summary"):
            for path in sorted(directory.glob("*.json")):
                line = f"[OUTPUT] {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)\n"
                print(line, end="")
                log_file.write(line)
    print(f"Execution log written to {LOG_PATH}")


if __name__ == "__main__":
    main()