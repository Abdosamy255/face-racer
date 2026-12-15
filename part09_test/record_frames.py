# Part 9 - Test lead  -  step 1 of 3: RECORD THE TEST FRAMES
# Owner: part 9 (see team.py)
#
#   python part09_test/record_frames.py --session 1 --consent yes
#
# Records 200 frames of ONE player. What the player should do:
#   - first 2 seconds: look straight with a normal face (this is the calibration)
#   - then tilt the head left, straight, right... and smile sometimes, slowly and quickly
# Keys: SPACE start   Q quit
#
# Saves test_data/session_01/frame_000.jpg ... and times.csv (the time of every frame,
# needed to measure the delay in milliseconds).

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2

import config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", type=int, required=True)
    ap.add_argument("--frames", type=int, default=200)
    ap.add_argument("--consent", required=True, choices=["yes"],
                    help="the person in front of the camera agreed to be recorded")
    ap.add_argument("--camera", type=int, default=config.CAMERA_INDEX)
    args = ap.parse_args()

    folder = os.path.join(config.TEST_DIR, "session_%02d" % args.session)
    os.makedirs(folder, exist_ok=True)
    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    recording = False
    count = 0
    start = 0
    times = []

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
        if config.MIRROR:
            frame = cv2.flip(frame, 1)

        if recording:
            t = time.perf_counter() - start
            cv2.imwrite(os.path.join(folder, "frame_%03d.jpg" % count), frame)
            times.append(t)
            count += 1
            if count >= args.frames:
                break

        show = frame.copy()          # draw the instructions on a copy, not on the saved frame
        if not recording:
            text = "SPACE: start recording %d frames" % args.frames
        elif time.perf_counter() - start < config.CALIBRATION_S:
            text = "Look straight, normal face  (%d)" % count
        else:
            text = "Tilt left / right, smile sometimes  (%d)" % count
        cv2.putText(show, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow("Record test frames (part 9)", show)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" ") and not recording:
            recording = True
            start = time.perf_counter()

    with open(os.path.join(folder, "times.csv"), "w") as f:
        f.write("frame,seconds\n")
        for i in range(len(times)):
            f.write("%d,%.4f\n" % (i, times[i]))
    print("Saved %d frames in %s. Now label them with label_tool.py" % (count, folder))
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
