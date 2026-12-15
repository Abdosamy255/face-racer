"""
team.py - The ten parts of the project.

The students' names are NOT in this file, so they never go to GitHub.
They live in team_names.py, which stays only on our computers (.gitignore).
"""

PARTS = {
    1: "Face tracker",
    2: "Steering",
    3: "Boost",
    4: "Game engine",
    5: "Game design",        # + putting the parts together (main.py)
    6: "Power-ups",
    7: "Computer rival",
    8: "Leaderboard",
    9: "Test lead",
    10: "Report and risks",
}

try:
    from team_names import NAMES      # {part number: "Name"}
except ImportError:
    NAMES = {}

TEAM = {}
for number in PARTS:
    TEAM[number] = (PARTS[number], NAMES.get(number, "Part %d owner" % number))


def print_team():
    print("=" * 52)
    print("  FACE RACER")
    print("=" * 52)
    for number in TEAM:
        part, name = TEAM[number]
        print("  Part %2d  %-16s %s" % (number, part, name))
    print("=" * 52)
