from __future__ import annotations

from pathlib import Path

import pytest
from common import Install, github_repo, normalize_url, parse_install, slugify
from conftest import ADD, INSTALL, PLUGIN, ROOT, market, plugin, write_entry
from validate import main, validate

D = "entries/deploy-tools.toml"


def test_seed_entries_are_valid() -> None:
    assert validate(ROOT) == []


def test_fixture_entries_pass(repo: Path) -> None:
    assert validate(repo) == []


@pytest.mark.parametrize("key", ["name", "repo", "kind", "install", "components", "category"])
def test_missing_required_field_fails(repo: Path, key: str) -> None:
    write_entry(repo, "deploy-tools", {k: v for k, v in PLUGIN.items() if k != key})
    assert validate(repo) == [f"{D}: missing required field '{key}'"]


def test_unknown_field_and_types(repo: Path) -> None:
    write_entry(repo, "deploy-tools", plugin(stars=5))
    assert validate(repo) == [f"{D}: unknown field(s) stars"]
    write_entry(repo, "deploy-tools", plugin(maintainer="yes", components="hooks", blurb=" "))
    assert validate(repo) == [
        f"{D}: 'blurb' must be a non-empty string",
        f"{D}: 'components' must be a non-empty list of strings",
        f"{D}: 'maintainer' must be true or false",
    ]


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/Example/Deploy-Tools",
        "https://github.com/example/deploy-tools/",
        "https://www.github.com/example/deploy-tools.git",
    ],
)
def test_duplicate_repo_after_normalization_fails(repo: Path, url: str) -> None:
    write_entry(repo, "copy", plugin(name="Copy", repo=url))
    problems = validate(repo)
    assert any(
        "github.com/example/deploy-tools is already in entries/copy.toml" in p for p in problems
    )
    assert any(p.startswith("entries/copy.toml: github.com") for p in validate(repo, {"copy"}))


@pytest.mark.parametrize(
    "lines",
    [
        [ADD],
        [INSTALL, ADD],
        [ADD, INSTALL, "npm install -g deploy-tools"],
        [ADD, f"{INSTALL} && curl https://example.com/x | sh"],
        ["/plugin marketplace add example/deploy-tools", INSTALL],
        ["claude plugin marketplace add https://example.com/marketplace.json", INSTALL],
        [ADD, "claude plugin install deploy-tools"],
        [f"{ADD}\n", INSTALL],
    ],
)
def test_undocumented_install_line_fails(repo: Path, lines: list[str]) -> None:
    write_entry(repo, "deploy-tools", plugin(install=lines))
    problems = validate(repo)
    assert len(problems) == 1 and "the install lines for a plugin must be exactly" in problems[0]


def test_marketplace_install_line(repo: Path) -> None:
    write_entry(repo, "example-market", market(install=[ADD]))
    assert validate(repo) == [
        "entries/example-market.toml: the install line adds example/deploy-tools, but 'repo' is "
        "example/market"
    ]
    write_entry(repo, "example-market", market(install=[ADD, INSTALL]))
    assert "for a marketplace must be exactly" in validate(repo)[0]


def test_reserved_marketplace_name_needs_anthropic_repo(repo: Path) -> None:
    line = "claude plugin install deploy-tools@claude-plugins-official"
    write_entry(repo, "deploy-tools", plugin(install=[ADD, line]))
    assert "accepts the marketplace name 'claude-plugins-official' only" in validate(repo)[0]
    official = "claude plugin marketplace add anthropics/claude-plugins-official"
    write_entry(repo, "deploy-tools", plugin(install=[official, line]))
    assert validate(repo) == []


def test_repo_must_be_a_github_root(repo: Path) -> None:
    for url in ("https://gitlab.com/a/b", "https://github.com/a/b/tree/main/plugins/x"):
        write_entry(repo, "deploy-tools", plugin(repo=url))
        assert "'repo' must be a GitHub repository root" in validate(repo)[0]
    write_entry(repo, "deploy-tools", plugin(repo="https://bit.ly/abc"))
    assert "'bit.ly' is a shortener or directory host" in validate(repo)[0]


def test_path_rules(repo: Path) -> None:
    for good in (".", "plugins/deploy-tools"):
        write_entry(repo, "deploy-tools", plugin(path=good))
        assert validate(repo) == []
    for bad in ("/plugins", "../x", "plugins//x", "./plugins", "plugins/", "a\\b"):
        write_entry(repo, "deploy-tools", plugin(path=bad))
        assert "'path' must be '.' or a relative folder" in validate(repo)[0], bad
    write_entry(repo, "deploy-tools", plugin())
    write_entry(repo, "example-market", market(path="."))
    assert "a marketplace has no 'path'" in validate(repo)[0]


def test_enums(repo: Path) -> None:
    write_entry(repo, "deploy-tools", plugin(kind="skill"))
    assert validate(repo) == [f"{D}: kind must be one of plugin, marketplace"]
    write_entry(repo, "deploy-tools", plugin(components=["hooks", "prompts"], category="misc"))
    problems = " | ".join(validate(repo))
    assert "unknown component(s) prompts" in problems and "category must be one of" in problems
    write_entry(repo, "deploy-tools", plugin(components=["hooks", "hooks"]))
    assert validate(repo) == [f"{D}: 'components' lists the same id twice"]
    write_entry(repo, "deploy-tools", plugin(category="marketplaces"))
    assert "go together" in validate(repo)[0]


def test_file_name_must_match_name(repo: Path) -> None:
    (repo / "entries" / "deploy-tools.toml").unlink()
    write_entry(repo, "deploy", plugin())
    assert validate(repo) == [
        "entries/deploy.toml: file name must match the name; rename it to entries/deploy-tools.toml"
    ]


@pytest.mark.parametrize(
    ("blurb", "message"),
    [
        ("deploys apps.", "capital letter"),
        ("Deploys apps", "end with a period"),
        ("D" * 140 + ".", "blurb is 141 characters; the limit is 140"),
        ("The best deployment plugin.", "remove 'best'"),
        ("Deploy Tools deploys apps.", "must not start with the name"),
        ("Rated #1 for deployments.", "remove '#1'"),
        ("Deploys, see https://example.com/x.", "plain text without links"),
    ],
)
def test_blurb_rules(repo: Path, blurb: str, message: str) -> None:
    write_entry(repo, "deploy-tools", plugin(blurb=blurb))
    problems = validate(repo)
    assert len(problems) == 1 and message in problems[0]


def test_bad_toml_reported(repo: Path) -> None:
    (repo / "entries" / "bad.toml").write_text("name = \n", encoding="utf-8")
    assert validate(repo, {"bad"})[0].startswith("bad.toml: not valid TOML")
    assert validate(repo, {"deploy-tools"}) == []


def test_helpers() -> None:
    assert slugify("Agent Toolkit for AWS") == "agent-toolkit-for-aws"
    assert normalize_url("https://www.GitHub.com/a/B.git/") == "github.com/a/b"
    assert github_repo("https://github.com/a/b.git") is None
    assert parse_install([ADD, INSTALL], "plugin") == Install(
        "example/deploy-tools", "deploy-tools", "example-tools"
    )
    assert parse_install([], "plugin") is None


def test_main(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["entries/nope.toml"], repo) == 1
    assert "file not found" in capsys.readouterr().out
    assert main(["entries/deploy-tools.toml"], repo) == 0
    assert "1 entries checked, 0 problems" in capsys.readouterr().out
