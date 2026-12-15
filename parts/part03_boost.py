# Part 3 - Boost
# Owner: part 3 (see team.py)
#
# A smile fills the boost bar. When the bar is full, the boost fires:
# the car is 1.6x faster for 2 seconds.
#
# The smile value (0..1):
#   - If lab7.py (from Lab 7) is next to main.py, we use its expressions() and take "happy".
#   - If not, we measure the mouth: a smile makes the mouth wider compared to the eyes.
#     Each player's neutral mouth is measured before the race (calibration).
#
# Stay fast: the smile is checked every 2 frames, not every frame.
# Steady: a moving average of the last 4 values (Lab 7), and the player must smile
#         for 3 checks in a row before it counts (Lab 4), so one bad frame does nothing.
# The smile value is only a game input: it says nothing about how a person feels (Lab 7).

import math
from collections import deque

import config

try:
    from lab7 import expressions
    SMILE_METHOD = "Lab 7 expressions"
except ImportError:
    expressions = None
    SMILE_METHOD = "mouth width"


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def mouth_ratio(face):
    # mouth width divided by the distance between the eyes (so it does not
    # change when the player moves closer to the camera)
    eyes = distance(face.eye_a, face.eye_b)
    if eyes == 0:
        return 0
    return distance(face.mouth_a, face.mouth_b) / eyes


class SmileBoost:

    def __init__(self):
        self.neutral = None                 # this player's normal mouth ratio
        self.samples = []
        self.recent = deque(maxlen=config.SMILE_AVERAGE)
        self.smile = 0.0                    # moving average of the smile value
        self.in_a_row = 0                   # smiling checks in a row
        self.smiling = False
        self.frame_count = 0

    # ---------- calibration: a neutral face for 2 seconds ----------

    def add_sample(self, face):
        if face is not None:
            self.samples.append(mouth_ratio(face))

    def finish_calibration(self):
        if len(self.samples) > 0:
            self.samples.sort()
            self.neutral = self.samples[len(self.samples) // 2]
        self.samples = []

    # ---------- the smile value of one face ----------

    def smile_value(self, frame, face):
        if expressions is not None:
            x, y, w, h = int(face.x), int(face.y), int(face.w), int(face.h)
            crop = frame[max(0, y):y + h, max(0, x):x + w]
            happy = expressions(crop).get("happy", 0)
            if happy > 1:                    # some labs give percent
                happy = happy / 100
            return happy

        if self.neutral is None:
            return 0.0
        value = (mouth_ratio(face) - self.neutral) / config.SMILE_RANGE
        return max(0.0, min(1.0, value))

    # ---------- every frame ----------

    def update(self, frame, face):
        self.frame_count += 1
        if self.frame_count % config.SMILE_EVERY != 0:
            return self.smiling                  # not this frame: keep the last answer

        if face is None:
            value = 0.0
        else:
            value = self.smile_value(frame, face)
        self.recent.append(value)
        self.smile = sum(self.recent) / len(self.recent)

        if self.smile >= config.SMILE_ON:
            self.in_a_row += 1
        else:
            self.in_a_row = 0
        self.smiling = self.in_a_row >= config.SMILE_FRAMES_NEEDED
        return self.smiling


class BoostBar:
    # the bar on the screen; part 4's car uses it

    def __init__(self):
        self.level = 0.0          # 0 = empty, 1 = full
        self.firing = False       # True while the boost is on

    def update(self, smiling, dt):
        if self.firing:
            self.level -= dt / config.BOOST_TIME_S          # empty it in 2 s
            if self.level <= 0:
                self.level = 0
                self.firing = False
        elif smiling:
            self.level += config.BOOST_FILL_PER_S * dt
            if self.level >= 1:                             # full: fire!
                self.level = 1
                self.firing = True

    def fill(self):
        # the nitro power-up (part 6) fills the bar at once
        self.level = 1
        self.firing = True
