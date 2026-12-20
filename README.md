# Face Racer

Computational Perception · Capstone Project (Project 5 of 10)

**Steer with your head. Smile for a speed boost.**
Two players sit side by side in front of one camera. Each one tilts their head to steer
their car, and a smile fills the boost bar. Avoid the cones; the first car over the line wins.
One player can race against the computer.

## Requirements

- **Python 3.10** (tested on 3.10 and 3.13)
- **opencv-contrib-python 4.8 or newer** (the YuNet face detector, and the Haar smile detector,
  which OpenCV 5 keeps only in the contrib package) and **numpy**.
  If `opencv-python` is already installed, remove it first: `pip uninstall -y opencv-python`
- A webcam (or use `--keyboard` to play without one)

```bash
pip install -r requirements.txt
```

## Run it

```bash
python main.py --players 1      # the main command: 1 player against the computer
python main.py                  # camera, 2 players
python main.py --players 1      # 1 player against the computer
python main.py --level 2        # level 1, 2 or 3
python main.py --camera 1       # another camera
python main.py --keyboard       # no camera: P1 = A / D + W (smile), P2 = J / L + I
```

In the menu: **1 / 2** players, **L** level, **SPACE** start, **H** help, **Q** quit.
Before every race the players look straight with a normal face for 2 seconds (calibration).

The smallest working version is the menu screen: it shows LEFT, STRAIGHT or RIGHT
above each face, from the head's tilt.

## Files: one file per part

```
main.py                         the live loop (part 5)
config.py                       every number in one place
team.py                         the ten parts
models/                         the YuNet face detector (Lab 6)
parts/
  part01_face_tracker.py        1  Face tracker: finds both faces, keeps left and right apart
  part02_steering.py            2  Steering: head tilt with atan2, own straight position, smoothing
  part03_boost.py               3  Boost: the smile, smoothing, when the boost fires
  part04_game_engine.py         4  Game engine: road, cars, obstacles, collisions
  part05_game_design.py         5  Game design: screens, levels, sound, fair rules
  part06_powerups.py            6  Power-ups: nitro, shield, ghost
  part07_rival.py               7  Computer rival
  part08_leaderboard.py         8  Leaderboard: best times kept between games
part09_test/                    9  Test lead
  record_frames.py              step 1: record 200 frames
  label_tool.py                 step 2: label each frame by hand (tilt, smile)
  evaluate.py                   step 3: accuracy, delay, speed -> results/summary.md
part10_report/                  10 Report and risks
tools/demo_screens.py           pictures of every screen for the report (part 10)
tools/make_submission.py        builds the zip we hand in (part 10)
```

## The test (part 9)

```bash
python part09_test/record_frames.py --session 1 --consent yes
python part09_test/label_tool.py test_data/session_01 --what tilt
python part09_test/label_tool.py test_data/session_01 --what smile
python part09_test/evaluate.py
```

**Test data and correct answers.** Every session folder `test_data/session_XX/` holds the
200 frames (`frame_000.jpg` ...), `times.csv` (the time of each frame), and the correct
answers labelled by hand: `labels_tilt.csv` (LEFT / STRAIGHT / RIGHT for every frame) and
`labels_smile.csv` (yes / no for every frame). `evaluate.py` compares the program's answers
with these and writes `results/summary.md`.

## The zip we hand in

```bash
python tools/make_submission.py --team <team number> --leader "<team leader's name>"
```

It checks that the test data, labels, results, report (`part10_report/report.pdf`) and
`team.txt` are all there, then makes `<team> - <leader> - Face Racer.zip`.

## Lab 7's expressions

Part 3 finds the smile with OpenCV's Haar smile detector (`models/haarcascade_smile.xml`),
on the lower half of the face after turning it upright with the eye angle. If you copy your Lab 7 file next to `main.py`
as `lab7.py`, with a function `expressions(face_image)` that returns a dict with `"happy"`,
part 3 uses it instead.

## Care

This is a game: the smile value says nothing about how a person feels (Lab 7).
Rounds are short (under a minute) so nobody strains their neck.
Test frames show real people, so they are not uploaded here (see `.gitignore`).
