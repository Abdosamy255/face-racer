# Risks and consent — Face Racer

Owner: part 10 (see team.py)

## Who could be harmed, and how

| Risk | Who | What we do about it |
|---|---|---|
| Neck strain from tilting the head for a long time | The players | Rounds are short (under a minute); a full turn needs only 25 degrees of tilt; calibration uses each player's own straight position. |
| The smile value is read as a feeling ("you look unhappy") | The players | The game never shows or says a feeling; the bar is called SMILE and only fills the boost (Lab 7). |
| The game works worse for some people (beards, glasses, skin tone, a face that smiles little, head scarves, bad light) | Those players | We test with different people and report the accuracy per person; the smile uses each player's own neutral face. |
| Filming people who did not agree | Anyone in front of the camera | Everyone signs the consent form; `record_frames.py` will not run without `--consent yes`; the game itself saves no pictures. |
| Test frames kept too long | The players | Used only for the course, not posted (they are in `.gitignore`), deleted after grading. |
| A player who cannot tilt their head or smile | Players with some disabilities | Keyboard mode (`--keyboard`) lets them play with keys. |
