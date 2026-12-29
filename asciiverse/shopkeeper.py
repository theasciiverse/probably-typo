"""probably_typo in a pseudo-terminal on any system, and a shopkeeper that plays
it, for play-check.py and record-preview.py. Needs pyte and ptyprocess (on
Windows pywinpty).

Every start has a home and a temporary folder of its own. The keys wait for the
game: after each one it writes a line with the state of the shop to its log.
"""
import ctypes
import os
import re
import sys
import threading
import time

import pyte

WINDOWS = sys.platform == "win32"
KEYS = {"enter": "\r", "esc": "\x1b", "up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D",
        "backspace": "\x7f", "quit": "\x11"}
# what pyte would print or misread: window titles, and private sequences other than ?
STRAY = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[<>=][0-9;:]*[a-zA-Z]|\x1b\[\?[0-9;]*\$p")
WHOLE = re.compile(r"\x1b\[[0-9;:<>=?$]*[a-zA-Z]|\x1b\][^\x07]*\x07|\x1b[^\[\]]")


class Game:
    def __init__(self, program, home, cols=100, rows=30, args=(), log="debug", env=()):
        self.log = os.path.join(home, "typo.log")
        open(self.log, "w").close()
        self.temp = os.path.join(home, "temp")
        os.makedirs(self.temp, exist_ok=True)
        self.pause = 0.0  # after every key; the preview is typed by a human being
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.lock = threading.Lock()
        self.asking = threading.Lock()
        self.output = []  # (seconds since the start, text)
        environment = {k: v for k, v in os.environ.items()
                       if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX", "TEXTUAL"))}
        environment.update(
            HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
            TMPDIR=self.temp, TEMP=self.temp, TMP=self.temp, LOG_LEVEL=log,
            TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8", USER="player", LOGNAME="player")
        environment.update(env)
        command = [*([program] if isinstance(program, str) else program), *args]
        self.started = time.time()
        if WINDOWS:
            from winpty import PtyProcess
            ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", *command, "2>" + self.log], dimensions=(rows, cols), env=environment)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, *command],
                dimensions=(rows, cols), env=environment)
        threading.Thread(target=self.read, daemon=True).start()
        threading.Thread(target=self.draw, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            self.output.append((time.time() - self.started, text))

    def draw(self):
        done, rest = 0, ""
        while True:
            new = len(self.output)
            if new == done:
                if not self.alive():
                    return
                time.sleep(0.005)
                continue
            text = rest + "".join(text for _, text in self.output[done:new])
            done = new
            cut = text.rfind("\x1b")
            rest = text[cut:] if cut >= 0 and len(text) - cut < 60 and not WHOLE.match(text[cut:]) else ""
            text = text[:len(text) - len(rest)] if rest else text
            with self.lock:
                self.stream.feed(STRAY.sub("", text))

    def alive(self):
        with self.asking:  # two threads ask, and ptyprocess can't take that
            return self.pty.isalive()

    def lines(self):
        with self.lock:
            return list(self.screen.display)

    def shows(self, text):
        return any(text in line for line in self.lines())

    def logged(self, what):
        """The log's lines that start with these words, without them."""
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return re.findall(rf"^\d+ [A-Z]+ {what}\b(.*)$", file.read(), re.M)

    def wait(self, what, ready, seconds=30, say=True):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.alive():
                print("\n".join(self.lines()))
                with open(self.log, encoding="utf-8", errors="replace") as file:
                    print(file.read()[-3000:])
                self.stop()
                sys.exit(f"MISSING: {what}")
            time.sleep(0.01)
        if say:
            print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    def key(self, name):
        before = len(self.logged("state"))
        self.pty.write(KEYS.get(name, name))
        self.wait(f"the game takes {name!r}", lambda: len(self.logged("state")) > before, say=False)
        time.sleep(self.pause)

    def type(self, word):
        """Types a word and presses Enter on what it finds."""
        for char in word:
            self.key(char)
        time.sleep(2 * self.pause)
        self.key("enter")
        time.sleep(2 * self.pause)

    def resize(self, cols, rows):
        with self.lock:
            self.screen.resize(rows, cols)
            self.screen.reset()
        self.pty.setwinsize(rows, cols)

    def leaves(self, seconds=15):
        end = time.time() + seconds
        while self.alive() and time.time() < end:
            time.sleep(0.05)
        if self.alive():
            self.stop()
            sys.exit("MISSING: it ends")
        print(f"{time.time() - self.started:5.1f} s  ended, code {self.pty.exitstatus}", flush=True)
        return self.pty.exitstatus

    def quit(self):
        self.pty.write(KEYS["quit"])
        return self.leaves()

    def stop(self):
        if self.alive():
            self.pty.terminate(force=True)

    # the shopkeeper

    def shop(self):
        """The newest state line: day, money, customer, what's in stock."""
        found = dict(re.findall(r"(\w+)=(\S+)", self.logged("state")[-1]))
        found["stock"] = {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", found["stock"])}
        found["gear"] = [g for g in found["gear"].split(",") if g != "-"]
        found["table"] = [t for t in found["table"].split(",") if t != "-"]
        found["day"], found["money"] = int(found["day"]), int(found["money"])
        return found

    def fetch(self, thing):
        """Puts a thing from stock on the table: "tea", or a bottle as the log writes it, "cola:750/2000"."""
        word = thing.split(":")[0]
        for char in word:
            self.key(char)
        rows = []  # as the game lists them: empty bottles of one size on one line
        for bottle in self.shop()["gear"]:
            if bottle.split(":")[0] == word and not (word == "bottle" and bottle in rows):
                rows.append(bottle)
        for _ in range(rows.index(thing) if thing in rows else 0):
            self.key("down")
        time.sleep(2 * self.pause)
        self.key("enter")
        time.sleep(2 * self.pause)

    def serve(self):
        """Deals with whoever is in the shop. Returns what came of it: sold, bought, poured, rent or nothing."""
        see = self.shop()
        before = see["money"]
        if see["customer"] == "landlord":
            self.type("pay")
            return "rent"
        if see["customer"] == "buyer":
            word, _, ml = see["wants"].partition(":")
            done = "sold"
            if not ml:
                if not see["stock"].get(word):
                    return "nothing"
                self.fetch(word)
            else:
                ready = [g for g in see["gear"] if g.startswith(f"{word}:{ml}/")]
                source = [g for g in see["gear"] if g.startswith(word + ":") and int(re.split("[:/]", g)[1]) > int(ml)]
                if ready:
                    self.fetch(ready[0])
                elif source and f"bottle:0/{ml}" in see["gear"]:
                    self.fetch(source[0])
                    self.fetch(f"bottle:0/{ml}")
                    self.type(word)      # select the full bottle
                    self.type("bottle")  # and pour into the empty one
                    done = "poured"
                else:
                    return "nothing"
            self.type("deal")
            assert self.shop()["money"] > before, (see, self.shop(), self.lines())
            for left in self.shop()["table"]:  # what's left of the big bottle goes back
                self.type(left.split(":")[0])
                self.key("enter")
            return done
        if see["customer"] == "seller":
            budget, picked, wares = before - 40, 0, see["offers"].count(",") + 1
            read = lambda: re.findall(r" (\d+) cr .*?sells (\d+) cr", "\n".join(self.lines()))
            self.wait("the goods for sale", lambda: len(read()) == wares, say=False)
            offers = [(int(ask), int(price)) for ask, price in read()]
            for ask, price in offers:
                if ask < 0.8 * price and ask <= budget:
                    self.key("enter")
                    budget, picked = budget - ask, picked + 1
                self.key("down")
            if not picked:
                return "nothing"
            self.type("deal")
            assert self.shop()["money"] < before, (see, self.shop(), self.lines())
            return "bought"
        return "nothing"

    def smelt(self):
        """Sends the customer away and makes a metal ingot. False when the ore or the battery is missing."""
        see = self.shop()
        if not (see["stock"].get("ore") and see["stock"].get("battery")):
            return False
        if see["customer"] != "none":
            self.type("no")
            assert self.shop()["customer"] == "none", self.lines()
        for thing in ("furnace", "ore", "battery"):
            self.fetch(thing)
        for thing in ("ore", "battery", "furnace"):
            self.type(thing)
        self.key("enter")
        time.sleep(4 * self.pause)
        self.key("down")
        time.sleep(2 * self.pause)
        self.key("enter")
        return "ingot" in self.shop()["table"]
