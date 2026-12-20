# Make the zip file we hand in (part 10)
#
#   python tools/make_submission.py --team 5 --leader "Full Name"
#
# Makes "<team> - <leader> - Face Racer.zip" next to main.py, with:
#   - the full code (every .py file, models/, README.md, requirements.txt)
#   - test_data/: the recorded frames of every session + times.csv
#                 + labels_tilt.csv and labels_smile.csv (the correct answers, labelled by hand)
#   - results/:   results.csv and summary.md from part09_test/evaluate.py
#   - the report: part10_report/report.pdf (3-5 pages)
#   - team.txt:   every student's full name and the parts they did
#
# Before zipping it checks that nothing is missing and prints what it found.

import argparse
import os
import zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder

SKIP_FOLDERS = {"__pycache__", "sounds", ".git", "Claude outputs"}
CODE_TYPES = (".py", ".md", ".txt", ".onnx", ".xml")     # only the program's own files


def code_files():
    # every file of the program, without the folders made while playing
    files = []
    for root, folders, names in os.walk(HERE):
        folders[:] = [d for d in folders if d not in SKIP_FOLDERS
                      and d not in ("test_data", "results", "recordings")]
        for name in names:
            if not name.endswith(CODE_TYPES):
                continue
            files.append(os.path.join(root, name))
    return files


def folder_files(folder):
    files = []
    for root, folders, names in os.walk(os.path.join(HERE, folder)):
        for name in names:
            files.append(os.path.join(root, name))
    return files


def check(problems):
    # the test data: every session needs its frames and BOTH label files
    sessions = []
    test_dir = os.path.join(HERE, "test_data")
    if os.path.isdir(test_dir):
        sessions = sorted(d for d in os.listdir(test_dir) if d.startswith("session_"))
    if not sessions:
        problems.append("no test data: record with part09_test/record_frames.py")
    for s in sessions:
        folder = os.path.join(test_dir, s)
        frames = [f for f in os.listdir(folder) if f.endswith(".jpg")]
        for need in ("times.csv", "labels_tilt.csv", "labels_smile.csv"):
            if not os.path.exists(os.path.join(folder, need)):
                problems.append("%s has no %s" % (s, need))
        print("  test_data/%s: %d frames" % (s, len(frames)))

    for need in ("results/summary.md", "results/results.csv",
                 "part10_report/report.pdf", "team.txt", "README.md"):
        if not os.path.exists(os.path.join(HERE, need)):
            problems.append("missing " + need)
    return sessions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True, help="team number")
    ap.add_argument("--leader", required=True, help="team leader's name")
    ap.add_argument("--force", action="store_true", help="make the zip even if something is missing")
    args = ap.parse_args()

    print("Checking...")
    problems = []
    check(problems)
    if problems:
        print("\nMissing:")
        for p in problems:
            print("  -", p)
        if not args.force:
            print("\nFix these first (or add --force to zip anyway).")
            return

    files = code_files() + folder_files("test_data") + folder_files("results")
    report = os.path.join(HERE, "part10_report", "report.pdf")
    if os.path.exists(report):
        files.append(report)

    zip_name = "%s - %s - Face Racer.zip" % (args.team, args.leader)
    zip_path = os.path.join(HERE, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.write(path, os.path.join("Face Racer", os.path.relpath(path, HERE)))

    size_mb = os.path.getsize(zip_path) / 1024 / 1024
    print("\nMade: %s  (%d files, %.1f MB)" % (zip_name, len(files), size_mb))


if __name__ == "__main__":
    main()
