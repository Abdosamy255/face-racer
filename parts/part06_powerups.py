# Part 6 - Power-ups
# Owner: part 6 (see team.py)
#
# Items on the road. Drive over one to take it.
#   N  nitro  : fills the boost bar at once (the boost fires)
#   S  shield : the next crash does nothing
#   G  ghost  : drive through cones for 3 seconds
# Both halves of the road have the same items in the same places (fair),
# and each player can take each item once.

import random

import cv2

import config
from parts.part04_game_engine import CAR_H, CAR_W, HALF_WIDTH, ROAD_LEFT, ROAD_TOP, screen_y

KINDS = ["nitro", "shield", "ghost"]
COLOURS = {"nitro": (0, 120, 255), "shield": (255, 200, 80), "ghost": (220, 220, 220)}
LETTERS = {"nitro": "N", "shield": "S", "ghost": "G"}
SIZE = 30


class PowerUp:
    def __init__(self, kind, x, d):
        self.kind = kind
        self.x = x
        self.d = d


def add_powerups(course, seed):
    # put an item every POWERUP_GAP pixels, away from the cones
    rng = random.Random(seed + 1)
    d = config.POWERUP_GAP
    while d < course.length - 500:
        x = rng.uniform(0.15, 0.85)
        if not near_obstacle(course, x, d):
            course.powerups.append(PowerUp(rng.choice(KINDS), x, d))
        d += config.POWERUP_GAP * rng.uniform(0.8, 1.2)


def near_obstacle(course, x, d):
    for o in course.obstacles:
        if abs(o.d - d) < 120 and abs(o.x - x) < 0.25:
            return True
    return False


def check_pickup(car, course):
    # returns the kind the car just took, or None
    for i in range(len(course.powerups)):
        p = course.powerups[i]
        if i in car.taken_powerups:
            continue
        close_ahead = abs(p.d - car.distance) < (CAR_H + SIZE) / 2
        close_side = abs(p.x - car.x) * HALF_WIDTH < (CAR_W + SIZE) / 2
        if close_ahead and close_side:
            car.taken_powerups.add(i)
            use(car, p.kind)
            return p.kind
    return None


def use(car, kind):
    if kind == "nitro":
        car.boost.fill()
    elif kind == "shield":
        car.shield = True
    elif kind == "ghost":
        car.ghost_timer = config.GHOST_TIME_S


def draw_powerups(canvas, half, car, course):
    x0 = ROAD_LEFT + half * HALF_WIDTH
    for i in range(len(course.powerups)):
        if i in car.taken_powerups:
            continue
        p = course.powerups[i]
        y = screen_y(car, p.d)
        if ROAD_TOP - SIZE < y < config.SCREEN_HEIGHT + SIZE:
            cx = int(x0 + p.x * HALF_WIDTH)
            cv2.circle(canvas, (cx, y), SIZE // 2, COLOURS[p.kind], -1, cv2.LINE_AA)
            cv2.circle(canvas, (cx, y), SIZE // 2, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(canvas, LETTERS[p.kind], (cx - 7, y + 7), cv2.FONT_HERSHEY_DUPLEX,
                        0.65, (30, 30, 30), 1, cv2.LINE_AA)
