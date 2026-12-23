from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from conftest import plugin, write_entry
from pr_check import changed_files, check_pr, code_changed, main

NEW = plugin(
    name="New Tool",
    repo="https://github.com/example/new-tool",
    install=[
        "claude plugin marketplace add example/new-tool",
        "claude plugin install new-tool@new-market",
    ],
)


def test_valid_one_file_pr_passes(repo: Path) -> None:
    write_entry(repo, "new-tool", NEW)
    assert check_pr([("A", "entries/new-tool.toml")], repo) == []


@pytest.mark.parametrize(
    "path", ["README.md", "plugins.json", "data/health.json", "docs/plugin-or-skill.md"]
)
def test_pr_touching_generated_file_fails_with_message(repo: Path, path: str) -> None:
    write_entry(repo, "new-tool", NEW)
    assert check_pr([("A", "entries/new-tool.toml"), ("M", path)], repo) == [
        f"{path} is generated after merge; remove your change to it and add or edit only "
        "entries/<slug>.toml"
    ]


def test_entry_pr_changes_one_file_only(repo: Path) -> None:
    both = [("M", "entries/deploy-tools.toml"), ("M", "scripts/validate.py")]
    assert check_pr(both, repo) == [
        "an entry PR changes one file under entries/ and nothing else; also changed: "
        "scripts/validate.py"
    ]
    two = [("M", "entries/deploy-tools.toml"), ("M", "entries/example-market.toml")]
    assert check_pr(two, repo)[0].startswith("one entry per PR; this PR changes 2")


def test_entry_problems_fail_the_pr(repo: Path) -> None:
    write_entry(repo, "new-tool", {**NEW, "install": ["npm i new-tool"]})
    assert "install lines" in check_pr([("A", "entries/new-tool.toml")], repo)[0]


def test_deleting_an_entry_passes(repo: Path) -> None:
    assert check_pr([("D", "entries/gone.toml")], repo) == []


def test_code_changed() -> None:
    assert code_changed([("M", "data/categories.toml")])
    assert not code_changed([("A", "entries/x.toml"), ("M", "data/health.json")])


def _git(repo: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run(["git", *identity, *args], cwd=repo, check=True, capture_output=True)


def test_main_against_git_base(repo: Path, tmp_path: Path) -> None:
    _git(repo, "init", "-b", "develop")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "base")
    _git(repo, "checkout", "-b", "pr")
    write_entry(repo, "new-tool", NEW)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "add")
    assert main(["--base", "develop"], repo) == 0
    out = tmp_path / "outputs"
    assert main(["--base", "develop", "--outputs", str(out)], repo) == 0
    assert out.read_text() == "code=false\nentries=entries/new-tool.toml\n"


def test_unusual_file_names_are_checked_and_never_reach_the_outputs(repo: Path) -> None:
    _git(repo, "init", "-b", "develop")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "base")
    _git(repo, "checkout", "-b", "pr")
    for slug in ("é", "a\nb", "$(id)"):
        write_entry(repo, slug, NEW)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", "add")
    assert len(changed_files("develop", repo)) == 3
    assert main(["--base", "develop"], repo) == 1
    out = repo / "outputs"
    assert main(["--base", "develop", "--outputs", str(out)], repo) == 0
    assert out.read_text() == "code=false\nentries=\n"
