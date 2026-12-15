# Part 9 - Test lead  -  step 2 of 3: WRITE THE RIGHT ANSWERS BY HAND
# Owner: part 9 (see team.py)
#
#   python part09_test/label_tool.py test_data/session_01 --what tilt
#   python part09_test/label_tool.py test_data/session_01 --what smile
#
# Do this BEFORE running the program on the frames (Lab 5, part 3).
# Each frame is shown; press a key and the next frame comes.
#   tilt : A = LEFT   S = STRAIGHT   D = RIGHT
#   smile: Y = smiling   N = not smiling
#   B = back one frame    Q = save and quit
# Saves labels_tilt.csv or labels_smile.csv in the session folder.

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2

KEYS = {
    "tilt": {ord("a"): "LEFT", ord("s"): "STRAIGHT", ord("d"): "RIGHT"},
    "smile": {ord("y"): "SMILE", ord("n"): "NO"},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--what", required=True, choices=["tilt", "smile"])
    args = ap.parse_args()

    names = sorted(f for f in os.listdir(args.folder) if f.startswith("frame_"))
    labels = [""] * len(names)
    out_path = os.path.join(args.folder, "labels_%s.csv" % args.what)

    # continue an old file if there is one
    if os.path.exists(out_path):
        with open(out_path) as f:
            for line in f.readlines()[1:]:
                i, label = line.strip().split(",")
                labels[int(i)] = label

    keys = KEYS[args.what]
    i = 0
    while 0 <= i < len(names):
        frame = cv2.imread(os.path.join(args.folder, names[i]))
        help_text = "  ".join("%s=%s" % (chr(k).upper(), v) for k, v in keys.items())
        cv2.putText(frame, "%d / %d   now: %s" % (i + 1, len(names), labels[i] or "-"), (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(frame, help_text + "  B=back  Q=quit", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        cv2.imshow("Label %s (part 9)" % args.what, frame)

        key = cv2.waitKey(0) & 0xFF
        if key == ord("q"):
            break
        if key == ord("b"):
            i = max(0, i - 1)
        elif key in keys:
            labels[i] = keys[key]
            i += 1

    with open(out_path, "w") as f:
        f.write("frame,label\n")
        for j in range(len(labels)):
            if labels[j]:
                f.write("%d,%s\n" % (j, labels[j]))
    done = sum(1 for label in labels if label)
    print("Saved %d labels in %s" % (done, out_path))
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
