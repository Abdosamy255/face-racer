# config.py - every number the game uses, in one place.
# If something needs tuning on the lab PC, change it here, not inside the parts.

# ---------- Camera ----------
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
MIRROR = True                 # like a mirror: tilt right, the picture tilts right

# ---------- Window ----------
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 720

# ---------- Part 1: Face tracker ----------
YUNET_MODEL = "models/face_detection_yunet_2023mar.onnx"
DETECT_WIDTH = 640             # full size: smaller frames make the eye points too rough for the tilt
FACE_SCORE = 0.6              # YuNet confidence needed
MAX_MISSED = 8                # frames a player may be lost before we say "no face"

# ---------- Part 2: Steering ----------
CALIBRATION_S = 2.0           # seconds the players look straight before the race
DEAD_ZONE = 4                 # degrees of tilt that still count as straight
FULL_TILT = 15                # degrees of tilt for a full turn
TURN_DEAD_ZONE = 0.05         # nose movement (x eye distance) that still counts as straight
FULL_TURN = 0.22              # nose movement for a full turn
STEER_SMOOTH = 0.35           # weight of the newest value (1 = no smoothing, fast but shaky)

# ---------- Part 3: Boost ----------
SMILE_EVERY = 2               # run the smile check every 2 frames (stay fast)
SMILE_AVERAGE = 4             # moving average over the last 4 smile values (Lab 7)
SMILE_ON = 0.55               # average smile above this counts as smiling
SMILE_FRAMES_NEEDED = 3       # Lab 4: smiling must last 3 checks in a row
SMILE_MODEL = "models/haarcascade_smile.xml"   # OpenCV's Haar smile detector
SMILE_HITS_FULL = 120         # this many "smile" windows = smile value 1.0
BOOST_FILL_PER_S = 0.45       # how fast smiling fills the boost bar
BOOST_TIME_S = 2.0            # a full bar gives 2 seconds of boost
BOOST_SPEED = 1.6             # boost makes the car 1.6x faster

# ---------- Part 4: Game engine ----------
BASE_SPEED = 320              # road pixels per second (does not depend on frame rate)
SIDE_SPEED = 1.3              # how fast the car moves sideways (road widths per second)
HIT_SLOW_S = 1.0              # seconds a car is slowed after a crash
HIT_SPEED = 0.35              # speed during that time (35%)

# ---------- Part 5: Game design ----------
LEVELS = {                    # level: (race length in pixels, gap between obstacles)
    1: (9000, 520),
    2: (11000, 400),
    3: (13000, 300),
}
COUNTDOWN_S = 3

# ---------- Part 6: Power-ups ----------
POWERUP_GAP = 1400            # pixels between power-ups on the road
GHOST_TIME_S = 3.0

# ---------- Part 7: Computer rival ----------
RIVAL_LOOK_AHEAD = 380        # how far ahead the rival looks for obstacles
RIVAL_REACTION_S = 0.25       # it decides again every 0.25 s (so it can be beaten)

# ---------- Part 8: Leaderboard ----------
LEADERBOARD_FILE = "leaderboard.json"
TOP_N = 5

# ---------- Folders ----------
TEST_DIR = "test_data"
RESULTS_DIR = "results"
