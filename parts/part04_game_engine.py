# Part 4 - Game engine
# Owner: part 4 (see team.py)
#
# The road, the cars, the obstacles and the collisions.
#
# The road is split in two halves: player 1 drives on the left half, player 2
# (or the computer) on the right half. Both halves have exactly the same
# obstacles in the same places, so the race is fair.
#
# Positions:
#   car.x        = where the car is across its half (0 = left edge, 1 = right edge)
#   car.distance = how far it has driven, in pixels
# Every speed is in pixels per SECOND and is multiplied by dt (the time since the
# last frame), so the game runs at the same speed on a fast or a slow computer.

import random

import cv2
import numpy as np

import config
from parts.part03_boost import BoostBar

ROAD_TOP = 150                # the road starts under the top bar
HALF_WIDTH = 300              # each player's half of the road
ROAD_LEFT = (config.SCREEN_WIDTH - 2 * HALF_WIDTH) // 2
CAR_Y = 630                   # cars are always drawn at this height on the screen
CAR_W, CAR_H = 46, 80
CONE = 34                     # size of an obstacle


class Obstacle:
    def __init__(self, x, d):
        self.x = x                # across the half, 0..1
        self.d = d                # distance along the road


class Course:
    # the same road for both players

    def __init__(self, length, gap, seed):
        self.length = length
        self.obstacles = []
        self.powerups = []        # part 6 fills this
        rng = random.Random(seed)
        d = 900
        while d < length - 400:
            self.obstacles.append(Obstacle(rng.uniform(0.15, 0.85), d))
            if rng.random() < 0.25:                    # sometimes two cones side by side
                self.obstacles.append(Obstacle(rng.uniform(0.15, 0.85), d + 40))
            d += gap * rng.uniform(0.7, 1.3)


class Car:

    def __init__(self, name, colour):
        self.name = name
        self.colour = colour      # BGR
        self.x = 0.5
        self.distance = 0.0
        self.speed = 0.0
        self.boost = BoostBar()
        self.hit_timer = 0.0      # > 0 while slowed after a crash
        self.hits = 0
        self.shield = False       # part 6
        self.ghost_timer = 0.0    # part 6
        self.hit_obstacles = set()
        self.taken_powerups = set()
        self.finish_time = None

    def update(self, dt, steer, smiling, race_time, length):
        if self.finish_time is not None:
            return
        self.boost.update(smiling, dt)

        # sideways: steer is -1..1
        self.x += steer * config.SIDE_SPEED * dt
        self.x = max(0.08, min(0.92, self.x))

        # forward
        self.speed = config.BASE_SPEED
        if self.boost.firing:
            self.speed *= config.BOOST_SPEED
        if self.hit_timer > 0:
            self.speed *= config.HIT_SPEED
            self.hit_timer -= dt
        self.ghost_timer -= dt
        self.distance += self.speed * dt

        if self.distance >= length:
            self.distance = length
            self.finish_time = race_time

    def check_hits(self, course):
        # returns True if the car just hit an obstacle
        for i in range(len(course.obstacles)):
            o = course.obstacles[i]
            if i in self.hit_obstacles:
                continue
            close_ahead = abs(o.d - self.distance) < (CAR_H + CONE) / 2
            close_side = abs(o.x - self.x) * HALF_WIDTH < (CAR_W + CONE) / 2
            if close_ahead and close_side:
                self.hit_obstacles.add(i)
                if self.ghost_timer > 0:
                    return False          # ghost: drives through
                if self.shield:
                    self.shield = False   # the shield takes the hit
                    return False
                self.hit_timer = config.HIT_SLOW_S
                self.hits += 1
                return True
        return False


# ---------------- drawing ----------------

def screen_y(car, d):
    # where something at distance d appears on the screen, for this car's half
    return int(CAR_Y - (d - car.distance))


def draw_half(canvas, half, car, course, t):
    # half = 0 (left) or 1 (right)
    x0 = ROAD_LEFT + half * HALF_WIDTH
    top, bottom = ROAD_TOP, config.SCREEN_HEIGHT
    cv2.rectangle(canvas, (x0, top), (x0 + HALF_WIDTH, bottom), (70, 70, 70), -1)   # asphalt

    # lane marks that move down as the car drives (every 120 px of road)
    first = int((car.distance - 200) // 120) * 120
    for d in range(first, first + 900, 120):
        y = screen_y(car, d)
        cv2.line(canvas, (x0 + HALF_WIDTH // 2, y), (x0 + HALF_WIDTH // 2, y - 50), (200, 200, 200), 3)

    # finish line: black and white squares
    y = screen_y(car, course.length)
    if top - 20 < y < bottom:
        for i in range(0, HALF_WIDTH, 20):
            for row in range(2):
                colour = (255, 255, 255) if (i // 20 + row) % 2 == 0 else (0, 0, 0)
                cv2.rectangle(canvas, (x0 + i, y - 20 + row * 10), (x0 + i + 20, y - 10 + row * 10), colour, -1)

    # obstacles: orange cones
    for o in course.obstacles:
        y = screen_y(car, o.d)
        if top - CONE < y < bottom + CONE:
            cx = int(x0 + o.x * HALF_WIDTH)
            points = np.array([[cx, y - CONE // 2], [cx - CONE // 2, y + CONE // 2],
                               [cx + CONE // 2, y + CONE // 2]], np.int32)
            cv2.fillPoly(canvas, [points], (0, 140, 255))
            cv2.line(canvas, (cx - 9, y + 4), (cx + 9, y + 4), (255, 255, 255), 3)

    draw_car(canvas, int(x0 + car.x * HALF_WIDTH), CAR_Y, car, t)


def draw_car(canvas, cx, cy, car, t):
    if car.hit_timer > 0 and int(t * 10) % 2 == 0:
        return                                    # blink after a crash
    x1, y1 = cx - CAR_W // 2, cy - CAR_H // 2
    x2, y2 = cx + CAR_W // 2, cy + CAR_H // 2

    if car.boost.firing:                          # flame behind the car
        flame = 18 + int(8 * np.sin(t * 30))
        cv2.ellipse(canvas, (cx, y2 + 8), (10, flame), 0, 0, 360, (0, 200, 255), -1)

    picture = canvas.copy()
    for wx in (x1 - 5, x2 - 3):                   # wheels
        cv2.rectangle(picture, (wx, y1 + 8), (wx + 8, y1 + 26), (20, 20, 20), -1)
        cv2.rectangle(picture, (wx, y2 - 26), (wx + 8, y2 - 8), (20, 20, 20), -1)
    cv2.rectangle(picture, (x1, y1), (x2, y2), car.colour, -1)                         # body
    cv2.rectangle(picture, (x1 + 7, y1 + 14), (x2 - 7, y1 + 30), (240, 220, 180), -1)  # window
    if car.ghost_timer > 0:                       # ghost: see-through
        cv2.addWeighted(picture, 0.4, canvas, 0.6, 0, dst=canvas)
    else:
        canvas[:] = picture

    if car.shield:
        cv2.circle(canvas, (cx, cy), 52, (255, 230, 120), 2, cv2.LINE_AA)
