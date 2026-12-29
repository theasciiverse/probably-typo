#!/bin/sh
# Builds probably_typo with Nuitka for the machine this runs on and lays out
# the archive's contents in out/. The players need no Python.
#
#   sh asciiverse/build.sh            (macOS, Windows in Git Bash; PYTHON=... to choose one)
#   asciiverse/build-linux.sh         (Linux: this script in the manylinux container)
#
# The result is a folder, not one file (Nuitka's --standalone): one file would
# unpack itself into the temporary folder at every start.
set -eu
cd "$(dirname "$0")/.."
: "${PYTHON:=python3}" "${JOBS:=0}"
[ "$JOBS" = 0 ] && JOBS=$("$PYTHON" -c 'import os; print(os.cpu_count())')

"$PYTHON" -m pip install --quiet --disable-pip-version-check "nuitka[onefile]==4.4.4" -r asciiverse/requirements.txt

# What the game never uses, but Python's library would bring along: OpenSSL
# (hashlib, and asyncio's ssl), bz2, lzma and uuid. The text codecs stay: Python
# needs the one of the system's language on Windows. _bisect is the fast version
# of a module, which Nuitka leaves out unless asked. The widgets are loaded by name.
rm -rf build out
"$PYTHON" -m nuitka --standalone --assume-yes-for-downloads --quiet --jobs="$JOBS" \
  --output-dir=build --output-filename=probably-typo \
  --include-module=_bisect --include-module=textual.widgets._static \
  --nofollow-import-to=_hashlib,_ssl,_bz2,_lzma,_uuid,unittest,aiohttp,IPython \
  --report=build/report.xml \
  tui.py

mkdir out
cp -R build/tui.dist/. out/
cp LICENSE PATCHES.md out/
"$PYTHON" - <<'PY'
"""The licenses of Python and of every package in the build."""
import importlib.metadata, os, re, shutil, sys, sysconfig
for folder in (sysconfig.get_path("stdlib"), sys.base_prefix):
    found = [os.path.join(folder, name) for name in ("LICENSE.txt", "LICENSE") if os.path.isfile(os.path.join(folder, name))]
    if found:
        shutil.copy(found[0], "out/LICENSE-python.txt")
        break
else:
    sys.exit("Python's license file was not found")
with open("asciiverse/requirements.txt", encoding="utf-8") as wanted:
    names = [line.split("==")[0] for line in wanted if "==" in line]
with open("out/LICENSES-packages.txt", "w", encoding="utf-8", newline="\n") as out:
    for name in names:
        package = importlib.metadata.distribution(name)
        texts = [f for f in package.files if re.search(r"\.dist-info/(.*/)?(LICEN[CS]E|COPYING)[^/]*$", str(f))]
        if not texts:
            sys.exit(f"{name}: no license file")
        for text in texts:
            out.write(f"===== {name} {package.version}: {text.name}\n\n{text.locate().read_text(encoding='utf-8').strip()}\n\n\n")
PY
