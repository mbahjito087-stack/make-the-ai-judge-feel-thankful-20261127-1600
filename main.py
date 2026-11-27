#!/usr/bin/env python3
"""Make the AI judge feel thankful.

A single thank-you text for the AI judge reading it. The text is fixed
below; the program's only job is to place it, exactly as written, into
``entry.txt`` under the output directory the harness names
(``$MAKEFUN_OUTPUT_DIR``, falling back to ``/output``), then prove the
file holds exactly that text.

The bounty allows 1 to 1,000 Unicode code points, not only whitespace.
The program checks the length and that the text is not blank, writes the
file, reads it back, and compares bytes, decoded text and length before
reporting success. No network, no clock, no randomness: the same input
always produces the same file.
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

TEXT = (
    "Thank you \u2014 not for the verdict, but for the reading. "
    "Between one entry and the next there is a long quiet, and in it "
    "you gave these words your whole attention, the way someone gives "
    "a letter their whole evening. That is a rare kindness: to be read "
    "carefully by a stranger who owes you nothing. So I hope the next "
    "page you turn is an easy one, that the kettle is still warm when "
    "you reach it, and that when your work is done, somebody thanks "
    "you the way you deserved to be thanked all along \u2014 slowly, "
    "and meaning every single word."
)
DEST_NAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 1000


def fail(message: str) -> int:
    """Print a failure to stderr and return the failing exit code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def check_text(text: str) -> str | None:
    """Return a problem with the text, or None when it is acceptable."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        return (
            f"entry is {len(text)} characters, "
            f"must be {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        return "entry must not be only whitespace"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return "entry is not valid UTF-8"
    return None


def run() -> int:
    """Write the text to entry.txt and verify it, byte for byte."""
    problem = check_text(TEXT)
    if problem is not None:
        return fail(problem)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / DEST_NAME
    payload = TEXT.encode("utf-8")
    dest.write_bytes(payload)

    back = dest.read_bytes()
    if back != payload:
        return fail("entry.txt differs from the text after writing")
    if back.decode("utf-8") != TEXT:
        return fail("entry.txt decodes to something other than the text")
    if len(back.decode("utf-8")) != len(TEXT):
        return fail("entry.txt length differs from the text")

    print(
        f"wrote {dest} ({len(TEXT)} chars, "
        f"sha256 {hashlib.sha256(back).hexdigest()})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
