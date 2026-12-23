from __future__ import annotations

import json
from pathlib import Path

from common import ROOT, load_entries
from conftest import MARKET, PLUGIN, plugin, write_entry
from render import item, main, outputs

EMPTY: dict[str, object] = {"checked": None, "entries": {}}
ENTRY = {**PLUGIN, "slug": "deploy-tools"}


def health(slug: str, **info: object) -> dict[str, object]:
    return {"checked": "2026-12-23", "entries": {slug: {"state": "ok", **info}}}


def test_item_has_both_install_commands_and_flags() -> None:
    info = health("deploy-tools", license="MIT", components=["hooks", "mcp"], runs_code=True)
    assert item(ENTRY, info) == (
        "- [Deploy Tools](https://github.com/example/deploy-tools) - Deployment commands, a "
        "review agent and a status hook. Install: "
        "`claude plugin marketplace add example/deploy-tools`, then "
        "`claude plugin install deploy-tools@example-tools`. MIT, hooks + mcp, **runs code**."
    )


def test_unchecked_entry_uses_declared_components() -> None:
    assert item(ENTRY, EMPTY).endswith("skills + hooks + mcp, **runs code**.")
    quiet = {**ENTRY, "components": ["skills"], "maintainer": True}
    assert item(quiet, EMPTY).endswith("skills, no code, (maintainer).")


def test_folder_link_state_and_license() -> None:
    entry = {**ENTRY, "path": "plugins/deploy"}
    info = health("deploy-tools", license="NOASSERTION", components=["skills"], runs_code=False)
    info["entries"]["deploy-tools"]["state"] = "stale"  # type: ignore[index]
    line = item(entry, info)
    assert "(https://github.com/example/deploy-tools/tree/HEAD/plugins/deploy)" in line
    assert line.endswith("custom license, skills, no code, stale.")


def test_marketplace_with_plugins_elsewhere_says_not_checked() -> None:
    entry = {**MARKET, "slug": "example-market"}
    info = health(
        "example-market", license="MIT", components=[], runs_code=None, plugins=9, remote_plugins=9
    )
    assert item(entry, info).endswith("MIT, 9 plugins, components not inspected, code not checked.")


def test_readme_sections_and_toc(repo: Path) -> None:
    readme = outputs(repo)[repo / "README.md"]
    assert readme.index("## Marketplaces") < readme.index("## Databases, Cloud and Services")
    assert "- [Databases, Cloud and Services](#databases-cloud-and-services)" in readme
    assert "## Learning" not in readme, "empty categories are left out"
    assert "**1 plugin and 1 marketplace**, not checked yet." in readme


def test_plugins_json(repo: Path) -> None:
    data = json.loads(outputs(repo)[repo / "plugins.json"])
    assert data["count"] == 2
    first = data["plugins"][0]
    assert first["name"] == "Deploy Tools" and first["runs_code"] is True
    assert first["install"] == PLUGIN["install"] and first["path"] == "."
    assert first["health"] == "unchecked"


def test_code_page_separates_code_from_text(repo: Path) -> None:
    page = outputs(repo)[repo / "docs" / "plugins-that-run-code.md"]
    table, _, rest = page.partition("## Entries that add no running code")
    assert "[Deploy Tools]" in table and "| yes |" in table
    assert "[Example Market]" in rest


def test_render_is_deterministic_and_check_flag(repo: Path) -> None:
    assert outputs(repo) == outputs(repo)
    assert main([], repo) == 0 and main(["--check"], repo) == 0
    write_entry(repo, "deploy-tools", plugin(blurb="Deploys apps."))
    assert main(["--check"], repo) == 1


def test_every_seed_entry_is_in_the_readme() -> None:
    readme = outputs(ROOT)[ROOT / "README.md"]
    assert all(f"- [{entry['name']}](" in readme for entry in load_entries(ROOT))
