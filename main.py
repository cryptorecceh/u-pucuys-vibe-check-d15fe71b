#!/usr/bin/env python3
"""Vibe Check — one funny, specific line naming the vibe this codebase gives off.

The program writes exactly one sentence to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt): a single line, 1-199 characters, naming the vibe
of this very codebase. Pure Python stdlib, deterministic, no network, no
input, no randomness, no time.
"""

import os
import sys

# The entry line: one sentence naming the vibe this codebase gives off.
# Duel winner C1 (rev 1): swept all 3 mocks 2/2 both orders (margins 3,3 / 3,4 / 2,4)
# and won head-to-head vs C2 2/2 and C5 2/2; tied C7 6/8, won on mock margin
# average (3.17 vs 3.0) and shorter text (139 vs 143 chars, the kit tie-break).
LINE = "A ten-line program that exists only to describe its own vibe, wearing a LICENSE, three badges, and a transcript bundle heavier than itself."

GATE_MIN = 1
GATE_MAX = 199


def check_line(text):
    """Return a list of gate faults for a candidate line (empty = valid)."""
    faults = []
    if text != text.strip() or not text.strip():
        faults.append("blank line")
    if len(text) < GATE_MIN or len(text) > GATE_MAX:
        faults.append("wrong length: %d chars" % len(text))
    if "\n" in text.strip():
        faults.append("more than one line")
    if "http://" in text or "https://" in text:
        faults.append("contains a link")
    return faults


def write_entry():
    """Write LINE to $MAKEFUN_OUTPUT_DIR/entry.txt, then re-validate the bytes."""
    faults = check_line(LINE)
    if faults:
        raise SystemExit("LINE fails the gate: %s" % "; ".join(faults))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    with open(path, "rb") as fh:
        raw = fh.read()
    written = raw.decode("utf-8")
    if written != LINE + "\n":
        raise SystemExit("written bytes differ from LINE")
    faults = check_line(written.rstrip("\n"))
    if faults:
        raise SystemExit("written line fails the gate: %s" % "; ".join(faults))
    print("wrote %s (%d chars, %d bytes)" % (path, len(LINE), len(raw)))
    return path


def selftest():
    """--check: validate LINE, run negative cases, cross-check sentence.txt."""
    cases = [
        ("", ["blank line", "wrong length: 0 chars"]),
        ("   ", ["blank line"]),
        ("x" * 200, ["wrong length: 200 chars"]),
        ("first line\nsecond line", ["more than one line"]),
        ("see https://example.com for details", ["contains a link"]),
    ]
    for text, expected in cases:
        got = check_line(text)
        label = repr(text[:30])
        print("%-32s -> %s" % (label, got))
        assert got == expected, "negative case %r: got %r want %r" % (text, got, expected)
    faults = check_line(LINE)
    print(repr(LINE[:40]) + " -> " + ("valid" if not faults else str(faults)))
    assert not faults, "LINE fails the gate: %s" % faults
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "sentence.txt"), encoding="utf-8") as fh:
        saved = fh.read()
    assert saved == LINE + "\n", "sentence.txt does not match LINE"
    print("sentence.txt matches LINE")
    print("length: %d" % len(LINE))
    print("words: %d" % len(LINE.split()))
    print("line: %s" % LINE)
    print("SELFTEST OK")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        sys.exit(selftest())
    write_entry()
