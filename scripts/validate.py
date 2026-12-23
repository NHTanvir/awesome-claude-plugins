"""Validate entries/*.toml without network access. Exit 1 and print each problem if any fail.

Usage: python scripts/validate.py                    (every entry)
       python scripts/validate.py entries/a.toml     (only these files, duplicates against all)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from common import (
    COMPONENTS,
    KINDS,
    MARKETPLACE_CATEGORY,
    OPTIONAL,
    REQUIRED,
    RESERVED_MARKETPLACES,
    ROOT,
    SLUG,
    github_repo,
    host_of,
    load_blocked,
    load_categories,
    normalize_url,
    parse_install,
    read_entry,
    slugify,
)

MAX_BLURB = 140
STRINGS = ("name", "repo", "kind", "category", "blurb")
LISTS = ("install", "components")
SALES_WORDS = re.compile(
    r"#\s?1\b|\b(best|ultimate|leading|world[- ]class|revolutionary|game[- ]chang\w+|"
    r"cutting[- ]edge|blazing\w*|must[- ]have|unrivall?ed)\b",
    re.IGNORECASE,
)


def _check_types(label: str, fields: dict[str, Any]) -> list[str]:
    problems = []
    for key in STRINGS:
        if not isinstance(fields[key], str) or not fields[key].strip():
            problems.append(f"{label}: '{key}' must be a non-empty string")
    for key in LISTS:
        value = fields[key]
        if not isinstance(value, list) or not value or not all(isinstance(v, str) for v in value):
            problems.append(f"{label}: '{key}' must be a non-empty list of strings")
    if not isinstance(fields.get("path", "."), str):
        problems.append(f"{label}: 'path' must be a string")
    if not isinstance(fields.get("maintainer", False), bool):
        problems.append(f"{label}: 'maintainer' must be true or false")
    return problems


def _check_repo(label: str, url: str, blocked: set[str]) -> list[str]:
    host = host_of(url)
    if host in blocked or any(host.endswith(f".{domain}") for domain in blocked):
        return [f"{label}: '{host}' is a shortener or directory host; link the GitHub repository"]
    if github_repo(url) is None:
        return [
            f"{label}: 'repo' must be a GitHub repository root "
            "(https://github.com/owner/name); use 'path' for a folder inside it"
        ]
    return []


def _check_path(label: str, kind: str, path: str) -> list[str]:
    if kind == "marketplace":
        return [f"{label}: a marketplace has no 'path'; its file is .claude-plugin/ in the root"]
    parts = path.split("/")
    if path != "." and ("\\" in path or any(part in ("", ".", "..") for part in parts)):
        return [f"{label}: 'path' must be '.' or a relative folder such as 'plugins/deploy-tools'"]
    return []


def _check_install(label: str, fields: dict[str, Any]) -> list[str]:
    kind = fields["kind"]
    install = parse_install(fields["install"], kind)
    if install is None:
        lines = 'install = ["claude plugin marketplace add <owner>/<repo>"'
        lines += ', "claude plugin install <plugin>@<marketplace>"]' if kind == "plugin" else "]"
        return [f"{label}: the install lines for a {kind} must be exactly {lines}"]
    owner = install.source.split("/")[0].lower()
    if install.marketplace.lower() in RESERVED_MARKETPLACES and owner != "anthropics":
        return [
            f"{label}: Claude Code accepts the marketplace name '{install.marketplace}' only "
            "from github.com/anthropics"
        ]
    repo = github_repo(fields["repo"])
    if kind == "marketplace" and repo and install.source.lower() != repo.lower():
        return [f"{label}: the install line adds {install.source}, but 'repo' is {repo}"]
    return []


def _check_components(label: str, components: list[str]) -> list[str]:
    unknown = [c for c in components if c not in COMPONENTS]
    if unknown:
        return [f"{label}: unknown component(s) {', '.join(unknown)}; use {', '.join(COMPONENTS)}"]
    if len(set(components)) != len(components):
        return [f"{label}: 'components' lists the same id twice"]
    return []


def _check_category(label: str, kind: str, category: str, categories: set[str]) -> list[str]:
    if category not in categories:
        return [f"{label}: category must be one of {', '.join(sorted(categories))}"]
    if (kind == "marketplace") != (category == MARKETPLACE_CATEGORY):
        return [
            f"{label}: category '{MARKETPLACE_CATEGORY}' and kind 'marketplace' go together; "
            "a plugin uses one of the other categories"
        ]
    return []


def _check_blurb(label: str, blurb: str, name: str) -> list[str]:
    problems = []
    if re.match(rf"{re.escape(name)}(?=[\s.,!?:-])", blurb, re.IGNORECASE):
        problems.append(f"{label}: blurb must not start with the name '{name}'")
    if not re.match(r"^[A-Z0-9]", blurb) or not blurb.endswith("."):
        problems.append(f"{label}: blurb must start with a capital letter and end with a period")
    if len(blurb) > MAX_BLURB:
        problems.append(f"{label}: blurb is {len(blurb)} characters; the limit is {MAX_BLURB}")
    if "://" in blurb or "](" in blurb or "`" in blurb:
        problems.append(f"{label}: blurb must be plain text without links or code")
    sales = SALES_WORDS.search(blurb)
    if sales:
        problems.append(f"{label}: blurb must say what it does; remove '{sales.group(0)}'")
    return problems


def check_entry(entry: dict[str, Any], categories: set[str], blocked: set[str]) -> list[str]:
    label = f"entries/{entry['slug']}.toml"
    fields = {k: v for k, v in entry.items() if k != "slug"}
    problems = [f"{label}: missing required field '{key}'" for key in REQUIRED if key not in fields]
    unknown = set(fields) - set(REQUIRED) - set(OPTIONAL)
    if unknown:
        problems.append(f"{label}: unknown field(s) {', '.join(sorted(unknown))}")
    if problems:
        return problems
    problems = _check_types(label, fields)
    if problems:
        return problems
    if fields["kind"] not in KINDS:
        return [f"{label}: kind must be one of {', '.join(KINDS)}"]
    if not SLUG.fullmatch(entry["slug"]):
        problems.append(f"{label}: file name must use lowercase letters, digits and hyphens")
    elif entry["slug"] != slugify(fields["name"]):
        problems.append(
            f"{label}: file name must match the name; rename it to "
            f"entries/{slugify(fields['name'])}.toml"
        )
    problems += _check_repo(label, fields["repo"], blocked)
    if "path" in fields:
        problems += _check_path(label, fields["kind"], fields["path"])
    problems += _check_install(label, fields)
    problems += _check_components(label, fields["components"])
    problems += _check_category(label, fields["kind"], fields["category"], categories)
    problems += _check_blurb(label, fields["blurb"], fields["name"])
    return problems


def validate(root: Path = ROOT, only: set[str] | None = None) -> list[str]:
    """Check every entry, or only the slugs in `only` (duplicates are checked against all)."""
    categories = {str(c["id"]) for c in load_categories(root)}
    blocked = load_blocked(root)
    problems: list[str] = []
    seen: dict[str, str] = {}
    for path in sorted((root / "entries").glob("*.toml")):
        selected = only is None or path.stem in only
        entry, error = read_entry(path)
        if entry is None:
            if selected:
                problems.append(str(error))
            continue
        if selected:
            problems += check_entry(entry, categories, blocked)
        if not isinstance(entry.get("repo"), str):
            continue
        key = normalize_url(entry["repo"])
        other = seen.setdefault(key, path.stem)
        if other != path.stem and (selected or other in (only or ())):
            culprit, first = (path.stem, other) if selected else (other, path.stem)
            problems.append(
                f"entries/{culprit}.toml: {key} is already in entries/{first}.toml; one entry per "
                "repo, so edit that file or list the repo as kind = 'marketplace'"
            )
    return problems


def main(argv: list[str], root: Path = ROOT) -> int:
    missing = [arg for arg in argv if not (root / "entries" / f"{Path(arg).stem}.toml").exists()]
    if missing:
        print("\n".join(f"{arg}: file not found" for arg in missing))
        return 1
    only = {Path(arg).stem for arg in argv} if argv else None
    problems = validate(root, only)
    for problem in problems:
        print(problem)
    checked = len(only) if only is not None else len(list((root / "entries").glob("*.toml")))
    print(f"{checked} entries checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
