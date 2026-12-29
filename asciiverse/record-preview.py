#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/probably-typo.cast (hub/RECORDING.md):
customers served, goods bought and an ingot smelted at 100x30, played by
asciiverse/shopkeeper.py at a human pace.

    python3 asciiverse/record-preview.py out/probably-typo [out.cast]

Plays until a take is right. Needs pyte and ptyprocess.
"""
import json
import os
import sys
import tempfile
import time

from shopkeeper import Game

program = os.path.abspath(sys.argv[1])
if program.endswith(".py"):
    program = [sys.executable, program]
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "probably-typo.cast")
AWKWARD = ("beer", "lighter", "matches")  # not with a schoolkid at the counter


def show(game):
    """One take, or None: a sale, something bought, a drink poured, an ingot."""
    done, marks = [], []
    for _ in range(9):
        see = game.shop()
        if game.shows("Schoolkid") and any(word in see.get("wants", "") + see.get("offers", "") for word in AWKWARD):
            return None
        time.sleep(1.4)
        done.append(game.serve())
        marks.append((round(time.time() - game.started, 1), done[-1]))
        if done[0] == "nothing" or done.count("nothing") > 1:
            return None
        time.sleep(0.8)
        if len(done) >= 4 and {"sold", "bought"} <= set(done):
            if game.shop()["stock"].get("ore") and game.shop()["stock"].get("battery") and game.smelt():
                marks.append((round(time.time() - game.started, 1), "ingot"))
                time.sleep(2.5)
                return marks
            return None
        game.type("next")
    return None


for take in range(1, 30):
    game = Game(program, tempfile.mkdtemp())
    game.pause = 0.11
    game.wait("the shop", lambda: game.shows("Day 1 "))
    marks = show(game)
    end = time.time() - game.started
    game.stop()
    print(f"take {take}: {end:.0f} s, {marks}", flush=True)
    if marks and 25 < end < 58:
        break
else:
    sys.exit("none of the takes was right")

header = {"version": 3, "term": {"cols": 100, "rows": 30, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "probably-typo", "title": "probably_typo",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    before = 0.0
    for at, text in list(game.output):
        if at <= end:
            file.write(json.dumps([round(at - before, 3), "o", text], ensure_ascii=False) + "\n")
            before = at
print(f"{target}: {end:.0f} s, {os.path.getsize(target) / 1e6:.2f} MB")
