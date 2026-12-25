"""Gate-check and publish the emptymug one-liner.

The entry is the text message an empty mug would send its owner at
3:00 PM, stored in entry.txt next to this file so anyone can read
the line without opening code. The bounty gate wants one clean
UTF-8 line of at most 160 characters. This runner enforces that
gate plus a few house rules (no placeholder text, no curly quotes,
the three required phrases present), publishes the accepted line
to the output folder, and verifies the published copy matches the
source byte for byte before it reports success.
"""

import os
import sys
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENTRY_PATH = BASE_DIR / "entry.txt"
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
PUBLISHED_PATH = OUTPUT_DIR / "entry.txt"

MAX_CHARACTERS = 160
MIN_WORD_COUNT = 5
REQUIRED_PHRASES = ("3:00 PM", "empty", "Refill me")
CURLY_QUOTES = "“”‘’"
PLACEHOLDER_MARKS = ("{", "}", "TODO", "FIXME", "XXX")


def read_entry_bytes():
    """Return the raw entry bytes, rejecting framing artefacts."""
    raw = ENTRY_PATH.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if raw[:1].isspace() or raw[-1:].isspace():
        raise SystemExit("entry.txt has whitespace framing the line")
    if b"\t" in raw:
        raise SystemExit("entry.txt contains a tab character")
    return raw


def decode_entry(raw):
    """Decode the entry as UTF-8 or stop with a clear message."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as problem:
        raise SystemExit(f"entry.txt is not valid UTF-8: {problem}")


def layout_problems(line):
    """Check the one-line layout rules of the gate."""
    problems = []
    if "\n" in line or "\r" in line:
        problems.append("the entry spans more than one line")
    if line != line.strip() or not line.strip():
        problems.append("the entry has stray outer whitespace")
    if "  " in line:
        problems.append("the entry contains a double space")
    if any(unicodedata.category(char) == "Cc" for char in line):
        problems.append("the entry contains a control character")
    return problems


def wording_problems(line):
    """Check punctuation, placeholders and required phrases."""
    problems = []
    if line[:1] in "\"'" and line[-1:] in "\"'":
        problems.append("the entry is wrapped in quotation marks")
    if any(char in line for char in CURLY_QUOTES):
        problems.append("the entry uses curly quotation marks")
    if any(mark in line for mark in PLACEHOLDER_MARKS):
        problems.append("the entry still contains a placeholder")
    if not line.endswith((".", "!", "?")):
        problems.append("the entry lacks closing punctuation")
    for phrase in REQUIRED_PHRASES:
        if phrase not in line:
            problems.append(f"the entry is missing {phrase!r}")
    return problems


def size_problems(line):
    """Check the length ceiling and basic word-count floor."""
    problems = []
    if len(line) > MAX_CHARACTERS:
        problems.append(
            f"the entry is {len(line)} chars, over {MAX_CHARACTERS}")
    words = line.split()
    if len(words) < MIN_WORD_COUNT:
        problems.append(f"the entry has fewer than {MIN_WORD_COUNT} words")
    triples = zip(words, words[1:], words[2:])
    if any(first == second == third for first, second, third in triples):
        problems.append("the entry repeats one word three times running")
    return problems


def collect_problems(line):
    """Run every gate check and gather all complaints at once."""
    return layout_problems(line) + wording_problems(line) + size_problems(line)


def publish(line):
    """Write the accepted line out and read it back for proof."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PUBLISHED_PATH.write_text(line, encoding="utf-8")
    if PUBLISHED_PATH.read_bytes() != ENTRY_PATH.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return PUBLISHED_PATH


def main(argv=None):
    line = decode_entry(read_entry_bytes())
    problems = collect_problems(line)
    if problems:
        print("entry rejected: " + "; ".join(problems), file=sys.stderr)
        return 1
    destination = publish(line)
    print(f"emptymug line accepted: {len(line)} characters, "
          f"{len(line.split())} words -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
