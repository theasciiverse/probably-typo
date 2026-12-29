"""The game's texts in English, beside upstream's Chinese.

The Chinese stays in the code where upstream has it, and is the key here:
tr("成交") is "make the deal" in English and "成交" in Chinese. English is what
the game starts in; --lang zh plays it as its author wrote it.

The English is Asciiverse's, not the author's. After a merge wrap new texts in
tr() and run test_english.py: it names what is missing and what doesn't fit.
"""

LANGUAGES = ("en", "zh")
current = "en"


def use(language: str) -> None:
    global current
    assert language in LANGUAGES, language
    current = language


def tr(text: str) -> str:
    return text if current == "zh" else ENGLISH[text]


def english() -> bool:
    return current == "en"


def capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def wanted(key: str, name: str, ml: int = 0) -> str:
    """What a customer asks for, with the word to type in brackets."""
    if english():
        return f"a {ml}ml bottle of [{key}]" if ml else WANTED[key]
    return f"{ml}ml{name}[{key}]" if ml else f"{name}[{key}]"


WANTED = {
    "battery": "a [battery]",
    "bread": "a loaf of [bread]",
    "eggs": "some [eggs]",
    "lighter": "a [lighter]",
    "matches": "a box of [matches]",
    "noodles": "some instant [noodles]",
    "rice": "a bag of [rice]",
    "salt": "some [salt]",
    "soap": "a bar of [soap]",
    "tea": "some [tea] leaves",
    "tissue": "some [tissue]s",
    "umbrella": "an [umbrella]",
    "ore": "some [ore]",
    "ingot": "a metal [ingot]",
}

ENGLISH = {
    # goods; the table shows a name only where it says more than the word to type
    "电池": "battery",
    "面包": "bread",
    "鸡蛋": "eggs",
    "打火机": "lighter",
    "火柴": "matches",
    "泡面": "instant noodles",
    "大米": "rice",
    "盐": "salt",
    "肥皂": "soap",
    "茶叶": "tea leaves",
    "纸巾": "tissues",
    "雨伞": "umbrella",
    "矿石": "ore",
    "金属锭": "metal ingot",
    "水": "water",
    "可乐": "cola",
    "啤酒": "beer",
    "牛奶": "milk",
    "熔炉": "furnace",
    "{liquid} {capacity}ml瓶": "{capacity}ml {liquid}",
    "空瓶 {capacity}ml": "empty {capacity}ml bottle",
    # commands
    "成交": "make the deal",
    "下一个客户": "next customer",
    "打发走": "send them away",
    "关门": "close for the day",
    "开门": "open the shop",
    "交 {rent}": "pay the rent",
    # money
    "{amount} 信用点": "{amount} credits",
    "{amount}点": "{amount} cr",
    # customers
    "阿姨": "Auntie",
    "大爷": "Grandpa",
    "小学生": "Schoolkid",
    "外卖员": "Delivery rider",
    "程序员": "Programmer",
    "保安": "Security guard",
    "隔壁老板": "Shopkeeper from next door",
    "房东": "Landlord",
    "来个{}.": "I'd like {}.",
    "有{}吗?我要一个.": "Got {}? That's all I need.",
    "老板,拿个{}.": "Hey boss, get me {}.",
    "急用,{}有没有?": "It's urgent! Do you have {}?",
    "我这儿有几样东西,你收不收?": "I've got a few things here. Will you buy them?",
    "家里清出来的,便宜给你.": "I've been clearing out at home. Yours, and cheap.",
    "收一件也行,看看?": "Even if you only take one. Have a look?",
    "谢了.": "Thanks.",
    "谢了,剩下的还收吗?": "Thanks. Will you take the rest, too?",
    "七天到了. 租金 {rent}.": "Seven days are up. The rent is {rent}.",
    "下个七天再来.": "I'll be back in seven days.",
    # what just happened
    "倒出的瓶子是空的.": "The bottle you pour from is empty.",
    "两种液体不能混.": "Different liquids don't mix.",
    "接的瓶子满了.": "The bottle you pour into is full.",
    "倒了 {amount}ml {liquid}.": "Poured {amount}ml of {liquid}.",
    "只有固体能放进熔炉.": "Only solid things go into the furnace.",
    "要有矿石和电池才能熔炼.": "Smelting takes ore and a battery.",
    "炼出 {count} 块{ingot}.": "Out of the furnace: {count} x {ingot}.",
    "{name}走了.": "{name} has left.",
    "第 {day} 天打烊. 进账 {earned},支出 {spent}.": "Day {day} is over. In: {earned}. Out: {spent}.",
    "打烊了.": "The shop is closed.",
    "{name}没货了.": "Out of stock: {name}.",
    "{name}:这不是我要的.": "{name}: that's not what I want.",
    "先把东西放上桌.": "Put something on the table first.",
    "先选中要收的货.": "First select what you want to buy.",
    "钱不够.": "Not enough money.",
    "-{total}  收下{goods}.": "-{total}  Bought: {goods}.",
    "交了房租.": "Rent paid.",
    "钱不够,欠着 {debt}.": "Not enough, so you owe {debt}.",
    # what Enter does
    "取出到桌上": "take it out, onto the table",
    "选中": "select",
    "取消选中": "deselect",
    "放上桌": "put it on the table",
    "放进熔炉": "put it in the furnace",
    "熔炼": "smelt",
    "放回库存": "put it back in stock",
    "倒过来": "pour into this one",
    # the screen
    "第 {day} 天   {money}   库存 {count} 件": "Day {day}   {money}   {count} items in stock",
    "没有客人,可以摆弄桌上的东西.": "No customer. Time to sort out the table.",
    "桌面": "On the table",
    "没有这个东西": "Nothing by that name",
    "{liquid}  容量 {capacity}ml": "holds {capacity}ml",
    "空瓶  容量 {capacity}ml": "empty, {capacity}ml",
    "{name}  enter 熔炼": "Enter: smelt",
    "  ↓ 还有 {rest} 行": "  ↓ {rest} more",
    "→ 说明": "→ help",  # these two are ours in Chinese, too
    "← 回到铺子": "← back to the shop",
    # the panel on the right: goods
    "熔炉的能源,一节配一块矿石.": "Powers the furnace: one battery for each piece of ore.",
    "当天卖得快的主食.": "Everybody eats it, and it sells fast.",
    "按个卖,别摔了.": "Sold one by one. Don't drop them.",
    "小东西,利润薄.": "A small thing with a slim profit.",
    "最便宜的东西,图个方便.": "The cheapest thing you sell. Handy to have.",
    "加班的人常来买.": "A favorite of people who work late.",
    "一袋很贵,卖掉一袋顶好几单.": "A bag is expensive. Selling one is worth several other deals.",
    "家家都要用,不愁卖.": "Every home needs it. It sells itself.",
    "放不坏的日用品.": "An everyday thing that never goes bad.",
    "价格高,收的时候看清要价.": "Expensive. Mind the asking price when you buy.",
    "便宜的日用品.": "A cheap everyday thing.",
    "下雨天才想起来的东西.": "Nobody thinks of it until it rains.",
    "放进熔炉,配一节电池炼成金属锭.": "Put it in the furnace with a battery to make a metal ingot.",
    "矿石炼出来的,比原料值钱.": "Smelted from ore, and worth more than what went in.",
    # commands
    "结算. 客人买:把桌上他要的东西交给他. 客人卖:付钱收下标星的货.":
        "Settle up. A buyer gets what they asked for from the table. A seller gets paid for the goods marked *.",
    "送走当前客人,叫下一位进来.": "Say goodbye to this customer and call in the next.",
    "送走客人,但不叫下一位. 店里空着,可以慢慢收拾桌子.":
        "Send the customer away without calling the next. With the shop empty you can take your time at the table.",
    "结束这一天,桌上的东西全部回库存.": "End the day. Everything on the table goes back into stock.",
    "开始新的一天.": "Start a new day.",
    "交房租. 房东每 7 天来一次,交了才走.": "The landlord comes every 7 days and won't leave without it.",
    # and the rest of the panel
    "里面:{liquid} {ml}ml": "Inside: {ml}ml of {liquid}",
    "里面:{goods}": "Inside: {goods}",
    "空的": "nothing",
    "瓶子,容量 {capacity}ml": "Bottle, holds {capacity}ml",
    "连瓶售价 {price}": "Sells at {price}, bottle included",
    '配方见"配方"页': "See the Recipes page",
    "售价 {price},库存 {count}": "Sells at {price}, {count} in stock",
    "光标没有停在东西上.": "The cursor isn't on anything.",
    "客人要价 {ask}": "The customer asks {ask}",
    "{name},在熔炉里": "{name}, in the furnace",
    "Enter:{action}": "Enter: {action}",
    "说明": "What's this?",
    "操作": "Controls",
    "配方": "Recipes",
}

ENGLISH_OPERATIONS = """\
Type: find commands and goods
Up/Down: move the cursor; while you
  type, only between what matches
Left/Right: the shop, or this panel
Enter: put it on the table; select
  what's on the table or for sale
Esc: clear the search, deselect
Ctrl+Q: quit

With one thing selected, Enter on
- another bottle: pour into it
- the furnace: put it in
- another thing: select both
- the same thing: back into stock"""

ENGLISH_RECIPES = """\
The furnace

ore + battery = metal ingot

Select the ore and the battery, press Enter on the furnace to put them in, and Enter again to smelt. It makes as many as it has pairs for.

The ingots stay inside. Move the cursor to one and press Enter to take it out."""
