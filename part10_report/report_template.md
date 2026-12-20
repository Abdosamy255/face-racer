# Face Racer — Final Report (short text version)

Computational Perception · Capstone Project 5 · Minia National University
Team 3: the Galacticos · Names: see `team.txt` (not on GitHub)

> The full report is `part10_report/report.pdf` (5 pages). This file is the same results in short.
> Numbers come from `results/summary.md` (made by `part09_test/evaluate.py`).

## 1. The game in one sentence

Two players steer their cars by tilting (or turning) their heads and fill a speed boost by smiling; the first car over the line wins.

## 2. Pipeline

```
camera frame -> YuNet faces (1) -> left / right players (1)
             -> eye line angle (atan2) - own straight angle -> dead zone -> smoothing (2) -> steer
             -> face turned upright -> Haar smile detector every 2 frames -> average -> 3 checks in a row (3) -> smiling
             -> cars, road, cones, collisions (4) + power-ups (6) + computer rival (7)
             -> screens, levels, sound (5) -> leaderboard (8)
```

## 3. Parts and owners

| # | Part |
|---|------|
| 1 | Face tracker |
| 2 | Steering |
| 3 | Boost |
| 4 | Game engine |
| 5 | Game design (+ main.py) |
| 6 | Power-ups |
| 7 | Computer rival |
| 8 | Leaderboard |
| 9 | Test lead |
| 10 | Report and risks |

## 4. Test

**Protocol.** 2 sessions of 200 frames, 1 person (a team member, consent form signed). The first 2 s of every
session are the calibration and are not scored. Each frame was labelled by hand LEFT / STRAIGHT / RIGHT and SMILE / NO
before the program was run.

| | Result |
|---|---|
| Tilt accuracy | 89.0 % (301 frames) |
| Smile accuracy | 93.4 % (301 frames) |
| Delay, head moves -> car turns | 42 ms |
| Delay, smile -> smile detected | 53 ms |
| Speed on the lab PC | 10.2 ms per frame |

Tilt: right answer (rows) vs program (columns)

| | LEFT | STRAIGHT | RIGHT |
|---|---|---|---|
| LEFT | 90 | 1 | 1 |
| STRAIGHT | 21 | 121 | 10 |
| RIGHT | 0 | 0 | 57 |

Smile: right answer (rows) vs program (columns)

| | SMILE | NO |
|---|---|---|
| SMILE | 146 | 20 |
| NO | 0 | 135 |

Most tilt mistakes are STRAIGHT read as LEFT or RIGHT, in short runs while the head starts to tilt.
The smile detector never reported a smile on a normal face; most missed smiles are the first or last
frames of a smile (it needs 3 checks in a row).

## 5. Limits: when it fails

- A face turned too far to the side, or covered by a hand, is lost; after 8 frames the car drives straight.
- Two players who sit too close may swap sides for a moment.
- Talking or laughing can look like a smile.
- Strong light from behind (a window) makes YuNet miss faces.
- Smoothing makes the car react about 42 ms late; less smoothing makes it shake.
- Only one person was tested.

## 6. Risks and consent

See `part10_report/risks_and_consent.md`: short races for the neck, the smile is never read as a feeling,
each player is calibrated to their own face, recordings only with a signed consent form, keyboard mode
for players who cannot tilt or smile.

## 7. Conclusion

Head tilt steering and the smile boost work in real time (about 10 ms per frame). Two first ideas failed in
testing and were replaced: a 320 px detection (tilt too rough) and a mouth-width smile (36.9 %). With more
time we would test more people and let each player change the sensitivity in the menu.
