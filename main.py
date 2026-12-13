#!/usr/bin/env python3
"""One-line Yelp review written by a video game character rating the player.

Writes a single UTF-8 line (1-199 characters) to entry.txt inside the
output directory named by MAKEFUN_OUTPUT_DIR, or /output by default.
"""

import os
import sys
from pathlib import Path

# The review: two stars, because the hoarding hurt, but the checkpoint
# loyalty counts for something.
STARS = "★★☆☆☆"
REVIEW_BODY = (
    "Hoarded 99 potions for 'later,' then died with a full inventory. "
    "Later never came. I did, repeatedly, at the checkpoint."
)

MIN_CHARS = 1
MAX_CHARS = 199


def build_entry() -> str:
    """Assemble the single-line review from its parts."""
    entry = f"{STARS} {REVIEW_BODY}".strip()
    # Collapse any accidental runs of whitespace so the line stays tidy.
    entry = " ".join(entry.split())
    return entry


def validate(entry: str) -> list[str]:
    """Return a list of validation problems; empty means the entry is valid."""
    problems: list[str] = []
    if not (MIN_CHARS <= len(entry) <= MAX_CHARS):
        problems.append(
            f"length {len(entry)} outside {MIN_CHARS}-{MAX_CHARS} characters"
        )
    if "\n" in entry or "\r" in entry:
        problems.append("entry must be a single line")
    if entry != entry.strip():
        problems.append("entry must not have leading/trailing whitespace")
    # Yelp-style reviews open with a star rating.
    star_count = sum(1 for ch in entry[:5] if ch in "★☆")
    if star_count != 5:
        problems.append("entry must open with a five-symbol star rating")
    if "★" not in entry[:5]:
        problems.append("rating must award at least one filled star")
    try:
        entry.encode("utf-8")
    except UnicodeEncodeError as exc:  # pragma: no cover - defensive
        problems.append(f"entry is not encodable as UTF-8: {exc}")
    return problems


def output_path() -> Path:
    """Resolve where entry.txt should be written."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    directory = Path(base) if base else Path("/output")
    return directory / "entry.txt"


def write_entry(entry: str, destination: Path) -> None:
    """Write the entry as UTF-8, creating the output directory if needed."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    # No trailing newline: exactly one line, exactly the review.
    destination.write_text(entry, encoding="utf-8")


def verify() -> int:
    """Self-checks: rebuild the entry and assert every gate rule holds."""
    checks: list[tuple[str, bool]] = []
    entry = build_entry()
    checks.append(("entry is deterministic", entry == build_entry()))
    checks.append(("validation passes", validate(entry) == []))
    checks.append(("within 1-199 chars", 1 <= len(entry) <= 199))
    checks.append(("single line", "\n" not in entry and "\r" not in entry))
    checks.append(("opens with star rating", entry[:2] == "★★"))
    checks.append(("mentions the potions", "99 potions" in entry))
    checks.append(("utf-8 round-trip", entry.encode("utf-8").decode("utf-8") == entry))
    # Writing to a scratch location must reproduce the entry byte-for-byte.
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "nested" / "entry.txt"
        write_entry(entry, scratch)
        checks.append(
            ("write/read byte-identical", scratch.read_bytes() == entry.encode("utf-8"))
        )
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"{'ok' if ok else 'FAIL'}: {name}")
    if failed:
        print(f"FAIL ({len(failed)} check(s) failed)")
        return 1
    print(f"PASS ({len(checks)} checks, {len(entry)} chars)")
    return 0


def main(argv: list[str]) -> int:
    if "--verify" in argv:
        return verify()
    entry = build_entry()
    problems = validate(entry)
    if problems:
        for problem in problems:
            print(f"error: {problem}", file=sys.stderr)
        return 1
    destination = output_path()
    write_entry(entry, destination)
    # Read back and confirm the bytes on disk match what we intended.
    written = destination.read_text(encoding="utf-8")
    if written != entry:
        print("error: written entry does not match intended entry", file=sys.stderr)
        return 1
    print(f"wrote {len(entry)} chars to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
