# Part 7 - Computer rival
# Owner: part 7 (see team.py)
#
# A car that drives itself, for a player who plays alone.
# It uses the SAME car and the SAME rules as the players (part 4), so it is fair.
#
# How it drives, every 0.25 s (it is a bit slow to react, so it can be beaten):
#   1. Look ahead: which cones are in the next RIVAL_LOOK_AHEAD pixels?
#   2. Try 7 places across the road and pick the one farthest from those cones
#      (a power-up nearby makes a place more attractive).
#   3. Steer towards that place.
# It "smiles" (fills its boost) some of the time; harder levels smile more,
# and easier levels sometimes make a mistake.

import random

import config

PLACES = [0.15, 0.27, 0.39, 0.5, 0.61, 0.73, 0.85]


class RivalDriver:

    def __init__(self, level):
        self.level = level
        self.target = 0.5
        self.timer = 0.0
        self.smiling = False
        self.rng = random.Random(level * 7)
        self.mistake_chance = {1: 0.25, 2: 0.12, 3: 0.04}[level]
        self.smile_chance = {1: 0.35, 2: 0.5, 3: 0.65}[level]

    def decide(self, car, course, dt):
        # returns (steer -1..1, smiling True/False)
        self.timer -= dt
        if self.timer <= 0:
            self.timer = config.RIVAL_REACTION_S
            self.target = self.choose_place(car, course)
            self.smiling = self.rng.random() < self.smile_chance

        steer = (self.target - car.x) * 4          # steer harder when far from the target
        steer = max(-1.0, min(1.0, steer))
        return steer, self.smiling

    def choose_place(self, car, course):
        if self.rng.random() < self.mistake_chance:
            return self.rng.choice(PLACES)          # a mistake: a random place

        cones = []
        for o in course.obstacles:
            ahead = o.d - car.distance
            if 0 < ahead < config.RIVAL_LOOK_AHEAD:
                cones.append(o)

        best, best_score = 0.5, None
        for place in PLACES:
            score = 1.0                              # free road
            for o in cones:
                score = min(score, abs(o.x - place))   # distance to the closest cone
            score -= abs(place - car.x) * 0.15        # prefer not to move too far
            for i in range(len(course.powerups)):
                p = course.powerups[i]
                ahead = p.d - car.distance
                if i not in car.taken_powerups and 0 < ahead < config.RIVAL_LOOK_AHEAD:
                    if abs(p.x - place) < 0.1:
                        score += 0.2                  # go for the power-up
            if best_score is None or score > best_score:
                best, best_score = place, score
        return best
