# Part 5 - Game design
# Owner: part 5 (see team.py)  (also puts the parts together: main.py)
#
# The game as "states", one after the other:
#   menu -> calibrate -> countdown -> race -> finish -> (name) -> menu
# Each state has its own screen. This part also has the levels, the sounds,
# and the fair rules:
#   - both halves of the road have the same cones and items (part 4, part 6)
#   - every car, the computer's too, uses the same speeds and rules
#   - rounds are short (under a minute) so nobody strains their neck

import math
import os
import random
import time
import wave

import cv2
import numpy as np

import config
from parts.part04_game_engine import ROAD_LEFT, HALF_WIDTH, ROAD_TOP, Car, Course, draw_half
from parts.part06_powerups import add_powerups, check_pickup, draw_powerups
from parts.part07_rival import RivalDriver
from parts.part08_leaderboard import Leaderboard, NameEntry
from team import TEAM

FONT = cv2.FONT_HERSHEY_SIMPLEX
BOLD = cv2.FONT_HERSHEY_DUPLEX
AA = cv2.LINE_AA
WHITE = (255, 255, 255)
GREY = (180, 180, 180)
YELLOW = (0, 220, 255)
GREEN = (90, 210, 90)
RED_CAR = (60, 60, 230)
BLUE_CAR = (230, 140, 40)


# ---------------- small drawing helpers ----------------

def dark_box(img, x, y, w, h, opacity=0.65):
    x2, y2 = min(x + w, img.shape[1]), min(y + h, img.shape[0])
    region = img[y:y2, x:x2]
    cv2.addWeighted(np.zeros_like(region), opacity, region, 1 - opacity, 0, dst=region)


def put_text(img, text, x, y, size=0.6, colour=WHITE, font=BOLD, thick=1):
    cv2.putText(img, text, (x + 2, y + 2), font, size, (0, 0, 0), thick + 1, AA)   # shadow
    cv2.putText(img, text, (x, y), font, size, colour, thick, AA)


def centre_text(img, text, y, size=1.0, colour=WHITE, thick=2):
    w = cv2.getTextSize(text, BOLD, size, thick)[0][0]
    put_text(img, text, (img.shape[1] - w) // 2, y, size, colour, BOLD, thick)


def bar(img, x, y, w, h, value, colour):
    cv2.rectangle(img, (x, y), (x + w, y + h), (60, 60, 60), -1)
    cv2.rectangle(img, (x, y), (x + int(w * max(0, min(1, value))), y + h), colour, -1)
    cv2.rectangle(img, (x, y), (x + w, y + h), (150, 150, 150), 1)


# ---------------- sounds (Windows only; silent elsewhere) ----------------

class Sounds:

    def __init__(self):
        try:
            import winsound
            self.winsound = winsound
        except ImportError:
            self.winsound = None
        self.folder = "sounds"
        if self.winsound is not None:
            self.make_sounds()

    def make_sounds(self):
        # make small .wav files once, so we need no sound files from outside
        os.makedirs(self.folder, exist_ok=True)
        tones = {"beep": [(520, 0.15)], "go": [(880, 0.45)], "crash": [(110, 0.25)],
                 "power": [(660, 0.08), (990, 0.12)], "boost": [(400, 0.06), (600, 0.06), (800, 0.08)],
                 "finish": [(523, 0.15), (659, 0.15), (784, 0.3)]}
        for name in tones:
            path = os.path.join(self.folder, name + ".wav")
            if os.path.exists(path):
                continue
            samples = []
            for freq, seconds in tones[name]:
                t = np.arange(int(22050 * seconds)) / 22050
                samples.append(0.3 * np.sin(2 * math.pi * freq * t))
            data = (np.concatenate(samples) * 32767).astype(np.int16)
            with wave.open(path, "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(22050)
                f.writeframes(data.tobytes())

    def play(self, name):
        if self.winsound is None:
            return
        path = os.path.join(self.folder, name + ".wav")
        self.winsound.PlaySound(path, self.winsound.SND_FILENAME | self.winsound.SND_ASYNC)


# ---------------- the game ----------------

class Game:

    def __init__(self, players=2, level=1):
        self.players = players              # 1 = player vs computer, 2 = two players
        self.level = level
        self.state = "menu"
        self.state_start = time.perf_counter()
        self.leaderboard = Leaderboard()
        self.sounds = Sounds()
        self.course = None
        self.cars = {}
        self.rival = None
        self.race_time = 0.0
        self.last_beep = -1
        self.winner = None
        self.first_finish = None
        self.name_entry = None
        self.keyboard = False               # keyboard mode (no camera), set by main.py

    def set_state(self, state):
        self.state = state
        self.state_start = time.perf_counter()

    def elapsed(self):
        return time.perf_counter() - self.state_start

    # ---------- keys ----------

    def handle_key(self, key):
        # returns "calibrate" when main.py must start the calibration
        if self.state == "menu":
            if key == ord("1"):
                self.players = 1
            elif key == ord("2"):
                self.players = 2
            elif key == ord("l"):
                self.level = self.level % 3 + 1
            elif key == ord(" "):
                self.set_state("calibrate")
                return "calibrate"
        elif self.state == "name":
            if self.name_entry.key(key):
                name = self.name_entry.name or "PLAYER"
                self.leaderboard.add(name, self.name_entry.seconds, self.level)
                self.set_state("finish")
        elif self.state == "finish":
            if key == 13 or key == ord(" "):
                self.set_state("menu")
        return None

    # ---------- race ----------

    def start_race(self):
        length, gap = config.LEVELS[self.level]
        seed = random.randint(0, 100000)
        self.course = Course(length, gap, seed)
        add_powerups(self.course, seed)
        self.cars = {1: Car("PLAYER 1", RED_CAR), 2: Car("PLAYER 2", BLUE_CAR)}
        self.rival = None
        if self.players == 1:
            self.cars[2].name = "COMPUTER"
            self.rival = RivalDriver(self.level)
        self.race_time = 0.0
        self.winner = None
        self.first_finish = None
        self.last_beep = -1
        self.set_state("countdown")

    def update(self, dt, inputs):
        # inputs = {1: (steer, smiling), 2: (steer, smiling)}
        if self.state == "calibrate" and self.elapsed() >= config.CALIBRATION_S:
            return "calibrated"           # main.py finishes the calibration, then start_race()

        if self.state == "countdown":
            left = config.COUNTDOWN_S - self.elapsed()
            if int(math.ceil(left)) != self.last_beep and left > 0:
                self.last_beep = int(math.ceil(left))
                self.sounds.play("beep")
            if left <= 0:
                self.sounds.play("go")
                self.set_state("race")

        elif self.state == "race":
            self.race_time += dt
            for p in (1, 2):
                car = self.cars[p]
                if p == 2 and self.rival is not None:
                    steer, smiling = self.rival.decide(car, self.course, dt)
                else:
                    steer, smiling = inputs[p]
                was_firing = car.boost.firing
                car.update(dt, steer, smiling, self.race_time, self.course.length)
                if car.boost.firing and not was_firing:
                    self.sounds.play("boost")
                if car.check_hits(self.course):
                    self.sounds.play("crash")
                if check_pickup(car, self.course) is not None:
                    self.sounds.play("power")
                if car.finish_time is not None and self.winner is None:
                    self.winner = p
                    self.first_finish = self.race_time
                    self.sounds.play("finish")

            # the race ends when both cars are over the line, or 5 s after the winner
            both = self.cars[1].finish_time is not None and self.cars[2].finish_time is not None
            if both or (self.first_finish is not None and self.race_time - self.first_finish > 5):
                self.end_race()
        return None

    def end_race(self):
        # the winner's time can go on the leaderboard (only a person, not the computer)
        self.set_state("finish")
        if self.winner == 2 and self.rival is not None:
            return
        seconds = self.cars[self.winner].finish_time
        if self.leaderboard.is_top(seconds, self.level):
            self.name_entry = NameEntry(seconds, self.level)
            self.set_state("name")

    # ---------- drawing ----------

    def draw(self, frame, faces, steering, smiles, crops):
        canvas = np.zeros((config.SCREEN_HEIGHT, config.SCREEN_WIDTH, 3), np.uint8)
        if self.state in ("menu", "calibrate"):
            self.draw_camera_screen(canvas, frame, faces, steering, smiles)
        else:
            self.draw_race(canvas, steering, smiles, crops)
        return canvas

    def draw_camera_screen(self, canvas, frame, faces, steering, smiles):
        # the camera, big, so players can sit well in front of it
        big = cv2.resize(frame, (config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        canvas[:] = (big * 0.55).astype(np.uint8)
        scale = config.SCREEN_WIDTH / frame.shape[1]
        for p in (1, 2):
            face = faces.get(p)
            if face is None:
                continue
            colour = RED_CAR if p == 1 else BLUE_CAR
            x, y = int(face.x * scale), int(face.y * scale)
            w, h = int(face.w * scale), int(face.h * scale)
            cv2.rectangle(canvas, (x, y), (x + w, y + h), colour, 3)
            left, right = face.eyes_left_to_right()
            cv2.line(canvas, (int(left[0] * scale), int(left[1] * scale)),
                     (int(right[0] * scale), int(right[1] * scale)), YELLOW, 2, AA)
            # the smallest working version: LEFT / STRAIGHT / RIGHT from the tilt
            put_text(canvas, "PLAYER %d: %s" % (p, steering[p].label()), x, y - 12, 0.7, colour)

        if self.state == "menu":
            self.draw_menu(canvas, faces)
        else:
            dark_box(canvas, 180, 250, 600, 190)
            centre_text(canvas, "Look straight at the camera", 310, 1.0)
            centre_text(canvas, "with a normal face", 355, 1.0)
            part = min(1.0, self.elapsed() / config.CALIBRATION_S)
            bar(canvas, 280, 390, 400, 18, part, YELLOW)

    def draw_menu(self, canvas, faces):
        dark_box(canvas, 0, 0, config.SCREEN_WIDTH, 120, 0.7)
        centre_text(canvas, "FACE RACER", 62, 1.8, YELLOW, 3)
        centre_text(canvas, "Steer with your head. Smile for a speed boost.", 100, 0.65, WHITE, 1)

        dark_box(canvas, 40, 470, 880, 220, 0.75)
        mode = "1 player vs computer" if self.players == 1 else "2 players"
        put_text(canvas, "Players: " + mode + "   (keys 1 / 2)", 70, 515, 0.7)
        put_text(canvas, "Level: %d   (key L)" % self.level, 70, 555, 0.7)
        need = self.players
        seen = 0
        for p in (1, 2):
            if faces.get(p) is not None:
                seen += 1
        if seen >= need or self.keyboard:
            put_text(canvas, "SPACE: start", 70, 600, 0.9, GREEN, BOLD, 2)
        else:
            put_text(canvas, "Waiting for %d face(s) in front of the camera..." % need, 70, 600, 0.7, YELLOW)
        put_text(canvas, "H: help   Q: quit", 70, 650, 0.55, GREY, FONT)

        put_text(canvas, "Best times, level %d" % self.level, 590, 515, 0.6, YELLOW)
        records = self.leaderboard.top(self.level)
        if len(records) == 0:
            put_text(canvas, "no times yet", 590, 550, 0.55, GREY, FONT)
        for i in range(len(records)):
            r = records[i]
            put_text(canvas, "%d. %-10s %6.2f s" % (i + 1, r["name"], r["time"]), 590, 550 + i * 28, 0.55, WHITE, FONT)

    def draw_race(self, canvas, steering, smiles, crops):
        canvas[ROAD_TOP:] = (60, 140, 60)                           # grass
        t = time.perf_counter()
        for p in (1, 2):
            half = p - 1
            draw_half(canvas, half, self.cars[p], self.course, t)
            draw_powerups(canvas, half, self.cars[p], self.course)
        middle = ROAD_LEFT + HALF_WIDTH
        cv2.line(canvas, (middle, ROAD_TOP), (middle, config.SCREEN_HEIGHT), (230, 230, 230), 4)

        self.draw_top_bar(canvas, steering, smiles, crops)

        if self.state == "countdown":
            left = math.ceil(config.COUNTDOWN_S - self.elapsed())
            centre_text(canvas, str(max(1, left)), 430, 4.0, YELLOW, 8)
        elif self.state in ("finish", "name"):
            self.draw_finish(canvas)

    def draw_top_bar(self, canvas, steering, smiles, crops):
        canvas[:ROAD_TOP] = (35, 30, 30)
        for p in (1, 2):
            car = self.cars[p]
            x = 15 if p == 1 else config.SCREEN_WIDTH - 335
            if crops.get(p) is not None:
                canvas[20:130, x:x + 110] = crops[p]                  # the player's face
            else:
                cv2.rectangle(canvas, (x, 20), (x + 110, 130), (80, 80, 80), -1)
                text = "CPU" if (p == 2 and self.rival is not None) else "no face"
                put_text(canvas, text, x + 18, 82, 0.6, GREY)
            cv2.rectangle(canvas, (x, 20), (x + 110, 130), car.colour, 3)
            put_text(canvas, car.name, x + 122, 42, 0.65, car.colour)
            if not (p == 2 and self.rival is not None):
                put_text(canvas, "%s  %s" % (steering[p].info(), steering[p].label()),
                         x + 122, 70, 0.5, WHITE, FONT)
                put_text(canvas, "SMILE", x + 122, 97, 0.45, GREY, FONT)
                bar(canvas, x + 180, 87, 120, 10, smiles[p].smile, (180, 120, 255))
            put_text(canvas, "BOOST", x + 122, 122, 0.45, GREY, FONT)
            bar(canvas, x + 180, 112, 120, 10, car.boost.level, YELLOW if car.boost.firing else GREEN)

        # race progress in the middle
        put_text(canvas, "%.1f s" % self.race_time, 440, 45, 0.8, WHITE)
        for p in (1, 2):
            car = self.cars[p]
            bar(canvas, 380, 62 + (p - 1) * 26, 200, 14, car.distance / self.course.length, car.colour)
        put_text(canvas, "LEVEL %d" % self.level, 440, 135, 0.5, GREY, FONT)

    def draw_finish(self, canvas):
        dark_box(canvas, 180, 230, 600, 330, 0.8)
        centre_text(canvas, "%s WINS!" % self.cars[self.winner].name, 300, 1.4, YELLOW, 3)
        for p in (1, 2):
            car = self.cars[p]
            if car.finish_time is None:
                result = "did not finish"
            else:
                result = "%.2f s" % car.finish_time
            put_text(canvas, "%s: %s   crashes: %d" % (car.name, result, car.hits), 240, 350 + (p - 1) * 38, 0.7, car.colour)
        if self.state == "name":
            centre_text(canvas, "New best time! Type your name:", 460, 0.75)
            centre_text(canvas, self.name_entry.name + "_", 505, 1.0, YELLOW)
        else:
            centre_text(canvas, "ENTER: back to the menu", 500, 0.7, GREY, 1)

    def draw_help(self, canvas):
        dark_box(canvas, 60, 60, 840, 600, 0.88)
        put_text(canvas, "FACE RACER - help", 90, 110, 0.9, YELLOW)
        lines = ["Tilt your head left / right: steer",
                 "Smile: fill the boost bar (full bar = boost)",
                 "N nitro, S shield, G ghost: drive over them",
                 "1 / 2: players    L: level    SPACE: start",
                 "Before each race: look straight with a normal face for 2 s",
                 "H: help    Q: quit"]
        for i in range(len(lines)):
            put_text(canvas, lines[i], 90, 160 + i * 34, 0.6, WHITE, FONT)
        put_text(canvas, "The team", 90, 395, 0.7, YELLOW)
        for number in TEAM:
            part, name = TEAM[number]
            col = 90 if number <= 5 else 490
            row = (number - 1) % 5
            put_text(canvas, "%d. %s: %s" % (number, part, name), col, 430 + row * 30, 0.48, WHITE, FONT)
