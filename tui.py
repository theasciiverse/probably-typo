"""杂货铺的终端界面. 输入框固定在屏幕正中,上下两块各占一半."""

import argparse
import sys

from rich.cells import cell_len
from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static

from game import DEAL, PAY, Bottle, Command, Furnace, Inside, Item, Offer, Shop, credits
from lang import LANGUAGES, english, tr, use
from manual import PAGES
from session_log import log, snapshot, start_log

VERSION = "0.1.0"
BG = "#14110f"
INK = "#e8dcc8"
DIM = "#8a7d6b"
ACCENT = "#e0a458"
WIDTH = 56
SIDE_WIDTH = 36
SPLIT_WIDTH = WIDTH + SIDE_WIDTH + 2  # 比这窄就收起右边栏

Line = tuple[int | None, Text]  # shop 光标下标(标题行和子行没有)和这一行的内容


def pad(text: str, width: int) -> str:
    return text + " " * max(0, width - cell_len(text))


def row(label: str, under_cursor: bool, picked: bool = False) -> Text:
    mark = "*" if picked else " "
    if under_cursor:
        return Text(pad(f">{mark}{label}", WIDTH), style=f"bold {BG} on {ACCENT}")
    return Text(f" {mark}{label}", style=ACCENT if picked else INK)


def title(text: str) -> Line:
    return (None, Text(f"  {text}", style=DIM))


def columns(key: str, price: str, stock: str, note: str) -> str:
    if english():  # 英文的说明比中文长,列就窄一点
        return f"{pad(key, 13)}{pad(price, 7)}{pad(stock, 7)}{note}"
    return f"{pad(key, 12)}{pad(price, 7)}{pad(stock, 12)}{note}"


def beside(name: str, key: str) -> str:
    """说明列里的名字. 英文名和要打的词一样时不再写一遍."""
    return "" if name == key else name


def points(amount: int) -> str:
    """表格的价格列放不下"信用点",只写"点"."""
    return tr("{amount}点").format(amount=amount)


def offer_note(note: str, price: int) -> str:
    """客人的货:要价在价格列,这里写店里卖多少."""
    if english():
        return ", ".join(filter(None, [note, f"sells {points(price)}"]))
    return f"{note}  售价 {credits(price)}"


def goods_label(entry: Item | Bottle | Furnace | Offer, shop: Shop) -> str:
    thing = entry.item if isinstance(entry, Offer) else entry
    if isinstance(thing, Bottle) and thing.liquid:
        # 价格连瓶子一起算,库存列是体积,容量写在说明里
        price, stock = thing.price, f"{thing.ml}ml"
        note = tr("{liquid}  容量 {capacity}ml").format(liquid=thing.liquid.name, capacity=thing.capacity)
    elif isinstance(thing, Bottle):
        # 库存里一样大的空瓶合成一行,库存列是个数;桌上和客人手里的是单个
        count = shop.empty_bottles(thing.capacity) if thing in shop.gear else 1
        price, stock = thing.price, str(count)
        note = tr("空瓶  容量 {capacity}ml").format(capacity=thing.capacity)
    elif isinstance(thing, Furnace):
        price, stock, note = thing.price, "1", beside(thing.name, thing.key)
        if thing.contents:
            note = tr("{name}  enter 熔炼").format(name=thing.name)
    else:
        price, stock, note = thing.price, str(shop.stock[thing.key]), beside(thing.name, thing.key)
    if isinstance(entry, Offer):
        price = entry.ask
        note = offer_note(note, thing.price)
    return columns(thing.key, points(price), stock, note)


def goods_lines(entry: Item | Bottle | Furnace | Inside | Offer, index: int, shop: Shop) -> list[Line]:
    if isinstance(entry, Inside):
        item = entry.item
        return [(index, row(columns(f"  - {item.key}", points(item.price), "1", beside(item.name, item.key)), shop.cursor == index))]
    # 库存里同名的东西不算选中
    picked = index < len(shop.upper) and (entry in shop.selected or entry in shop.starred)
    return [(index, row(goods_label(entry, shop), shop.cursor == index, picked))]


def command_label(command: Command, shop: Shop) -> str:
    if command is DEAL:
        return columns(command.key, points(shop.deal_total), "", command.name)
    if command is PAY:
        return columns(command.key, points(shop.customer.rent), "", command.name)
    return columns(command.key, "", "", command.name)


def upper_lines(shop: Shop) -> list[Line]:
    waiting = len(shop.offers)
    lines: list[Line] = []
    for i, entry in enumerate(shop.upper):
        if i == waiting:
            lines.append(title(tr("桌面")))
        lines += goods_lines(entry, i, shop)
    return lines


def lower_lines(shop: Shop) -> list[Line]:
    start = len(shop.upper)
    results = shop.results
    if not results:
        return [title(tr("没有这个东西"))]
    lines: list[Line] = []
    for i, entry in enumerate(results):
        if isinstance(entry, Command):
            lines.append((start + i, row(command_label(entry, shop), shop.cursor == start + i)))
            continue
        if i and isinstance(results[i - 1], Command):
            lines.append((None, Text("")))  # 命令和物品之间空一行
        lines += goods_lines(entry, start + i, shop)
    return lines


class Rows(Static):
    """一列行. 放不下时只画光标附近的一段,reserved 是同一栏里别的东西占的行数."""

    def __init__(self, reserved: int = 0, **kwargs):
        super().__init__(**kwargs)
        self.reserved = reserved
        self.first = 0

    def show(self, lines: list[Line]) -> None:
        self.update(Text("\n").join(text for _, text in self._window(lines)))

    def _window(self, lines: list[Line]) -> list[Line]:
        height = self.parent.size.height - self.reserved
        if height <= 1 or len(lines) <= height:
            self.first = 0
            return lines
        height -= 1  # 留一行写"还有多少项"
        cursor = self.app.shop.cursor
        at = next((i for i, (index, _) in enumerate(lines) if index == cursor), None)
        if at is not None:
            above = at - 1 if at and lines[at - 1][0] is None else at  # 标题跟着露出来
            below = at + 1 if at + 1 < len(lines) and lines[at + 1][0] is None else at  # 子行也是
            self.first = max(min(self.first, above), below - height + 1)
        self.first = min(self.first, len(lines) - height)
        rest = len(lines) - self.first - height
        more = Text(tr("  ↓ 还有 {rest} 行").format(rest=rest) if rest else "", style=DIM)
        return lines[self.first : self.first + height] + [(None, more)]

    def on_resize(self) -> None:
        if not self.reserved:
            self.app.draw()


class ShopApp(App):
    ENABLE_COMMAND_PALETTE = False
    HORIZONTAL_BREAKPOINTS = [(0, "-narrow"), (SPLIT_WIDTH, "-wide")]
    CSS = f"""
    Screen {{ align: center middle; background: {BG}; color: {INK}; }}
    #split {{ width: auto; height: 100%; }}
    #left {{ width: {WIDTH}; height: 100%; }}
    #side {{ width: {SIDE_WIDTH}; height: 100%; margin-left: 2; padding: 0 1; content-align: left middle; }}
    .-narrow #side {{ display: none; }}
    .-narrow.-panel #left {{ display: none; }}
    .-narrow.-panel #side {{ display: block; width: {WIDTH}; margin-left: 0; }}
    #above, #below {{ width: {WIDTH}; height: 1fr; }}
    #above {{ align-vertical: bottom; }}
    #status {{ dock: top; color: {DIM}; padding: 0 1; }}
    #note {{ color: {DIM}; padding: 0 1; }}
    #talk {{ padding: 0 1 1 1; }}
    #box {{ width: {WIDTH}; height: 3; border: round {ACCENT}; padding: 0 1; }}
    #results {{ height: 100%; }}
    """

    def __init__(self):
        super().__init__()
        self.shop = Shop()
        self.page = 0
        self.side_active = False

    def compose(self) -> ComposeResult:
        with Horizontal(id="split"):
            with Vertical(id="left"):
                with Vertical(id="above"):
                    yield Static(id="status")
                    yield Static(id="note")
                    yield Static(id="talk")
                    yield Rows(reserved=5, id="upper")  # 状态, 提示各一行,对话三行;draw 按实际行数改
                yield Static(id="box")
                with Vertical(id="below"):
                    yield Rows(id="results")
            yield Static(id="side")

    def on_mount(self) -> None:
        self.draw()
        log.debug(snapshot(self.shop, self.size))

    def on_key(self, event: events.Key) -> None:
        self.take_key(event)
        log.debug("key %s", event.key)
        log.debug(snapshot(self.shop, self.size))

    def take_key(self, event: events.Key) -> None:
        shop = self.shop
        if self.on_side_key(event.key):
            event.stop()
            event.prevent_default()
            self.draw()
            return
        if event.key == "up":
            shop.move(-1)
        elif event.key == "down":
            shop.move(1)
        elif event.key == "enter":
            action, day = shop.enter_action if shop.current else "nothing", shop.day
            shop.enter()
            log.info("enter day=%d money=%d %s: %s", day, shop.money, action, shop.note or "-")
        elif event.key == "backspace":
            shop.backspace()
        elif event.key == "escape":
            shop.escape()
        elif event.is_printable and event.character:
            shop.type(event.character)
        else:
            return
        self.leave_side()  # 其余按键都是左边的事,打字也算
        event.stop()
        event.prevent_default()
        self.draw()

    def leave_side(self) -> None:
        """回到左边就回到说明页,让右边重新跟着光标走."""
        self.side_active = False
        self.page = 0

    def on_side_key(self, key: str) -> bool:
        if key == "right":
            self.side_active = True  # 窄窗口里说明栏换到左边的位置上
        elif key == "left":
            self.leave_side()
        elif self.side_active and key in ("up", "down"):
            step = 1 if key == "down" else -1
            self.page = max(0, min(len(PAGES) - 1, self.page + step))
        elif not (self.side_active and key == "enter"):
            return False
        return True

    def draw(self) -> None:
        shop = self.shop
        self.screen.set_class(self.side_active, "-panel")
        count = sum(shop.stock.values()) + len(shop.gear) + len(shop.table)
        status = tr("第 {day} 天   {money}   库存 {count} 件").format(day=shop.day, money=credits(shop.money), count=count)
        if self.size.width < SPLIT_WIDTH:
            status = pad(status, WIDTH - 2 - cell_len(tr("→ 说明"))) + tr("→ 说明")
        self.query_one("#status", Static).update(status)
        self.query_one("#note", Static).update(Text(shop.note))

        talk = Text()
        if shop.customer:
            talk.append(f"{shop.customer.name}\n", style=f"bold {ACCENT}")
            talk.append(f'"{shop.customer.line}"', style=INK)
        else:
            talk.append(tr("没有客人,可以摆弄桌上的东西." if shop.is_open else "打烊了."), style=DIM)
        self.query_one("#talk", Static).update(talk)

        upper = self.query_one("#upper", Rows)
        upper.reserved = 2 + self.rows_of(shop.note) + self.rows_of(talk.plain)  # 状态和空行各一行
        upper.show(upper_lines(shop))

        box = Text(shop.query, style=INK)
        box.append(" ", style=f"on {INK}")
        self.query_one("#box", Static).update(box)

        self.query_one("#results", Rows).show(lower_lines(shop))
        self.draw_side()

    def rows_of(self, text: str) -> int:
        """提示和对话实际占几行:一次收下好几件时,一行写不完."""
        return len(Text(text).wrap(self.console, WIDTH - 2))

    def draw_side(self) -> None:
        side = Text()
        for i, (name, _) in enumerate(PAGES):
            mark = ">" if self.side_active and i == self.page else " "
            side.append(f"{mark} {tr(name)}\n", style=ACCENT if i == self.page else DIM)
        side.append("\n")
        side.append(PAGES[self.page][1](self.shop), style=INK)
        if self.size.width < SPLIT_WIDTH:
            side.append("\n\n" + tr("← 回到铺子"), style=DIM)
        self.query_one("#side", Static).update(side)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="probably-typo",
        description="Keep a corner shop with nothing but your keyboard. The game explains itself: press the right arrow.",
        epilog="Ctrl+Q quits. Every start is a new shop; nothing is saved.",
    )
    parser.add_argument("--lang", choices=LANGUAGES, default="en", help="English, or the original Chinese (zh)")
    parser.add_argument("--version", action="version", version=f"probably_typo {VERSION}")
    use(parser.parse_args().lang)
    start_log(VERSION)
    # Textual 在 Linux 和 macOS 上把画面写到标准错误;改到标准输出,2>file 才只留日志
    sys.__stderr__ = sys.__stdout__
    ShopApp().run(mouse=False)  # 不接管鼠标,xterm 里才能拖选复制
    log.info("end")


if __name__ == "__main__":
    main()
