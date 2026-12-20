"""
src/make_submission.py

Builds week11_submission.zip, the one file that you upload to QMplus, and shows you what is inside it. Nothing here is
yours to change, and nothing needs to be installed or connected to anything.

    python src/make_submission.py

It first runs monitor.py and the scoreboard, so that outputs/answers.json and outputs/check11_report.txt are up to date, and then puts
four files into the zip, which are report.md, src/monitor.py, outputs/answers.json and outputs/check11_report.txt. It
does not stop you from handing in work that is not finished, since a half finished hand-in is worth more than none, but
it says which parts of the scoreboard still read not yet. Run it again whenever you change the report or monitor.py,
because the scoreboard checks that the zip is newer than your work.
"""

import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["report.md", "src/monitor.py", "outputs/answers.json", "outputs/check11_report.txt"]
ZIP = ROOT / "week11_submission.zip"


def main():
    if not (ROOT / "report.md").exists():
        sys.exit("report.md is not in the folder, so there is nothing to hand in yet. It sits next to README_week11.txt.")
    subprocess.run([sys.executable, str(ROOT / "src" / "monitor.py")], cwd=ROOT, capture_output=True)
    subprocess.run([sys.executable, str(ROOT / "src" / "check11.py"), "--before-zip"], cwd=ROOT, capture_output=True)
    if not (ROOT / "outputs" / "answers.json").exists():
        (ROOT / "outputs").mkdir(exist_ok=True)
        (ROOT / "outputs" / "answers.json").write_text("{}\n")      # nothing could be worked out yet, and the zip is made all the same
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in FILES:
            z.write(ROOT / f, f)
    subprocess.run([sys.executable, str(ROOT / "src" / "check11.py")], cwd=ROOT, capture_output=True)
    print("week11_submission.zip holds")
    with zipfile.ZipFile(ZIP) as z:
        for info in z.infolist():
            print(f"   {info.filename:32s} {info.file_size:8d} bytes")
    print(f"and is {ZIP.stat().st_size} bytes in all, in the folder {ROOT.name}.")
    report = (ROOT / "outputs" / "check11_report.txt").read_text(encoding="utf-8")
    print()
    print(report.rstrip())
    print()
    print("Upload week11_submission.zip to the Week 11 assignment on QMplus. Nothing else has to be uploaded.")


if __name__ == "__main__":
    main()
