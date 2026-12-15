# Part 1 - Face tracker
# Owner: part 1 (see team.py)
#
# Finds the faces with the YuNet detector (Lab 6) and keeps the two players apart:
# the face on the left of the screen is player 1, the face on the right is player 2.
# YuNet gives each face a box and 5 points: the two eyes, the nose, the two mouth corners.
#
# Speed vs accuracy: we tried a smaller copy (320 px) - faster, but the eye points
# barely moved when the head tilted. So we detect on the full 640 px frame (about 10 ms).
# A player who is lost for a few frames keeps their last face (like the missed count of Lab 5).

import cv2
import numpy as np

import config


class Face:
    # one face: its box and its 5 points, in the full-size frame
    def __init__(self, row):
        self.x, self.y, self.w, self.h = row[0:4]
        self.eye_a = (row[4], row[5])          # YuNet's "right eye"
        self.eye_b = (row[6], row[7])          # YuNet's "left eye"
        self.nose = (row[8], row[9])
        self.mouth_a = (row[10], row[11])
        self.mouth_b = (row[12], row[13])
        self.score = row[14]

    def center_x(self):
        return self.x + self.w / 2

    def eyes_left_to_right(self):
        # the two eyes, sorted by where they are on the screen
        if self.eye_a[0] < self.eye_b[0]:
            return self.eye_a, self.eye_b
        return self.eye_b, self.eye_a


class FaceTracker:

    def __init__(self, players=2):
        self.players = players
        self.detector = cv2.FaceDetectorYN.create(config.YUNET_MODEL, "", (320, 240),
                                                  config.FACE_SCORE, 0.3, 5000)
        self.faces = {1: None, 2: None}       # last face of each player
        self.missed = {1: 0, 2: 0}            # frames since we last saw them

    def detect(self, frame):
        # all faces in the frame, biggest first
        h, w = frame.shape[:2]
        scale = config.DETECT_WIDTH / w
        small = cv2.resize(frame, (config.DETECT_WIDTH, int(h * scale)))
        self.detector.setInputSize((small.shape[1], small.shape[0]))
        ok, rows = self.detector.detect(small)
        if rows is None:
            return []

        faces = []
        for row in rows:
            row = row.copy()
            row[0:14] = row[0:14] / scale      # back to full-size coordinates
            faces.append(Face(row))
        faces.sort(key=face_area, reverse=True)
        return faces

    def update(self, frame):
        faces = self.detect(frame)[:self.players]       # keep the biggest faces only
        found = {1: None, 2: None}

        if self.players == 1:
            if len(faces) > 0:
                found[1] = faces[0]
        elif len(faces) == 2:
            faces.sort(key=face_center)                  # left of the screen first
            found[1] = faces[0]
            found[2] = faces[1]
        elif len(faces) == 1:
            # only one face: give it to the player who was closest to it last time
            found[self.closest_player(faces[0])] = faces[0]

        for p in (1, 2):
            if found[p] is not None:
                self.faces[p] = found[p]
                self.missed[p] = 0
            else:
                self.missed[p] += 1
                if self.missed[p] > config.MAX_MISSED:   # lost for too long
                    self.faces[p] = None
        return self.faces

    def closest_player(self, face):
        middle = config.FRAME_WIDTH / 2
        best, best_dist = None, None
        for p in (1, 2):
            if self.faces[p] is None:
                continue
            dist = abs(self.faces[p].center_x() - face.center_x())
            if best_dist is None or dist < best_dist:
                best, best_dist = p, dist
        if best is None:                                  # nobody known: use the side
            best = 1 if face.center_x() < middle else 2
        return best


def face_area(face):
    return face.w * face.h


def face_center(face):
    return face.center_x()


def face_crop(frame, face, size=110):
    # a square picture of the face, for the top of the game screen
    x, y, w, h = int(face.x), int(face.y), int(face.w), int(face.h)
    pad = int(0.2 * w)
    x1, y1 = max(0, x - pad), max(0, y - pad)
    x2, y2 = min(frame.shape[1], x + w + pad), min(frame.shape[0], y + h + pad)
    if x2 <= x1 or y2 <= y1:
        return np.zeros((size, size, 3), np.uint8)
    return cv2.resize(frame[y1:y2, x1:x2], (size, size))
