"""Plays probably_typo on any system: a week in the shop, up to the landlord and the
rent, then the original Chinese in the smallest window. Fails when something is
not what it should be. For the smoke workflow, and for a look before a release:

    python play-check.py PATH/TO/probably-typo
    (pip install pyte ptyprocess; on Windows pyte pywinpty)
"""
import collections
import os
import re
import sys
import tempfile
import time

from shopkeeper import Game

sys.stdout.reconfigure(line_buffering=True, encoding="utf-8")
program = os.path.abspath(sys.argv[1])
if program.endswith(".py"):
    program = [sys.executable, program]
CHINESE = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\uff00-\uffef]")


def picture(game):
    time.sleep(0.3)
    text = "\n".join(line.rstrip() for line in game.lines())
    print(text)
    return text


print("--- a week in the shop, in English at 100x30")
home = tempfile.mkdtemp(prefix="typo-check-")
game = Game(program, home)
game.wait("the shop", lambda: game.logged("state") and game.shows("Day 1 "))
assert "What's this?" in picture(game)
done = collections.Counter()
smelted = game.smelt()  # there's ore and a battery on the first day
game.wait("a metal ingot on the table", lambda: smelted and game.shows("ingot        30 cr"))
for day in range(1, 8):
    see = game.shop()
    assert see["day"] == day and see["open"] == "1", see
    if day == 7:
        assert see["customer"] == "landlord", see
        game.wait("the landlord", lambda: game.shows("Seven days are up. The rent is 200 credits."))
        owes = see["money"]
        done[game.serve()] += 1
        assert game.shop()["money"] == owes - 200, game.shop()
        picture(game)
        game.type("next")
    for _ in range(8 if day < 7 else 2):
        done[game.serve()] += 1
        assert not CHINESE.search("\n".join(game.lines())), game.lines()
        game.type("next")
    if day == 3:
        for cols, rows in ((80, 24), (56, 20), (120, 40), (100, 30)):
            game.resize(cols, rows)
            game.wait(f"the shop at {cols}x{rows}", lambda: game.shows("Day 3 ") and game.shows("╰───"))
            time.sleep(0.3)
            game.key("right")
            game.wait("the help", lambda: game.shows("What's this?"), say=False)
            assert f"size={cols}x{rows}" in game.logged("state")[-1], game.logged("state")[-1]
            game.key("left")
    game.type("close")
    game.wait(f"day {day} is over", lambda: game.shows(f"Day {day} is over. In: "))
    game.type("open")
print(f"         {dict(done)}, {game.shop()['money']} credits")
assert done["sold"] >= 5 and done["bought"] >= 2 and done["rent"] == 1, done
picture(game)
game.key("right")
game.key("down")
assert "Ctrl+Q: quit" in picture(game)
game.key("\x1b")
assert game.quit() == 0
assert game.logged("start") and game.logged("end") == [""], "the log has no start or end"
left = sorted(name for name in os.listdir(home) if name not in ("temp", "typo.log"))
print("         left behind:", left, os.listdir(game.temp))
assert not left and not os.listdir(game.temp), "the game writes no files"

print("--- the original Chinese at 56x20")
game = Game(program, tempfile.mkdtemp(prefix="typo-check-"), 56, 20, args=["--lang", "zh"])
game.wait("the shop", lambda: game.logged("state") and any(re.search("第 *1 *天", line.replace(" ", "")) for line in game.lines()))
picture(game)
game.type("next")
assert game.quit() == 0
print("ok")
