#!/usr/bin/env python3
"""Repository checks for the RocketQ agent skill.

Run from the repository root:

    python3 scripts/check-repo.py                  # all checks
    python3 scripts/check-repo.py --release 1.1.0  # also require a CHANGELOG entry for the version

Checks:
  1. Every JSON file parses.
  2. Manifest versions agree, and the CHANGELOG has a heading for that version.
  3. No secret-looking values and no forbidden terms in tracked files (AGENTS.md hard rules).
  4. Relative Markdown links and `references/...` paths resolve.
  5. SKILL.md has a name matching its folder and a description.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()

JSON_FILES = [
    "evals/evals.json",
    "package.json",
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
]

# Fake values that evals and docs are allowed to use.
ALLOWED_KEY_VALUES = {"EXAMPLEKEY", "NOTAPUBLICKEY", "EXAMPLETOKEN"}

SECRET_PATTERNS = [
    (re.compile(r"\brq_(?:pub|sec|mcp|live|test)_([A-Za-z0-9]{4,})"), "RocketQ key or token"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "cloud access key id"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "chat token"),
    (re.compile(r"\bsk_(?:live|test)_[A-Za-z0-9]{10,}"), "payment key"),
    (re.compile(r"(?i)\bauthorization:\s*bearer\s+[A-Za-z0-9._-]{16,}"), "bearer token"),
]

# Terms that must not appear (AGENTS.md hard rules 3 and 4). Written with character
# classes so this file does not trip its own scan.
FORBIDDEN_TERMS = [
    re.compile(r"(?i)\bad[m]in\b"),
    re.compile(r"(?i)cloudfl[a]re|vercel|supab[a]se|netlify|heroku|amazon[a]ws|\bAW[S]\b|fly\.io"),
    re.compile(r"(?i)res[e]nd\.com|sendgr[i]d|mailg[u]n|postm[a]rkapp"),
]

SCAN_SKIP = {"LICENSE"}
SCAN_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".txt", ".py"}

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def tracked_files() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
    ).stdout.decode()
    files = []
    for name in filter(None, out.split("\0")):
        path = ROOT / name
        if path.is_symlink() or not path.is_file():
            continue
        files.append(path)
    return files


def check_json() -> None:
    for name in JSON_FILES:
        try:
            json.loads((ROOT / name).read_text())
        except (OSError, ValueError) as error:
            fail(f"{name}: invalid JSON ({error})")


def manifest_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    for name in ["plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"]:
        versions[name] = json.loads((ROOT / name).read_text()).get("version", "")
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    versions[".claude-plugin/marketplace.json"] = market.get("version", "")
    versions[".claude-plugin/marketplace.json (plugins[0])"] = market["plugins"][0].get("version", "")
    match = re.search(r'^version:\s*"([^"]+)"', (ROOT / "agents/openai.yaml").read_text(), re.M)
    versions["agents/openai.yaml"] = match.group(1) if match else ""
    return versions


def check_versions(release: str | None) -> None:
    versions = manifest_versions()
    distinct = set(versions.values())
    if len(distinct) != 1 or "" in distinct:
        fail("manifest versions differ: " + ", ".join(f"{k}={v!r}" for k, v in versions.items()))
        return
    current = distinct.pop()
    changelog = (ROOT / "CHANGELOG.md").read_text()
    headings = set(re.findall(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M))
    if current not in headings:
        fail(f"CHANGELOG.md has no '## [{current}]' heading for the manifest version")
    if release and release not in headings:
        fail(f"CHANGELOG.md has no '## [{release}]' heading; update it before releasing")


def check_content() -> None:
    for path in tracked_files():
        if path == SELF or path.name in SCAN_SKIP or path.suffix not in SCAN_SUFFIXES:
            continue
        rel = path.relative_to(ROOT)
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            for pattern, label in SECRET_PATTERNS:
                for match in pattern.finditer(line):
                    value = match.group(1) if match.groups() else None
                    if value in ALLOWED_KEY_VALUES:
                        continue
                    fail(f"{rel}:{number}: looks like a {label}")
            for pattern in FORBIDDEN_TERMS:
                if pattern.search(line):
                    fail(f"{rel}:{number}: forbidden term (see AGENTS.md hard rules)")


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
REFERENCE_PATH = re.compile(r"`((?:skills/rocketq/)?references/[A-Za-z0-9_.-]+\.md)`")
REFERENCE_NAME = re.compile(r"`(signup-form-[a-z]+\.md)`")


def check_links() -> None:
    skill_dir = ROOT / "skills/rocketq"
    for path in tracked_files():
        if path.suffix != ".md":
            continue
        rel = path.relative_to(ROOT)
        text = path.read_text()
        for target in LINK.findall(text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            target = target.split("#", 1)[0]
            if target and not (path.parent / target).exists():
                fail(f"{rel}: broken link {target}")
        if path.name == "CHANGELOG.md":
            continue  # History mentions files that no longer exist.
        for target in REFERENCE_PATH.findall(text):
            candidates = [ROOT / target, skill_dir / target]
            if not any(c.exists() for c in candidates):
                fail(f"{rel}: missing reference file {target}")
        if path.parent == skill_dir / "references" or path.parent == skill_dir:
            for target in REFERENCE_NAME.findall(text):
                if not (skill_dir / "references" / target).exists():
                    fail(f"{rel}: missing reference file {target}")


def check_skill() -> None:
    text = (ROOT / "skills/rocketq/SKILL.md").read_text()
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        fail("skills/rocketq/SKILL.md: missing frontmatter")
        return
    front = match.group(1)
    if not re.search(r"^name:\s*rocketq\s*$", front, re.M):
        fail("skills/rocketq/SKILL.md: name must be 'rocketq' and match its folder")
    if not re.search(r"^description:\s*\S", front, re.M):
        fail("skills/rocketq/SKILL.md: missing description")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--release", help="version about to be released")
    args = parser.parse_args()

    check_json()
    check_versions(args.release)
    check_content()
    check_links()
    check_skill()

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) found")
        return 1
    print("All checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
