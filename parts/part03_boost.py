# Part 3 - Boost
# Owner: part 3 (see team.py)
#
# A smile fills the boost bar. When the bar is full, the boost fires:
# the car is 1.6x faster for 2 seconds.
#
# The smile value (0..1):
#   - If lab7.py (from Lab 7) is next to main.py, we use its expressions() and take "happy".
#   - If not, we use OpenCV's Haar smile detector (models/haarcascade_smile.xml):
#       1. straighten the face with the eye angle (a tilted head still gives an upright mouth)
#       2. cut the lower half of the face, grey + equalizeHist (light does not matter as much)
#       3. count how many windows the detector says "smile" (many = a big smile)
#     We first measured the mouth width from the 5 face points, but in our test it could
#     not tell a smile from a normal face (37% right). The detector got about 85%.
#
# Stay fast: the smile is checked every 2 frames, not every frame.
# Steady: a moving average of the last 4 values (Lab 7), and the player must smile
#         for 3 checks in a row before it counts (Lab 4), so one bad frame does nothing.
# The smile value is only a game input: it says nothing about how a person feels (Lab 7).

from collections import deque

import cv2

import config
from parts.part02_steering import tilt_angle

try:
    from lab7 import expressions
    SMILE_METHOD = "Lab 7 expressions"
except ImportError:
    expressions = None
    SMILE_METHOD = "Haar smile detector"

if not hasattr(cv2, "CascadeClassifier"):
    # OpenCV 5 moved the Haar detector to the "contrib" package
    raise SystemExit("The smile detector needs opencv-contrib-python:\n"
                     "  pip uninstall -y opencv-python\n"
                     "  pip install opencv-contrib-python")
smile_detector = cv2.CascadeClassifier(config.SMILE_MODEL)


def mouth_picture(frame, face):
    # the lower half of the face, turned upright, grey, 120 px wide
    centre = (face.x + face.w / 2, face.y + face.h / 2)
    turn = cv2.getRotationMatrix2D(centre, tilt_angle(face), 1.0)
    upright = cv2.warpAffine(frame, turn, (frame.shape[1], frame.shape[0]))
    x, y, w, h = int(face.x), int(face.y), int(face.w), int(face.h)
    mouth = upright[max(0, y + h // 2):y + h, max(0, x):x + w]
    if mouth.size == 0:
        return None
    grey = cv2.equalizeHist(cv2.cvtColor(mouth, cv2.COLOR_BGR2GRAY))
    height = max(1, int(120 * grey.shape[0] / grey.shape[1]))
    return cv2.resize(grey, (120, height))


def smile_value(frame, face):
    # 0 = no smile ... 1 = big smile
    if expressions is not None:
        x, y, w, h = int(face.x), int(face.y), int(face.w), int(face.h)
        crop = frame[max(0, y):y + h, max(0, x):x + w]
        happy = expressions(crop).get("happy", 0)
        if happy > 1:                    # some labs give percent
            happy = happy / 100
        return happy

    mouth = mouth_picture(frame, face)
    if mouth is None:
        return 0.0
    # minNeighbors=0: keep every window that said "smile" and just count them
    hits = smile_detector.detectMultiScale(mouth, scaleFactor=1.05, minNeighbors=0, minSize=(30, 12))
    return min(1.0, len(hits) / config.SMILE_HITS_FULL)


class SmileBoost:

    def __init__(self):
        self.recent = deque(maxlen=config.SMILE_AVERAGE)
        self.smile = 0.0                    # moving average of the smile value
        self.in_a_row = 0                   # smiling checks in a row
        self.smiling = False
        self.frame_count = 0

    def update(self, frame, face):
        # called every frame
        self.frame_count += 1
        if self.frame_count % config.SMILE_EVERY != 0:
            return self.smiling                  # not this frame: keep the last answer

        if face is None:
            value = 0.0
        else:
            value = smile_value(frame, face)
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
