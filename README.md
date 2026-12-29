# probably_typo

*"Hey boss, get me an [umbrella]."* You keep a corner shop, and there's nothing in it
but a counter, a furnace and your keyboard. Type what they want, put it on the table,
make the deal. Every seventh day the landlord is first through the door.

This is the Asciiverse edition. The game is qubaitian's, from
https://github.com/qubaitian/probably_typo ; **the English is ours, not the author's**,
and `PATCHES.md` lists what else this edition changes. The original Chinese is still in
it: start it with `--lang zh`. The author's own README is [README.zh.md](README.zh.md).

## Play

    av install probably-typo
    av play probably-typo

It runs on Linux, macOS and Windows and needs a UTF-8 terminal of **56x20 or larger**.
From 94 columns on, the help stands beside the shop. The game is written in Python, but
you need none: an archive from this repository's releases has everything in it. Keep its
files together and start `probably-typo`.

## Controls

| Key | |
|---|---|
| letters | find commands and goods: `c` finds `close` and `cola` |
| Up / Down | move the cursor; while you type, only between what matches |
| Enter | put goods on the table; select goods on the table or for sale |
| Left / Right | the shop, or the help |
| Esc | clear the search, deselect |
| Ctrl+Q | quit |

- **Somebody buys**: they say what they want, with the word to type in brackets. Type
  it, press Enter, then `deal`.
- **Somebody sells**: press Enter on the goods you'd like (they get a `*`), then `deal`.
  Look at the price first: some ask more than you can sell it for.
- **Bottles**: select one on the table, then press Enter on another to pour. A customer
  who wants 750ml won't take a big bottle.
- **The furnace**: select ore and a battery, press Enter on the furnace to put them in,
  and Enter again to smelt.
- `no` sends a customer away without calling the next, `next` calls one in, `close`
  ends the day, `open` starts a new one.
- Every 7 days the landlord comes for 200 credits. If you don't have them, you owe them.

Every start is a new shop: the game saves nothing and writes no files.

## Options

- `--lang en` or `--lang zh`: the language

If something goes wrong, `LOG_LEVEL=debug probably-typo 2>typo.log` keeps a log.

## Network

The game opens no connections. The author's version for the browser (`serve.py` and
`web/`) is in this repository but not in the packaged game.

## Run or build from source

With Python 3.11 or newer:

    git clone https://github.com/theasciiverse/probably-typo.git
    cd probably-typo
    python3 -m pip install -r asciiverse/requirements.txt
    python3 tui.py

`python3 test_english.py` and `python3 test_tui.py` run the tests.
`asciiverse/build-linux.sh` (with docker) and `asciiverse/build.sh` (macOS, Windows) make
the packaged game in `out/`.

## License

MIT, see [LICENSE](LICENSE). The packaged game contains Python and the packages Textual,
Rich, Pygments, markdown-it-py, mdit-py-plugins, linkify-it-py, mdurl, platformdirs and
typing_extensions; their licenses are in `LICENSE-python.txt` and `LICENSES-packages.txt`.
