# tools/demo_screens.py - pictures of the game screens for the report (no camera needed)
# Owner: part 10 (see team.py)
#
#   python tools/demo_screens.py
#
# Plays a race by itself: player 1 is driven by an autopilot (the same driver as
# the computer rival), player 2 is the computer. Time is fake (1/30 s per frame),
# so the pictures are the same every time. Saves PNGs in results/screens/.

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import cv2

import config
from parts.part02_steering import Steering
from parts.part03_boost import SmileBoost
from parts.part05_game_design import Game
from parts.part07_rival import RivalDriver

SHOTS = {30: "2_countdown", 200: "3_race", 420: "4_race_boost"}   # frame -> file name


def save(game, name, folder, steering, smiles):
    frame = np.full((config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), 60, np.uint8)
    canvas = game.draw(frame, {1: None, 2: None}, steering, smiles, {})
    if name == "6_help":
        game.draw_help(canvas)
    cv2.imwrite(os.path.join(folder, name + ".png"), canvas)
    print("saved", name)


def main():
    folder = os.path.join(config.RESULTS_DIR, "screens")
    os.makedirs(folder, exist_ok=True)
    random.seed(4)

    game = Game(players=1, level=2)
    game.keyboard = True
    steering = {1: Steering(), 2: Steering()}
    smiles = {1: SmileBoost(), 2: SmileBoost()}
    save(game, "1_menu", folder, steering, smiles)

    game.start_race()
    autopilot = RivalDriver(3)
    dt = 1 / 30
    for i in range(3000):
        game.state_start -= dt                    # fake time: move the state clock on
        steer, smiling = autopilot.decide(game.cars[1], game.course, dt)
        game.update(dt, {1: (steer, smiling), 2: (0, False)})
        if i in SHOTS:
            save(game, SHOTS[i], folder, steering, smiles)
        if game.state in ("finish", "name"):
            break
    save(game, "5_finish", folder, steering, smiles)
    save(game, "6_help", folder, steering, smiles)


if __name__ == "__main__":
    main()
