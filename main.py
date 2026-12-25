"""Publish the emptymug entry line after checking the bounty gate.

The line lives in entry.txt beside this file so it can be read
without opening the code: the text an empty mug would send at
3:00 PM. This runner refuses anything that is not one clean line
within the 160-character gate, copies the accepted line into the
output folder, and reads the copy back byte for byte before
reporting.
"""

import os
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_FILE = HERE / "entry.txt"
OUTPUT_FOLDER = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_FOLDER / "entry.txt"
CHARACTER_LIMIT = 160
MIN_WORDS = 5
REQUIRED = ("3:00 PM", "empty", "Refill me")


def load_line():
    raw = SOURCE_FILE.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if raw.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt ends with a newline")
    if b"\t" in raw:
        raise SystemExit("entry.txt contains a tab character")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise SystemExit(f"entry.txt is not valid UTF-8: {error}")


def gate_problems(line):
    found = []
    if "\n" in line or "\r" in line:
        found.append("the entry spans more than one line")
    if line != line.strip() or not line.strip():
        found.append("the entry has stray outer whitespace")
    if "  " in line:
        found.append("the entry contains a double space")
    if any(unicodedata.category(ch) == "Cc" for ch in line):
        found.append("the entry contains a control character")
    if line.startswith(('"', "'")) and line.endswith(('"', "'")):
        found.append("the entry is wrapped in quotation marks")
    if any(ch in line for ch in "“”‘’"):
        found.append("the entry uses curly quotation marks")
    if "{" in line or "}" in line or "TODO" in line:
        found.append("the entry still contains a placeholder")
    if not line.endswith((".", "!", "?")):
        found.append("the entry lacks closing punctuation")
    if len(line) > CHARACTER_LIMIT:
        found.append(f"the entry is {len(line)} chars, over {CHARACTER_LIMIT}")
    words = line.split()
    if len(words) < MIN_WORDS:
        found.append(f"the entry has fewer than {MIN_WORDS} words")
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])):
        found.append("the entry repeats one word three times running")
    for needle in REQUIRED:
        if needle not in line:
            found.append(f"the entry is missing {needle!r}")
    return found


def publish(line):
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(line, encoding="utf-8")
    if OUTPUT_FILE.read_bytes() != SOURCE_FILE.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return OUTPUT_FILE


def main():
    line = load_line()
    problems = gate_problems(line)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    destination = publish(line)
    print(f"emptymug line accepted: {len(line)} characters, "
          f"{len(line.split())} words -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
