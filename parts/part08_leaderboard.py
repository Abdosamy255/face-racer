# Part 8 - Leaderboard
# Owner: part 8 (see team.py)
#
# The best times of each level, saved in leaderboard.json so they stay
# between games. After a race, a player with a top-5 time types a name.

import json
import os
import time

import config


class Leaderboard:

    def __init__(self):
        self.path = config.LEADERBOARD_FILE
        self.times = {"1": [], "2": [], "3": []}     # level -> list of records
        self.load()

    def load(self):
        if os.path.exists(self.path):
            with open(self.path) as f:
                self.times = json.load(f)

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self.times, f, indent=2)

    def is_top(self, seconds, level):
        records = self.times[str(level)]
        if len(records) < config.TOP_N:
            return True
        return seconds < records[-1]["time"]          # faster than the slowest one

    def add(self, name, seconds, level):
        records = self.times[str(level)]
        records.append({"name": name, "time": round(seconds, 2),
                        "date": time.strftime("%Y-%m-%d")})
        records.sort(key=get_time)                     # fastest first
        self.times[str(level)] = records[:config.TOP_N]
        self.save()

    def top(self, level):
        return self.times[str(level)]


def get_time(record):
    return record["time"]


class NameEntry:
    # typing a name on the game screen: letters, BACKSPACE, ENTER

    def __init__(self, seconds, level):
        self.name = ""
        self.seconds = seconds
        self.level = level

    def key(self, key):
        # returns True when ENTER is pressed
        if key == 13:                                   # ENTER
            return True
        if key == 8 and len(self.name) > 0:            # BACKSPACE
            self.name = self.name[:-1]
        elif (48 <= key <= 57 or 65 <= key <= 90 or 97 <= key <= 122) and len(self.name) < 10:
            self.name += chr(key).upper()
        return False
