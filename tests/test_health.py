from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from conftest import FakeGitHub, market, marketplace_file, plugin
from health import RateLimitedError, check_entry, main, resolve_source

TODAY = date(2026, 12, 23)
MANIFEST = ".claude-plugin/plugin.json"
MARKET_FILE = ".claude-plugin/marketplace.json"


def check(github: FakeGitHub, **overrides: object) -> dict[str, Any]:
    return check_entry({"slug": "deploy-tools", **plugin(**overrides)}, github, TODAY)


def files(github: FakeGitHub, rev: str = "HEAD") -> dict[str, str]:
    return github.files[("example/deploy-tools", rev)]


def test_healthy_plugin(github: FakeGitHub) -> None:
    assert check(github) == {
        "license": "MIT",
        "pushed_at": "2026-12-01T00:00:00Z",
        "components": ["skills", "hooks", "mcp"],
        "runs_code": True,
        "state": "ok",
    }


def test_missing_manifest_marked_broken(github: FakeGitHub) -> None:
    del files(github)[MANIFEST]
    result = check(github)
    assert result["state"] == "broken"
    assert result["note"] == "no .claude-plugin/plugin.json in example/deploy-tools"


def test_manifest_must_parse_and_have_a_name(github: FakeGitHub) -> None:
    files(github)[MANIFEST] = "{"
    assert "is not valid JSON" in check(github)["note"]
    files(github)[MANIFEST] = "{}"
    assert check(github)["note"] == ".claude-plugin/plugin.json has no name"


def test_marketplace_name_mismatch_marked_broken(github: FakeGitHub) -> None:
    files(github)[MARKET_FILE] = json.dumps({**marketplace_file(), "name": "other"})
    result = check(github)
    assert result["state"] == "broken"
    assert "names its marketplace 'other', the install line says 'example-tools'" in result["note"]


def test_plugin_missing_from_marketplace_is_broken(github: FakeGitHub) -> None:
    data = marketplace_file()
    data["plugins"] = [{"name": "something-else", "source": "./"}]
    files(github)[MARKET_FILE] = json.dumps(data)
    assert "has no plugin 'deploy-tools'" in check(github)["note"]


def test_marketplace_that_installs_another_repo_is_broken(github: FakeGitHub) -> None:
    source = {"source": "github", "repo": "someone/else"}
    files(github)[MARKET_FILE] = json.dumps(marketplace_file(source))
    github.add("someone/else", {})
    assert (
        check(github)["note"]
        == "'deploy-tools' installs from someone/else, the entry says example/deploy-tools"
    )


def test_marketplace_in_another_repo_and_pinned_branch(github: FakeGitHub) -> None:
    source = {"source": "url", "url": "https://github.com/example/deploy-tools.git", "ref": "dist"}
    github.add("example/catalog", {MARKET_FILE: marketplace_file(source)})
    lines = [
        "claude plugin marketplace add example/catalog",
        "claude plugin install deploy-tools@example-tools",
    ]
    assert check(github, install=lines)["note"].startswith("no .claude-plugin/plugin.json")
    pinned = {MANIFEST: '{"name": "deploy-tools"}', "bin/deploy": "#!/bin/sh"}
    github.files[("example/deploy-tools", "dist")] = pinned
    result = check(github, install=lines, components=["bin"])
    assert result["state"] == "ok" and result["components"] == ["bin"]


@pytest.mark.parametrize(
    ("path", "content", "component"),
    [
        ("hooks/hooks.json", '{"hooks": {"Stop": []}}', "hooks"),
        ("hooks/hooks.json", '{"modules": ["./register.js"]}', "mods"),
        (".mcp.json", '{"mcpServers": {"x": {"command": "node"}}}', "mcp"),
        (".mcp.json", '{"x": {"command": "node"}}', "mcp"),
        (".mcp.json", "not json", "mcp"),
        (".lsp.json", "{}", "lsp"),
        ("monitors/monitors.json", "[]", "monitors"),
        ("bin/deploy", "", "bin"),
    ],
)
def test_hooks_or_mcp_sets_runs_code(
    github: FakeGitHub, path: str, content: str, component: str
) -> None:
    kept = {k: v for k, v in files(github).items() if k in (MANIFEST, MARKET_FILE)}
    github.files[("example/deploy-tools", "HEAD")] = {**kept, path: content}
    result = check(github, components=[component])
    assert result["components"] == [component] and result["runs_code"] is True


@pytest.mark.parametrize(
    ("manifest", "component"),
    [
        ({"mcpServers": {"api": {"command": "node"}}}, "mcp"),
        ({"mcpServers": "./bundle.mcpb"}, "mcp"),
        ({"mcpServers": {"api": {"url": "https://x.example", "headersHelper": "./h.sh"}}}, "mcp"),
        ({"hooks": {"Stop": [{"hooks": []}]}}, "hooks"),
        ({"hooks": "./config/more.json"}, "hooks"),
        ({"experimental": {"monitors": [{"name": "x"}]}}, "monitors"),
        ({"lspServers": "./lsp.json"}, "lsp"),
    ],
)
def test_code_declared_in_the_manifest_is_found(
    github: FakeGitHub, manifest: dict[str, object], component: str
) -> None:
    github.files[("example/deploy-tools", "HEAD")] = {
        MANIFEST: json.dumps({"name": "deploy-tools", **manifest}),
        MARKET_FILE: json.dumps(marketplace_file()),
        "config/more.json": '{"hooks": {"Stop": []}}',
    }
    result = check(github, components=[component])
    assert result["components"] == [component] and result["runs_code"] is True


def test_text_only_plugin_does_not_run_code(github: FakeGitHub) -> None:
    kept = {k: v for k, v in files(github).items() if k in (MANIFEST, MARKET_FILE)}
    text = {
        "skills/deploy/SKILL.md": "",
        "commands/status.md": "",
        "agents/reviewer.md": "",
        "output-styles/terse.md": "",
        "hooks/hooks.json": '{"hooks": {}}',
        "scripts/build.sh": "",
    }
    github.files[("example/deploy-tools", "HEAD")] = {**kept, **text}
    result = check(github, components=["skills"])
    assert result["components"] == ["skills", "commands", "agents", "output-styles"]
    assert result["runs_code"] is False and result["declared"] == ["skills"]


def test_hosted_mcp_server_does_not_run_code(github: FakeGitHub) -> None:
    server = {"type": "http", "url": "https://mcp.example.com/mcp"}
    github.files[("example/deploy-tools", "HEAD")] = {
        MANIFEST: json.dumps({"name": "deploy-tools", "mcpServers": "./servers.json"}),
        MARKET_FILE: json.dumps(marketplace_file()),
        "servers.json": json.dumps({"mcpServers": {"example": server}}),
    }
    result = check(github, components=["mcp-hosted"])
    assert result["components"] == ["mcp-hosted"] and result["runs_code"] is False


def test_archived_stale_moved_and_unlicensed(github: FakeGitHub) -> None:
    meta = github.meta["example/deploy-tools"]
    meta["archived"] = True
    assert check(github)["state"] == "archived"
    meta.update(archived=False, pushed_at="2025-11-01T00:00:00Z")
    assert check(github)["state"] == "stale"
    meta.update(pushed_at="2026-12-01T00:00:00Z", license=None)
    assert check(github)["note"] == "no license found"
    files(github)["LICENSE.txt"] = "MIT"
    assert check(github)["state"] == "ok" and check(github)["license"] == "other"
    del files(github)["LICENSE.txt"]
    files(github)[MANIFEST] = '{"name": "deploy-tools", "license": "ISC"}'
    assert check(github)["license"] == "ISC"
    files(github)[MANIFEST] = '{"name": "deploy-tools", "license": "SEE LICENSE IN LICENSE"}'
    assert check(github)["license"] == "other"


def test_moved_repo_is_reported_and_still_resolves(github: FakeGitHub) -> None:
    github.meta["example/old-name"] = github.meta["example/deploy-tools"]
    result = check(github, repo="https://github.com/example/old-name")
    assert result["state"] == "ok"
    assert result["moved_to"] == "https://github.com/example/deploy-tools"


def test_missing_repo_is_broken_and_no_answer_is_unknown(github: FakeGitHub) -> None:
    assert check(github, repo="https://github.com/example/none")["state"] == "broken"
    for status in (0, 403, 502):
        github.status = {"/git/trees/": status}
        result = check(github)
        assert result["state"] == "unknown" and "no answer from" in result["note"]


def test_marketplace_counts_plugins_and_finds_code(github: FakeGitHub) -> None:
    entry = {"slug": "example-market", **market()}
    result = check_entry(entry, github, TODAY)
    assert (result["state"], result["plugins"], result["runs_code"]) == ("ok", 1, False)
    path = github.files[("example/market", "HEAD")]
    data = json.loads(path[MARKET_FILE])
    data["plugins"] += [
        {"name": "far", "source": {"source": "github", "repo": "a/b"}},
        {"name": "gone", "source": "./plugins/gone"},
    ]
    path[MARKET_FILE] = json.dumps(data)
    result = check_entry(entry, github, TODAY)
    assert (result["plugins"], result["remote_plugins"]) == (3, 1)
    assert result["runs_code"] is None, "a plugin in another repo was not inspected"
    assert result["note"] == "source folder missing for gone"
    path["plugins/notes/hooks/hooks.json"] = '{"hooks": {"Stop": []}}'
    assert check_entry(entry, github, TODAY)["runs_code"] is True


def test_marketplace_file_rules(github: FakeGitHub) -> None:
    entry = {"slug": "example-market", **market()}
    path = github.files[("example/market", "HEAD")]
    path[MARKET_FILE] = json.dumps({"name": "example-market", "plugins": []})
    assert "has no valid owner, plugins" in check_entry(entry, github, TODAY)["note"]
    data = {**marketplace_file(), "name": "claude-plugins-official"}
    path[MARKET_FILE] = json.dumps(data)
    assert "refuses the reserved marketplace name" in check_entry(entry, github, TODAY)["note"]


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("./plugins/x", ("m/m", "plugins/x", "HEAD")),
        ("x", ("m/m", "packs/x", "HEAD")),
        (".", ("m/m", "", "HEAD")),
        ({"source": "github", "repo": "a/b", "ref": "v1", "sha": "f" * 40}, ("a/b", "", "f" * 40)),
        ({"source": "git-subdir", "url": "a/b", "path": "./tools/x"}, ("a/b", "tools/x", "HEAD")),
        ({"source": "url", "url": "https://github.com/a/b.git"}, ("a/b", "", "HEAD")),
        ({"source": "url", "url": "git@github.com:a/b.git", "ref": "r"}, ("a/b", "", "r")),
        ({"source": "url", "url": "https://gitlab.com/a/b.git"}, None),
        ({"source": "npm", "package": "x"}, None),
    ],
)
def test_resolve_source(source: object, expected: tuple[str, str, str] | None) -> None:
    listing = {"name": "x", "source": source}
    assert resolve_source(listing, {"metadata": {"pluginRoot": "./packs"}}, "m/m") == expected


def test_rate_limit_exits_3_without_marking(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    def limited(url: str) -> tuple[int, str]:
        raise RateLimitedError(url)

    assert main([], repo, limited) == 3
    assert "nothing was marked" in capsys.readouterr().err
    assert not (repo / "data" / "health.json").exists()


def test_main_writes_health_and_report(repo: Path, github: FakeGitHub) -> None:
    report = repo / "report.md"
    args = ["--now", "2026-12-23", "--report", str(report)]
    assert main(args, repo, github) == 0
    saved = json.loads((repo / "data" / "health.json").read_text())
    assert saved["checked"] == "2026-12-23"
    assert list(saved["entries"]) == ["deploy-tools", "example-market"]
    del files(github)[".mcp.json"]
    assert main(args, repo, github) == 1
    assert (
        "components differ: entries/deploy-tools.toml says skills, hooks, mcp; found skills, hooks"
        in report.read_text()
    )


def test_one_entry_run_keeps_the_other_results(repo: Path, github: FakeGitHub) -> None:
    main(["--now", "2026-12-23"], repo, github)
    del files(github)[MANIFEST]
    assert main(["entries/deploy-tools.toml"], repo, github) == 1
    saved = json.loads((repo / "data" / "health.json").read_text())["entries"]
    assert saved["deploy-tools"]["state"] == "broken" and saved["example-market"]["state"] == "ok"
    before = (repo / "data" / "health.json").read_text()
    main(["--no-write", "entries/example-market.toml"], repo, github)
    assert (repo / "data" / "health.json").read_text() == before
