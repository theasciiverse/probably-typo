"""Checks the English: nothing left untranslated, nothing cut off. Run: python test_english.py [-v]

The texts are compared with the source, and the game is played with random keys while every
screen is read. -v prints some of the screens."""

import ast
import asyncio
import random
import re
import string
import sys

import lang
from game import BOTTLE_PRICES, BUY_LINES, CATALOG, LIQUIDS, NAMES, RENT_EVERY, SELL_LINES, Bottle, Customer, Furnace, \
    Offer, Shop, credits
from manual import OPERATIONS, PAGES, RECIPES
from tui import SIDE_WIDTH, WIDTH, ShopApp, goods_label

CHINESE = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\uff00-\uffef]")
VERBOSE = "-v" in sys.argv
KEYS = ["up", "down", "down", "enter", "enter", "enter", "left", "right", *"abcdeilmnoprstuw"]


def texts(file: str) -> set[str]:
    """The Chinese in a file's code, without its comments and docstrings."""
    tree = ast.parse(open(file, encoding="utf-8").read())
    docs = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
    return {node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs
            and CHINESE.search(node.value)}


def test_every_text_is_translated() -> None:
    found = texts("game.py") | texts("manual.py") | texts("tui.py")
    found |= {"Enter:{action}"}  # no Chinese in it, but a Chinese-style colon
    found -= {OPERATIONS, RECIPES, "空瓶", "  售价 "}  # the last two are only used in Chinese
    assert found == set(lang.ENGLISH), (found - set(lang.ENGLISH), set(lang.ENGLISH) - found)


def test_same_blanks_and_plain_characters() -> None:
    def blanks(text: str) -> set[str]:
        return {name for _, name, _, _ in string.Formatter().parse(text) if name is not None}

    for chinese, english in lang.ENGLISH.items():
        assert blanks(english) <= blanks(chinese), (chinese, english)
        assert not blanks(chinese) - blanks(english) - {"liquid", "name", "rent"}, (chinese, english)
    every = [*lang.ENGLISH.values(), *lang.WANTED.values(), lang.ENGLISH_OPERATIONS, lang.ENGLISH_RECIPES]
    for text in every:
        assert not CHINESE.search(text) and "\u2014" not in text and "\u2013" not in text, text


def test_one_credit() -> None:
    assert [credits(n) for n in (0, 1, 2)] == ["0 credits", "1 credit", "2 credits"]


def test_customers_fit_on_one_line() -> None:
    goods = [(item, 0) for item in CATALOG] + [(liquid, ml) for liquid in LIQUIDS for ml in BOTTLE_PRICES]
    lines = [lang.tr(line).format(lang.wanted(item.key, item.name, ml)) for line in BUY_LINES for item, ml in goods]
    for item, ml in goods:
        assert f"[{item.key}]" in lang.wanted(item.key, item.name, ml)
    for line in lines + [lang.tr(line) for line in SELL_LINES]:
        assert len(line) + 2 <= WIDTH - 2, (len(line), line)


def test_goods_fit_on_one_line() -> None:
    shop = Shop()
    goods = CATALOG + [Bottle(ml, liquid, ml if liquid else 0) for ml in BOTTLE_PRICES for liquid in [*LIQUIDS, None]]
    for thing in goods:
        label = goods_label(Offer(thing, 100), shop)
        assert len(label) + 2 <= WIDTH, (len(label), label)


def look(app: ShopApp, title: str = "") -> str:
    text = "\n".join(strip.text.rstrip() for strip in app.screen._compositor.render_strips())
    if VERBOSE and title:
        print(f"--- {title}\n{text}\n")
    assert not CHINESE.search(text), text
    return text


def test_controls_keep_their_lines() -> None:
    for line in lang.ENGLISH_OPERATIONS.splitlines():
        assert len(line) <= SIDE_WIDTH - 2, line


async def test_random_play() -> None:
    for seed, size in enumerate([(100, 30), (80, 24), (WIDTH, 20), (100, 24), (140, 45)]):
        app = ShopApp()
        rng = random.Random(seed)
        async with app.run_test(size=size) as pilot:
            app.shop = Shop(random.Random(seed))
            for turn in range(120):
                await pilot.press("escape" if len(app.shop.query) > 1 else rng.choice(KEYS))
                if turn % 30 == 29:  # days are long for random keys
                    app.shop._close()
                    app.shop.day = RENT_EVERY - 1 if turn > 60 else app.shop.day
                    app.shop._open()
                    app.draw()
                    await pilot.pause()
                look(app, f"{size}, turn {turn}" if turn in (25, 100) else "")


async def test_panel_fits() -> None:
    """Every page of the right column, for everything the cursor can be on, in 24 rows."""
    app = ShopApp()
    async with app.run_test(size=(100, 24)) as pilot:
        furnace = Furnace([CATALOG[0], CATALOG[-2], CATALOG[-1]] * 3)
        shop = app.shop = Shop(random.Random(1))
        shop.gear.append(furnace)
        every = [shop.customer, Customer(lang.tr(NAMES[0]), "", offers=tuple(Offer(i, 9) for i in CATALOG)), None,
                 Customer("", "", rent=200)]
        shop.table = [furnace, Bottle(750), Bottle(2000, LIQUIDS[0], 5)]
        for shop.customer in every:
            for shop.cursor in range(len(shop.upper + shop.results)):
                for app.page in range(len(PAGES)):
                    app.draw()
                    side = app.query_one("#side")
                    tall = side.get_content_height(app.size, app.size, SIDE_WIDTH - 2)
                    assert tall <= 24, (tall, look(app))
                    assert not CHINESE.search(str(side.visual)), side.visual


async def main() -> None:
    failed = 0
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            try:
                result = test()
                if result:
                    await result
                print(f"ok    {name}")
            except Exception as error:
                failed += 1
                print(f"FAIL  {name}: {error!r}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    asyncio.run(main())
