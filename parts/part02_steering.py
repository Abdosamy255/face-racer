# Part 2 - Steering
# Owner: part 2 (see team.py)
#
# Turns the head's movement into steering for the car.
#
# 1. Tilt: the angle of the line between the two eyes, with math.atan2.
#    Eyes level -> 0 degrees. Head tilted to the right -> positive angle.
#    Turn: when the face turns right/left, the nose moves away from the middle of the eyes.
#    We use whichever of the two is stronger, so tilting OR turning both work.
# 2. Each player's own straight position: nobody holds their head perfectly level,
#    so before the race we measure each player's "straight" angle and subtract it.
# 3. Dead zone: a few degrees around straight still count as straight.
# 4. Smoothing: a moving average so the car does not shake (but not too long, or it reacts late).

import math

import config


def tilt_angle(face):
    # angle of the eye line in degrees
    left, right = face.eyes_left_to_right()
    dx = right[0] - left[0]
    dy = right[1] - left[1]
    return math.degrees(math.atan2(dy, dx))


def turn_amount(face):
    # how far the nose is from the middle of the eyes, measured ALONG the eye line
    # (so tilting the head does not count as turning), compared with the eye distance
    left, right = face.eyes_left_to_right()
    dx = right[0] - left[0]
    dy = right[1] - left[1]
    eye_distance = math.hypot(dx, dy)
    if eye_distance < 1:
        return 0.0
    nose_x = face.nose[0] - (left[0] + right[0]) / 2
    nose_y = face.nose[1] - (left[1] + right[1]) / 2
    return (nose_x * dx + nose_y * dy) / (eye_distance * eye_distance)


def to_steer(value, dead_zone, full):
    # inside the dead zone -> 0, then grows in a straight line to -1 / +1 at "full"
    if abs(value) < dead_zone:
        return 0.0
    if value > 0:
        amount = (value - dead_zone) / (full - dead_zone)
    else:
        amount = (value + dead_zone) / (full - dead_zone)
    return max(-1.0, min(1.0, amount))


class Steering:

    def __init__(self):
        self.straight = 0.0       # this player's own straight angle
        self.straight_turn = 0.0  # this player's own straight nose position
        self.samples = []         # angles collected while calibrating
        self.turn_samples = []
        self.value = 0.0          # smoothed steering, -1 (full left) .. +1 (full right)
        self.angle = 0.0          # last tilt, after removing the straight angle
        self.turn = 0.0           # last turn, after removing the straight position
        self.using = "TILT"       # which movement is steering now (shown on the screen)

    # ---------- calibration: look straight for 2 seconds ----------

    def add_sample(self, face):
        if face is not None:
            self.samples.append(tilt_angle(face))
            self.turn_samples.append(turn_amount(face))

    def finish_calibration(self):
        if len(self.samples) > 0:
            self.samples.sort()
            self.straight = self.samples[len(self.samples) // 2]    # median
            self.turn_samples.sort()
            self.straight_turn = self.turn_samples[len(self.turn_samples) // 2]
        self.samples = []
        self.turn_samples = []

    # ---------- every frame ----------

    def update(self, face):
        if face is None:
            target = 0.0                      # no face: drive straight
        else:
            self.angle = tilt_angle(face) - self.straight
            self.turn = turn_amount(face) - self.straight_turn
            by_tilt = to_steer(self.angle, config.DEAD_ZONE, config.FULL_TILT)
            by_turn = to_steer(self.turn, config.TURN_DEAD_ZONE, config.FULL_TURN)
            # use the stronger of the two
            if abs(by_turn) > abs(by_tilt):
                target = by_turn
                self.using = "TURN"
            else:
                target = by_tilt
                self.using = "TILT"

        # moving average: new value = old + 35% of the difference
        self.value = self.value + config.STEER_SMOOTH * (target - self.value)
        return self.value

    def info(self):
        # short text for the screen, e.g. "TILT +12" or "TURN +15"
        if self.using == "TURN":
            return "TURN %+d" % (self.turn * 100)
        return "TILT %+d" % self.angle

    def label(self):
        # what the smallest working version shows on the screen
        if self.value < -0.15:
            return "LEFT"
        if self.value > 0.15:
            return "RIGHT"
        return "STRAIGHT"
