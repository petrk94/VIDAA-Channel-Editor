"""Refresh or check the README's UI translation coverage table."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ROOT / "web" / "locales"
START = "<!-- translations:start -->"
END = "<!-- translations:end -->"


def load(name):
    return json.loads((LOCALES / name).read_text(encoding="utf-8"))


def coverage_table():
    reference = load("en.json")
    total = len(reference)
    if not total:
        raise ValueError("English reference is empty")
    lines = [
        "| Language | UI strings | Coverage |",
        "| :--- | ---: | :--- |",
    ]
    for locale in load("index.json"):
        code = locale["code"]
        name = locale["name"].replace("|", r"\|")
        dictionary = load(f"{code}.json")
        count = sum(
            isinstance(dictionary.get(key), str) and bool(dictionary[key].strip())
            for key in reference
        )
        percent = count * 100 // total
        blocks = count * 10 // total
        bar = "█" * blocks + "░" * (10 - blocks)
        lines.append(f"| {name} (`{code}`) | {count} / {total} | `{bar}` {percent}% |")
    return "\n".join(lines)


def refreshed_readme(text):
    before, rest = text.split(START, 1)
    _, after = rest.split(END, 1)
    return before + START + "\n" + coverage_table() + "\n" + END + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "README.md"
    current = path.read_text(encoding="utf-8")
    updated = refreshed_readme(current)
    if args.check:
        if current != updated:
            parser.exit(1, "Translation coverage is stale; run python3 scripts/translation_status.py\n")
    else:
        path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
