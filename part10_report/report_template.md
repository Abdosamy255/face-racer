# Face Racer — Final Report

Computational Perception · Capstone Project · Minya National University
Team: the Galacticos · Report owner (part 10): [name]

> Target length: 3–5 pages. Replace every [ ]. Numbers come from `results/summary.md`
> (made by `part09_test/evaluate.py`). Screen pictures come from `tools/demo_screens.py`.

## 1. The game in one sentence

Two players steer their cars by tilting their heads and fill a speed boost by smiling; the first car over the line wins.

## 2. Pipeline

```
camera frame -> YuNet faces (1) -> left / right players (1)
             -> eye line angle (atan2) - own straight angle -> dead zone -> smoothing (2) -> steer
             -> mouth width / eye distance (or Lab 7 happy) every 2 frames -> average -> 3 checks in a row (3) -> smiling
             -> cars, road, cones, collisions (4) + power-ups (6) + computer rival (7)
             -> screens, levels, sound (5) -> leaderboard (8)
```

## 3. Parts and owners

| # | Part | Owner |
|---|------|-------|
| 1 | Face tracker | [name] |
| 2 | Steering | [name] |
| 3 | Boost | [name] |
| 4 | Game engine | [name] |
| 5 | Game design (+ main.py) | [name] |
| 6 | Power-ups | [name] |
| 7 | Computer rival | [name] |
| 8 | Leaderboard | [name] |
| 9 | Test lead | [name] |
| 10 | Report and risks | [name] |

## 4. Test

**Protocol.** [number] sessions of 200 frames, [number] different people. The first 2 s of every
session are the calibration. Each frame was labelled by hand LEFT / STRAIGHT / RIGHT and SMILE / NO
before the program was run.

| | Result |
|---|---|
| Tilt accuracy | [ ] |
| Smile accuracy | [ ] |
| Delay, head moves -> car turns | [ ] ms |
| Delay, smile -> smile detected | [ ] ms |
| Speed on the lab PC | [ ] ms per frame |

[Paste the two confusion tables from results/summary.md and say which mistakes happen most.]

## 5. Limits: when it fails

[Keep the list from your tests. Check these:]
- A face turned too far to the side, or covered by a hand, is lost; after 8 frames the car drives straight.
- Two players who sit too close may swap sides for a moment.
- The mouth-width smile is rough: a wide open mouth (talking, laughing) counts as a smile; some people smile with a small mouth change.
- Strong light from behind (a window) makes YuNet miss faces.
- Smoothing makes the car react [ ] ms late; less smoothing makes it shake.

## 6. Risks and consent

[See part10_report/risks_and_consent.md and summarise it here.]

## 7. Conclusion

[What worked, what you would improve with more time.]
