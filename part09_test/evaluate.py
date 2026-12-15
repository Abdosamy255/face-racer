# Part 9 - Test lead  -  step 3 of 3: MEASURE
# Owner: part 9 (see team.py)
#
#   python part09_test/evaluate.py
#
# For every session in test_data/ that has labels, we run THE SAME parts as the game
# (face tracker, steering, smile) on the frames, in order, and compare with the labels:
#   - tilt accuracy  : how often LEFT / STRAIGHT / RIGHT is right
#   - smile accuracy : how often smiling / not smiling is right
#   - delay          : when the label changes (the head moves), how many milliseconds
#                      until the program shows the new answer
#   - speed          : milliseconds per frame
# The first 2 seconds are the calibration (straight, normal face) and are not counted.
# Writes results/results.csv and results/summary.md for the report.

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

import cv2

import config
from parts.part01_face_tracker import FaceTracker
from parts.part02_steering import Steering
from parts.part03_boost import SmileBoost

TILT = ["LEFT", "STRAIGHT", "RIGHT"]
SMILE = ["SMILE", "NO"]


def read_csv(path):
    rows = {}
    if not os.path.exists(path):
        return rows
    with open(path) as f:
        for line in f.readlines()[1:]:
            a, b = line.strip().split(",")
            rows[int(a)] = b
    return rows


def run_session(folder):
    # run the parts over the frames; returns predictions, times and ms per frame
    times = read_csv(os.path.join(folder, "times.csv"))
    names = sorted(f for f in os.listdir(folder) if f.startswith("frame_"))

    tracker = FaceTracker(players=1)
    steering = Steering()
    smile = SmileBoost()
    calibrated = False
    tilt_pred, smile_pred, seconds, ms = {}, {}, {}, []

    for i in range(len(names)):
        frame = cv2.imread(os.path.join(folder, names[i]))
        t = float(times.get(i, i / 30))
        seconds[i] = t
        start = time.perf_counter()
        face = tracker.update(frame)[1]

        if t < config.CALIBRATION_S:                  # the first 2 s: calibration
            steering.add_sample(face)
            smile.add_sample(face)
            continue
        if not calibrated:
            steering.finish_calibration()
            smile.finish_calibration()
            calibrated = True

        steering.update(face)
        smiling = smile.update(frame, face)
        ms.append((time.perf_counter() - start) * 1000)
        tilt_pred[i] = steering.label()
        smile_pred[i] = "SMILE" if smiling else "NO"
    return tilt_pred, smile_pred, seconds, ms


def accuracy(labels, pred):
    frames = [i for i in labels if i in pred]
    if not frames:
        return 0.0, 0
    right = sum(1 for i in frames if labels[i] == pred[i])
    return right / len(frames), len(frames)


def confusion(labels, pred, classes):
    # rows = right answer, columns = what the program said
    table = {}
    for a in classes:
        for b in classes:
            table[(a, b)] = 0
    for i in labels:
        if i in pred and labels[i] in classes:
            table[(labels[i], pred[i])] += 1
    return table


def delays(labels, pred, seconds):
    # for every change in the labels: time until the program shows the new label (max 1.5 s)
    result = []
    frames = sorted(i for i in labels if i in pred)
    for k in range(1, len(frames)):
        a, b = frames[k - 1], frames[k]
        if labels[a] == labels[b]:
            continue
        new = labels[b]
        for j in frames[k:]:
            if seconds[j] - seconds[b] > 1.5:
                break
            if pred[j] == new:
                result.append((seconds[j] - seconds[b]) * 1000)
                break
    return result


def mean(values):
    return sum(values) / len(values) if values else 0.0


def main():
    sessions = sorted(d for d in os.listdir(config.TEST_DIR) if d.startswith("session_"))
    os.makedirs(config.RESULTS_DIR, exist_ok=True)
    rows = []
    all_tilt_labels, all_tilt_pred = {}, {}
    all_smile_labels, all_smile_pred = {}, {}

    for s in sessions:
        folder = os.path.join(config.TEST_DIR, s)
        tilt_labels = read_csv(os.path.join(folder, "labels_tilt.csv"))
        smile_labels = read_csv(os.path.join(folder, "labels_smile.csv"))
        if not tilt_labels and not smile_labels:
            print("skip %s: no labels yet" % s)
            continue
        tilt_pred, smile_pred, seconds, ms = run_session(folder)

        tilt_acc, n_tilt = accuracy(tilt_labels, tilt_pred)
        smile_acc, n_smile = accuracy(smile_labels, smile_pred)
        tilt_delay = delays(tilt_labels, tilt_pred, seconds)
        smile_delay = delays(smile_labels, smile_pred, seconds)
        rows.append([s, n_tilt, tilt_acc, n_smile, smile_acc, mean(tilt_delay), mean(smile_delay), mean(ms)])
        print("%s  tilt %5.1f%% (%d frames)  smile %5.1f%% (%d frames)  delay tilt %4.0f ms  smile %4.0f ms  %4.1f ms/frame"
              % (s, tilt_acc * 100, n_tilt, smile_acc * 100, n_smile, mean(tilt_delay), mean(smile_delay), mean(ms)))

        for i in tilt_labels:                      # keep everything for the totals
            if i in tilt_pred:
                all_tilt_labels[(s, i)] = tilt_labels[i]
                all_tilt_pred[(s, i)] = tilt_pred[i]
        for i in smile_labels:
            if i in smile_pred:
                all_smile_labels[(s, i)] = smile_labels[i]
                all_smile_pred[(s, i)] = smile_pred[i]

    if not rows:
        print("No labelled sessions. Record with record_frames.py, label with label_tool.py.")
        return
    write_results(rows, all_tilt_labels, all_tilt_pred, all_smile_labels, all_smile_pred)


def write_results(rows, tl, tp, sl, sp):
    with open(os.path.join(config.RESULTS_DIR, "results.csv"), "w") as f:
        f.write("session,tilt_frames,tilt_accuracy,smile_frames,smile_accuracy,tilt_delay_ms,smile_delay_ms,ms_per_frame\n")
        for r in rows:
            f.write("%s,%d,%.3f,%d,%.3f,%.0f,%.0f,%.1f\n" % tuple(r))

    tilt_acc, n_tilt = accuracy(tl, tp)
    smile_acc, n_smile = accuracy(sl, sp)
    lines = ["# Test results", "",
             "| Measure | Result |", "|---|---|",
             "| Tilt accuracy (%d frames) | %.1f %% |" % (n_tilt, tilt_acc * 100),
             "| Smile accuracy (%d frames) | %.1f %% |" % (n_smile, smile_acc * 100),
             "| Delay, head moves -> car turns | %.0f ms |" % mean([r[5] for r in rows]),
             "| Delay, smile -> smile detected | %.0f ms |" % mean([r[6] for r in rows]),
             "| Speed | %.1f ms per frame |" % mean([r[7] for r in rows]), "",
             "## Tilt: right answer (rows) vs program (columns)", "",
             "| | " + " | ".join(TILT) + " |", "|---|---|---|---|"]
    table = confusion(tl, tp, TILT)
    for a in TILT:
        lines.append("| %s | " % a + " | ".join(str(table[(a, b)]) for b in TILT) + " |")
    lines += ["", "## Smile: right answer (rows) vs program (columns)", "",
              "| | SMILE | NO |", "|---|---|---|"]
    table = confusion(sl, sp, SMILE)
    for a in SMILE:
        lines.append("| %s | " % a + " | ".join(str(table[(a, b)]) for b in SMILE) + " |")
    with open(os.path.join(config.RESULTS_DIR, "summary.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\nWrote results/results.csv and results/summary.md")


if __name__ == "__main__":
    main()
