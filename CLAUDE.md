# probably_typo (Asciiverse packaging)

qubaitian's typing shop (Python 3.11+, Textual, MIT), packaged for the Asciiverse
catalog (id and binary `probably-typo`, title `probably_typo`, kind `game`, genre
`simulation`). Not our code: keep our changes small and separate, and list every one in
PATCHES.md. Goods, prices and rules stay as upstream made them.

- `upstream` is github.com/qubaitian/probably_typo (branch `main`, no tags); ours is
  branch `asciiverse`, `origin` github.com/theasciiverse/probably-typo.
- Run: `python3 tui.py`, needs `asciiverse/requirements.txt`. Test: `test_english.py`
  and `test_tui.py` (upstream's, Chinese), a minute each.
- The English is ours: `lang.py`, keyed by upstream's Chinese. After a merge wrap new
  texts in `tr` and run `test_english.py`: it names what is missing and what doesn't fit.
  Actions like `"熔炼"` stay Chinese inside `game.py`; `enter_action` translates them.
- Build: `asciiverse/build-linux.sh` (docker), `asciiverse/build.sh` elsewhere; both
  leave the archive's contents in `out/`. `asciiverse/measure.py` measures it.
- Play it by script: `python3 asciiverse/play-check.py out/probably-typo` (half a
  minute). `asciiverse/shopkeeper.py` serves customers from the log's state lines.
- Release: tag `v<version>+<date of upstream's last commit>-av.<n>`, push it, then run
  `asciiverse-smoke.yml` with that tag.
- Preview: `python3 asciiverse/record-preview.py out/probably-typo`.
- Catalog drafts: `asciiverse/probably-typo.toml` and `.md`, copied to hub. After a merge
  read all new texts: goods, customers and what they say.
