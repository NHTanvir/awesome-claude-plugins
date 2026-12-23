from __future__ import annotations

import json
import shutil
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parent.parent
ADD = "claude plugin marketplace add example/deploy-tools"
INSTALL = "claude plugin install deploy-tools@example-tools"

PLUGIN: dict[str, object] = {
    "name": "Deploy Tools",
    "repo": "https://github.com/example/deploy-tools",
    "kind": "plugin",
    "install": [ADD, INSTALL],
    "components": ["skills", "hooks", "mcp"],
    "category": "services",
    "blurb": "Deployment commands, a review agent and a status hook.",
    "maintainer": False,
}
MARKET: dict[str, object] = {
    "name": "Example Market",
    "repo": "https://github.com/example/market",
    "kind": "marketplace",
    "install": ["claude plugin marketplace add example/market"],
    "components": ["skills"],
    "category": "marketplaces",
    "blurb": "Two small plugins for testing.",
}
META = {"archived": False, "pushed_at": "2026-12-01T00:00:00Z", "license": {"spdx_id": "MIT"}}


def plugin(**overrides: object) -> dict[str, object]:
    return {**PLUGIN, **overrides}


def market(**overrides: object) -> dict[str, object]:
    return {**MARKET, **overrides}


def _value(value: object) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, list):
        return "[" + ", ".join(_value(v) for v in value) + "]"
    return json.dumps(value)


def write_entry(repo: Path, slug: str, data: dict[str, object]) -> Path:
    path = repo / "entries" / f"{slug}.toml"
    path.write_text("".join(f"{k} = {_value(v)}\n" for k, v in data.items()), encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "data", tmp_path / "data", ignore=shutil.ignore_patterns("health.json"))
    (tmp_path / "entries").mkdir()
    write_entry(tmp_path, "deploy-tools", PLUGIN)
    write_entry(tmp_path, "example-market", MARKET)
    return tmp_path


class FakeGitHub:
    """Answers repo, tree and raw URLs from {"owner/name": {"path": content}} per revision."""

    def __init__(self) -> None:
        self.meta: dict[str, dict[str, object]] = {}
        self.files: dict[tuple[str, str], dict[str, str]] = {}
        self.status: dict[str, int] = {}
        self.calls: list[str] = []

    def add(self, name: str, files: dict[str, object], rev: str = "HEAD", **meta: object) -> None:
        self.meta[name] = {**META, "full_name": name, **meta}
        self.files[(name, rev)] = {
            path: content if isinstance(content, str) else json.dumps(content)
            for path, content in files.items()
        }

    def __call__(self, url: str) -> tuple[int, str]:
        self.calls.append(url)
        for part, status in self.status.items():
            if part in url:
                return status, ""
        if url.startswith("https://raw.githubusercontent.com/"):
            owner, name, rev, path = unquote(url).split("/", 6)[3:]
            body = self.files.get((f"{owner}/{name}", rev), {}).get(path)
            return (200, body) if body is not None else (404, "")
        rest = unquote(url).removeprefix("https://api.github.com/repos/")
        name, _, tree = rest.partition("/git/trees/")
        if name not in self.meta:
            return 404, ""
        if not tree:
            return 200, json.dumps(self.meta[name])
        rev, _, folder = tree.removesuffix("?recursive=1").partition(":")
        prefix = f"{folder}/" if folder else ""
        paths = [p for p in self.files.get((name, rev), {}) if p.startswith(prefix)]
        nodes = [{"path": p.removeprefix(prefix), "type": "blob"} for p in paths]
        return 200, json.dumps({"tree": nodes, "truncated": False})


def marketplace_file(source: object = "./", **extra: object) -> dict[str, object]:
    listing = {"name": "deploy-tools", "source": source, **extra}
    return {"name": "example-tools", "owner": {"name": "Example"}, "plugins": [listing]}


@pytest.fixture
def github() -> FakeGitHub:
    fake = FakeGitHub()
    fake.add(
        "example/deploy-tools",
        {
            ".claude-plugin/plugin.json": {"name": "deploy-tools"},
            ".claude-plugin/marketplace.json": marketplace_file(),
            "skills/deploy/SKILL.md": "# Deploy",
            "hooks/hooks.json": {"hooks": {"PostToolUse": []}},
            ".mcp.json": {"mcpServers": {"deploy": {"command": "node"}}},
        },
    )
    fake.add(
        "example/market",
        {
            ".claude-plugin/marketplace.json": {
                "name": "example-market",
                "owner": {"name": "Example"},
                "plugins": [{"name": "notes", "source": "./plugins/notes"}],
            },
            "plugins/notes/skills/notes/SKILL.md": "# Notes",
        },
    )
    return fake
