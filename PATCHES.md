# Changes from upstream

This is the Asciiverse packaging of
[probably_typo](https://github.com/qubaitian/probably_typo) by qubaitian, a shop
you keep by typing, in Python with Textual (MIT, `LICENSE`). Upstream is the `upstream`
remote; this build is `main` at 0bf3ce1 (November 2, 2026), version 0.1.0 by its
`pyproject.toml`, untagged. The `asciiverse` branch carries the changes below. The goods,
the prices, the customers and the rules are upstream's, but for the schoolkid below.

## English

**The English is ours, not the author's**, and no Chinese speaker has read it yet.
Upstream is in Chinese only.

- `lang.py` (new) holds every English text beside its Chinese, which stays where upstream
  has it, so merges stay easy. English is the default, `--lang zh` plays the original.
- Customers name what they want in a phrase with the word to type in brackets ("a loaf of
  [bread]"), as upstream puts it behind the Chinese name.
- The list doesn't repeat a name that is the word to type, and its columns are a little
  narrower in English. Prices say `cr` for credits.
- In English the search compares only the words to type, not the names: those would
  find things the player doesn't mean.
- The controls page also names Ctrl+Q, which always was the way out (in English only).
- `test_english.py` (new) fails on a missing translation, a Chinese character on an
  English screen, or a text that is cut off. `test_tui.py` is upstream's, in Chinese.

## Code

- **Help in narrow windows** (`tui.py`): below 94 columns the right column is hidden,
  and with it every explanation. The right arrow now shows it in place of the shop. Its
  two short texts are ours in Chinese as well.
- **Long notes** (`tui.py`): buying several bottles at once makes a note of two lines,
  which pushed the bottom of the table out of sight in small windows.
- **`no` means no** (`game.py`): a command typed in full is what Enter does. Before, `no`
  selected the noodles if there were any on the table or for sale.
- **The schoolkid** (`game.py`) never asks for or sells beer, a lighter or matches.
  Upstream draws customers and goods at random. Everyone else still can.
- **Options** (`tui.py`): `--lang`, `--version`, `--help`.
- **Session log** (`session_log.py`, new): `LOG_LEVEL=info probably-typo 2>typo.log` has
  what each Enter did; `debug` adds keys and the state of the shop. The picture goes to
  standard output on every system for that; Textual uses standard error on Linux and macOS.

The game makes no sound, writes no files, opens no connections and looks for no updates.

## Packaging

- `asciiverse/build.sh`, `asciiverse/build-linux.sh`, `asciiverse/requirements.txt` (new):
  compile the game with Nuitka into a folder that needs no Python, at the package versions
  of upstream's `uv.lock`. `asciiverse/measure.py` (new) measures its size and start.
- Upstream's version for the browser (`serve.py`, `web/`) is left as it is and not in the
  archives.
- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux, macOS and
  Windows, on x86-64 and ARM64, plus SHA256SUMS, on a `*-av.*` tag.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/shopkeeper.py` (new): hub's smoke test against
  this repo's own release, then a week in the shop by script.
- `asciiverse/record-preview.py` (new): the catalog preview.
- `asciiverse/probably-typo.toml`, `.md`, `.cast` (new): the catalog manifest, store page
  and preview.
- `README.md` is ours, upstream's is `README.zh.md`; `CLAUDE.md`, `PATCHES.md` and
  `UPSTREAM.md` are new.
