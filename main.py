# main.py - the live game
# Owner: part 5 (see team.py)  (puts the parts together)
#
#   python main.py                 the camera, 2 players
#   python main.py --players 1     one player against the computer
#   python main.py --keyboard      no camera: player 1 = A / D and W (smile),
#                                  player 2 = J / L and I  (to test, or as a backup in the demo)
#
# The live loop (Lab 1): read a frame -> find faces -> steer + smile -> update the game -> draw -> keys

import argparse
import time

import cv2
import numpy as np

import config
from parts.part01_face_tracker import FaceTracker, face_crop
from parts.part02_steering import Steering
from parts.part03_boost import SmileBoost
from parts.part05_game_design import Game
from team import print_team

WINDOW = "Face Racer"
KEY_HOLD_S = 0.25          # keyboard mode: one key press steers for 0.25 s


def keyboard_inputs(keys_down, now):
    # keyboard mode: steering and smiling from the last key presses
    inputs = {}
    for p, left, right, smile in ((1, "a", "d", "w"), (2, "j", "l", "i")):
        steer = 0.0
        if now - keys_down.get(left, -10) < KEY_HOLD_S:
            steer = -1.0
        if now - keys_down.get(right, -10) < KEY_HOLD_S:
            steer = 1.0
        smiling = now - keys_down.get(smile, -10) < 0.6
        inputs[p] = (steer, smiling)
    return inputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=config.CAMERA_INDEX)
    parser.add_argument("--players", type=int, default=2, choices=[1, 2])
    parser.add_argument("--level", type=int, default=1, choices=[1, 2, 3])
    parser.add_argument("--keyboard", action="store_true")
    args = parser.parse_args()

    print_team()
    cap = None
    if not args.keyboard:
        cap = cv2.VideoCapture(args.camera)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        if not cap.isOpened():
            print("Could not open the camera. Try: python main.py --camera 1  or  --keyboard")
            return

    tracker = FaceTracker(players=2)
    steering = {1: Steering(), 2: Steering()}
    smiles = {1: SmileBoost(), 2: SmileBoost()}
    game = Game(players=args.players, level=args.level)
    game.keyboard = args.keyboard
    keys_down = {}
    show_help = False

    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW, config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
    last = time.perf_counter()

    while True:
        now = time.perf_counter()
        dt = min(now - last, 0.05)          # never more than 0.05 s, even after a pause
        last = now

        # ---------- 1) camera and faces ----------
        if cap is not None:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
            if config.MIRROR:
                frame = cv2.flip(frame, 1)
            tracker.players = game.players
            faces = tracker.update(frame)
        else:
            frame = np.full((config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), 40, np.uint8)
            faces = {1: None, 2: None}

        # ---------- 2) steering and smile ----------
        if game.state == "calibrate":
            for p in (1, 2):
                steering[p].add_sample(faces[p])
                smiles[p].add_sample(faces[p])

        if args.keyboard:
            inputs = keyboard_inputs(keys_down, now)
        else:
            inputs = {}
            for p in (1, 2):
                steer = steering[p].update(faces[p])
                smiling = smiles[p].update(frame, faces[p])
                inputs[p] = (steer, smiling)

        # ---------- 3) the game ----------
        if game.update(dt, inputs) == "calibrated":
            for p in (1, 2):
                steering[p].finish_calibration()
                smiles[p].finish_calibration()
            game.start_race()

        crops = {}
        for p in (1, 2):
            if faces[p] is not None:
                crops[p] = face_crop(frame, faces[p])

        canvas = game.draw(frame, faces, steering, smiles, crops)
        if show_help:
            game.draw_help(canvas)
        cv2.imshow(WINDOW, canvas)

        # ---------- 4) keys ----------
        key = cv2.waitKey(1) & 0xFF
        if key == 255:
            continue
        if key == ord("q") or key == 27:
            break
        if game.state == "name":
            game.handle_key(key)             # typing a name: every key goes to the game
            continue
        if key == ord("h"):
            show_help = not show_help
        else:
            keys_down[chr(key)] = now
            game.handle_key(key)

    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
