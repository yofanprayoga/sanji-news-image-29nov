#!/usr/bin/env python3
"""QC for the front page: every story has 2 sources, the count matches the
title, and no text block overflows its allotted lines (measured with the
same fonts and widths the renderer uses). Exits 1 on any failure.
"""
import sys

from PIL import Image, ImageDraw

import render_frontpage as R

failures = []

# 1. story count and sources
n = len(R.STORIES)
heroes = [s for s in R.STORIES if s.get("hero")]
if n != 48:
    failures.append("story count %d != 48" % n)
if len(heroes) != 3:
    failures.append("hero count %d != 3" % len(heroes))
for s in R.STORIES:
    words = s["headline"].split()
    if len(words) > 9:
        failures.append("headline >9 words: %r" % s["headline"])
    if len(s.get("sources", [])) < 2:
        failures.append("fewer than 2 sources: %r" % s["headline"])
    for u in s.get("sources", []):
        if not u.startswith("http"):
            failures.append("bad source url: %r" % u)

# 2. region coverage: exactly the 10 panels, none empty
panels = {name: [] for name, _, _ in R.REGIONS}
for s in R.STORIES:
    if not s.get("hero"):
        panels[s["region"]].append(s)
for name, lst in panels.items():
    if not lst:
        failures.append("empty panel: %s" % name)
    if len(lst) > 5:
        failures.append("panel %s has %d stories (>5)" % (name, len(lst)))

# 3. overflow: re-measure every text block with the renderer's fonts
img = Image.new("RGB", (R.W, R.H), R.PAPER)
d = ImageDraw.Draw(img)
hw = (980 - 2 * 14) // 3
for s in heroes:
    lines = R.wrap(d, s["headline"], R.font(R.SERIF_B, 25), hw)
    if len(lines) > 2:
        failures.append("hero headline wraps to %d lines: %r"
                        % (len(lines), s["headline"]))
    lines = R.wrap(d, s["fact"], R.font(R.SANS, 13), hw)
    if len(lines) > 1:
        failures.append("hero fact wraps to %d lines: %r"
                        % (len(lines), s["fact"]))
pw = 188
for name, lst in panels.items():
    compact = len(lst) >= 5
    for s in lst:
        hl = R.wrap(d, s["headline"], R.font(R.SANS_B, 12), pw - 12)
        if len(hl) > (2 if compact else 3):
            failures.append("panel %s headline wraps to %d lines: %r"
                            % (name, len(hl), s["headline"]))
        fl = R.wrap(d, s["fact"], R.font(R.SANS, 10), pw - 12)
        if len(fl) > (1 if compact else 2):
            failures.append("panel %s fact wraps to %d lines: %r"
                            % (name, len(fl), s["fact"]))

# 4. vertical fit: simulate panel heights
for name, lst in panels.items():
    compact = len(lst) >= 5
    y = 34
    for s in lst:
        hl = R.wrap(d, s["headline"], R.font(R.SANS_B, 12), pw - 12)
        fl = R.wrap(d, s["fact"], R.font(R.SANS, 10), pw - 12)
        if compact:
            y += min(len(hl), 2) * int(12 * 1.08) + 1
            y += min(len(fl), 1) * int(10 * 1.1) + 1 + 6
        else:
            y += min(len(hl), 3) * int(12 * 1.08) + 1
            y += min(len(fl), 2) * int(10 * 1.1) + 1 + 6
    if y > 320 - 8:
        failures.append("panel %s overflows vertically (%dpx)" % (name, y))

# 5. image gate: size and bytes
import os
size = os.path.getsize("entry.png")
if size > 1048576:
    failures.append("entry.png %d bytes > 1 MiB" % size)

print("stories:", n, "| heroes:", len(heroes), "| bytes:", size)
if failures:
    print("FAIL (%d):" % len(failures))
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("QC PASS")
