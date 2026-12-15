"""Prepare or verify a coordinated SDK version. No network or publishing."""

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Each pattern selects only the package's own version, never a dependency.
FIELDS = {
    "go/version.go": r'^const Version = "([^"]+)"$',
    "python/src/webscrape_ai/_version.py": r'^__version__ = "([^"]+)"$',
    "node/package.json": r'^  "version": "([^"]+)",$',
    "node/src/version.ts": r'^export const VERSION = "([^"]+)";$',
    "rust/Cargo.toml": r'^\[package\]\nname = "webscrape-ai"\nversion = "([^"]+)"$',
    "rust/Cargo.lock": r'^name = "webscrape-ai"\nversion = "([^"]+)"$',
    "java/pom.xml": r"^  <version>([^<]+)</version>$",
    "java/README.md": r"(?:<version>|ai.webscrape:webscrape-sdk:)([0-9.]+)",
    "rust/README.md": r'^webscrape-ai = (?:\{ version = )?"([0-9.]+)"',
}


def parse(value):
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", value):
        raise ValueError(f"Expected a stable X.Y.Z version, got {value!r}")
    parts = tuple(map(int, value.split(".")))
    if parts[0] >= 2:
        raise ValueError("Update the Go module path before publishing v2 or higher")
    return parts


def check_or_prepare(root, target=None):
    current = (root / "VERSION").read_text().strip()
    old = parse(current)
    if target is None:
        target = current
    elif parse(target) <= old:
        raise ValueError(f"Version must increase from {current}")

    changes = {}
    for name, pattern in FIELDS.items():
        path = root / name
        text = path.read_text()
        before, after = current, target
        if name == "rust/README.md":
            before, after = (value.rsplit(".", 1)[0] for value in (current, target))

        def replace(match, before=before, after=after, name=name):
            if match[1] != before:
                raise ValueError(f"{name} has {match[1]!r}, expected {before!r}")
            return match[0].replace(before, after, 1)

        updated, count = re.subn(pattern, replace, text, flags=re.MULTILINE)
        if count != (2 if name.endswith("README.md") else 1):
            raise ValueError(f"Review the version fields in {name}")
        if updated != text:
            changes[path] = updated

    # Check every field before writing any file.
    if target != current:
        changes[root / "VERSION"] = target + "\n"
        for path, text in changes.items():
            path.write_text(text)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--prepare", metavar="X.Y.Z")
    group.add_argument("--after", metavar="PREVIOUS")
    group.add_argument("--tag", nargs=2, metavar=("LANGUAGE", "TAG"))
    args = parser.parse_args()
    try:
        version = check_or_prepare(ROOT, args.prepare)
        if args.after is not None and parse(version) <= parse(args.after):
            raise ValueError(f"Expected a version higher than {args.after}")
        if args.tag:
            language, tag = args.tag
            if language not in {"python", "node", "rust", "java", "go"}:
                raise ValueError(f"Unknown SDK {language}")
            prefix = "sdk/go/v" if language == "go" else language + "-v"
            if tag != prefix + version:
                raise ValueError(f"Expected tag {prefix}{version}, got {tag!r}")
        print(version)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
