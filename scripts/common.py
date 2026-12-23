"""Shared loading and parsing helpers for validate.py, pr_check.py, render.py and health.py."""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
KINDS = ("plugin", "marketplace")
MARKETPLACE_CATEGORY = "marketplaces"
CODE_COMPONENTS = ("hooks", "mods", "mcp", "lsp", "monitors", "bin")
COMPONENTS = (
    "skills",
    "commands",
    "agents",
    *CODE_COMPONENTS,
    "mcp-hosted",
    "output-styles",
    "themes",
    "workflows",
)
REQUIRED = ("name", "repo", "kind", "install", "components", "category", "blurb")
OPTIONAL = ("path", "maintainer")
GENERATED = ("README.md", "plugins.json", "data/health.json")
GENERATED_DIRS = ("docs/",)
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
GITHUB_REPO = re.compile(r"^https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9_.-]+)$")
ADD_LINE = re.compile(r"^claude plugin marketplace add ([A-Za-z0-9-]+/[A-Za-z0-9_.-]+)$")
INSTALL_LINE = re.compile(
    r"^claude plugin install ([A-Za-z0-9][A-Za-z0-9._-]*)@([A-Za-z0-9][A-Za-z0-9._-]*)$"
)
# Names Claude Code accepts only from github.com/anthropics (marketplace reference, 2026-12-23).
RESERVED_MARKETPLACES = frozenset(
    {
        "agent-skills",
        "anthropic-agent-skills",
        "anthropic-marketplace",
        "anthropic-plugin-directory",
        "anthropic-plugins",
        "claude-code-marketplace",
        "claude-code-plugins",
        "claude-community",
        "claude-for-financial-services",
        "claude-for-legal",
        "claude-plugin-directory",
        "claude-plugins-community",
        "claude-plugins-official",
        "claude-tag-plugins",
        "financial-services-plugins",
        "first-party-plugins",
        "healthcare",
        "knowledge-work-plugins",
        "life-sciences",
    }
)


@dataclass(frozen=True)
class Install:
    """The marketplace repo to add and, for a plugin, the plugin@marketplace id."""

    source: str
    plugin: str = ""
    marketplace: str = ""


def parse_install(lines: list[str], kind: str) -> Install | None:
    """The parsed install commands, or None when a line is not one of the documented forms."""
    add = ADD_LINE.fullmatch(lines[0]) if lines else None
    if add is None or len(lines) != (2 if kind == "plugin" else 1):
        return None
    if kind == "marketplace":
        return Install(add.group(1))
    install = INSTALL_LINE.fullmatch(lines[1])
    return Install(add.group(1), install.group(1), install.group(2)) if install else None


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def normalize_url(url: str) -> str:
    """Key used to spot duplicates: no scheme, www, query, fragment, trailing slash or .git."""
    parsed = urlparse(url.strip())
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/").removesuffix(".git").rstrip("/")
    return f"{host}{path}".lower()


def host_of(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def github_repo(url: str) -> str | None:
    match = GITHUB_REPO.fullmatch(url)
    if match is None or match.group(2).endswith(".git"):
        return None
    return f"{match.group(1)}/{match.group(2)}"


def is_generated(path: str) -> bool:
    return path in GENERATED or path.startswith(GENERATED_DIRS)


def plugin_path(entry: dict[str, Any]) -> str:
    """The plugin root inside its repo; "" is the repo root."""
    path = str(entry.get("path", ".")).strip("/")
    return "" if path == "." else path


def read_entry(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return None, f"{path.name}: not valid TOML ({exc})"
    except UnicodeDecodeError:
        return None, f"{path.name}: not UTF-8 text"
    return {**data, "slug": path.stem}, None


def load_entries(root: Path = ROOT) -> list[dict[str, Any]]:
    entries = []
    for path in sorted((root / "entries").glob("*.toml")):
        entry, error = read_entry(path)
        if entry is None:
            raise ValueError(error)
        entries.append(entry)
    return entries


def load_categories(root: Path = ROOT) -> list[dict[str, Any]]:
    data = tomllib.loads((root / "data" / "categories.toml").read_text(encoding="utf-8"))
    return list(data["category"])


def load_blocked(root: Path = ROOT) -> set[str]:
    lines = (root / "data" / "blocked_domains.txt").read_text(encoding="utf-8").splitlines()
    return {line.strip().lower() for line in lines if line.strip() and not line.startswith("#")}


def load_health(root: Path = ROOT) -> dict[str, Any]:
    path = root / "data" / "health.json"
    if not path.exists():
        return {"checked": None, "entries": {}}
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data
