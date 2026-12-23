"""Check entries against GitHub and write data/health.json. Nothing is installed or run.

Usage: python scripts/health.py [--no-write] [--report PATH] [--now YYYY-MM-DD]
       python scripts/health.py --no-write entries/a.toml     (only these entries)
Exit codes: 0 nothing to report, 1 something to report, 3 rate limited (nothing written).
Set GITHUB_TOKEN: without it the GitHub API allows 60 requests an hour.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from threading import BoundedSemaphore
from typing import Any, NamedTuple

from common import (
    CODE_COMPONENTS,
    COMPONENTS,
    RESERVED_MARKETPLACES,
    ROOT,
    github_repo,
    load_entries,
    load_health,
    parse_install,
    plugin_path,
)

STALE_AFTER = timedelta(days=365)
WORKERS = 16
API = "https://api.github.com/repos"
RAW = "https://raw.githubusercontent.com"
NO_VERDICT = 0
SEVERITY = ("ok", "unknown", "stale", "archived", "broken")
SPDX = re.compile(r"[A-Za-z0-9.+-]+(?: (?:OR|AND|WITH) [A-Za-z0-9.+-]+)*")
MANIFEST = ".claude-plugin/plugin.json"
MARKETPLACE = ".claude-plugin/marketplace.json"
Fetch = Callable[[str], tuple[int, str]]
Json = dict[str, Any]


class Folder(NamedTuple):
    """A plugin root: repository, folder ("" is the root) and the revision that gets installed."""

    repo: str
    path: str = ""
    rev: str = "HEAD"

    def label(self) -> str:
        return f"{self.repo}/{self.path}" if self.path else self.repo


class RateLimitedError(Exception):
    """GitHub refused more requests; no verdict can be given."""


class NoVerdictError(Exception):
    """A timeout, connection error or 5xx: the entry is unknown, not broken."""


class BrokenError(Exception):
    """A definite answer that breaks a rule of the list."""


def http_fetch(url: str) -> tuple[int, str]:
    """HTTP status and body; NO_VERDICT for a timeout or connection error."""
    headers = {"User-Agent": "awesome-list-health-check"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith((f"{API}/", f"{RAW}/")):
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers=headers), timeout=25
        ) as response:
            return response.status, response.read().decode("utf-8-sig", errors="replace")
    except urllib.error.HTTPError as exc:
        limited = exc.headers.get("X-RateLimit-Remaining") == "0" or exc.headers.get("Retry-After")
        if exc.code == 429 or (exc.code == 403 and limited):
            raise RateLimitedError(url) from exc
        return exc.code, ""
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return NO_VERDICT, ""


class GitHub:
    """Reads repo data through `fetch` and keeps each answer for the length of one run."""

    def __init__(self, fetch: Fetch) -> None:
        self._fetch = fetch
        self._seen: dict[str, tuple[int, str]] = {}
        self._slots = BoundedSemaphore(WORKERS)

    def _get(self, url: str) -> str | None:
        """The body, or None for a 404."""
        if url not in self._seen:
            with self._slots:
                self._seen[url] = self._fetch(url)
        status, body = self._seen[url]
        if status == 200:
            return body
        if status in (404, 409, 410, 451):
            return None
        raise NoVerdictError(f"no answer from {url} (HTTP {status or 'timeout'})")

    def repo(self, name: str) -> Json:
        body = self._get(f"{API}/{name}")
        if body is None:
            raise BrokenError(f"repository {name} not found")
        data: Json = json.loads(body)
        return data

    def files(self, root: Folder) -> set[str]:
        """File paths relative to the plugin root."""
        ref = urllib.parse.quote(f"{root.rev}:{root.path}" if root.path else root.rev)
        body = self._get(f"{API}/{root.repo}/git/trees/{ref}?recursive=1")
        if body is None:
            return set()
        data = json.loads(body)
        if data.get("truncated"):
            raise NoVerdictError(f"the file list of {root.repo} is too long for one request")
        return {str(node["path"]) for node in data["tree"] if node["type"] != "tree"}

    def json_file(self, root: Folder, name: str) -> Json | None:
        """A JSON object below the plugin root; None when the file does not exist."""
        path = _join(root.path, name)
        body = self._get(f"{RAW}/{root.repo}/{root.rev}/{urllib.parse.quote(path)}")
        if body is None:
            return None
        try:
            data = json.loads(body)
        except json.JSONDecodeError as exc:
            raise BrokenError(f"{path} in {root.repo} is not valid JSON") from exc
        if not isinstance(data, dict):
            raise BrokenError(f"{path} in {root.repo} is not a JSON object")
        return data


def _items(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _join(*parts: str) -> str:
    joined = "/".join(p.removeprefix("./").strip("/") for p in parts if p not in ("", ".", "./"))
    return joined.strip("/")


def _hook_kinds(hub: GitHub, root: Folder, files: set[str], manifest: Json) -> set[str]:
    """hooks and mods, from hooks/hooks.json, files named in the manifest and inline hooks."""
    kinds = set()
    paths = ["hooks/hooks.json"] if "hooks/hooks.json" in files else []
    for item in _items(manifest.get("hooks")):
        if isinstance(item, str):
            paths.append(item)
        elif item:
            kinds.add("hooks")
    for path in paths:
        try:
            config = hub.json_file(root, path) or {}
        except BrokenError:
            config = {"hooks": True}
        kinds |= {
            kind for kind, key in (("hooks", "hooks"), ("mods", "modules")) if config.get(key)
        }
    return kinds


def _mcp_kinds(hub: GitHub, root: Folder, files: set[str], manifest: Json) -> set[str]:
    """mcp for a server process on the user's machine, mcp-hosted for a server behind a URL."""
    kinds = set()
    maps = []
    paths = [".mcp.json"] if ".mcp.json" in files else []
    for item in _items(manifest.get("mcpServers")):
        if isinstance(item, dict):
            maps.append(item)
        elif str(item).endswith(".json"):
            paths.append(str(item))
        else:
            kinds.add("mcp")
    for path in paths:
        try:
            config = hub.json_file(root, path) or {}
        except BrokenError:
            config = {"unreadable": {}}
        servers = config.get("mcpServers", config)
        maps.append(servers if isinstance(servers, dict) else {})
    for server in (server for servers in maps for server in servers.values()):
        local = not isinstance(server, dict) or not server.get("url")
        local = local or bool(server.get("command") or server.get("headersHelper"))
        kinds.add("mcp" if local else "mcp-hosted")
    return kinds


def _has_skill(files: set[str], manifest: Json) -> bool:
    folders = ["skills", *(_join(str(s)) for s in _items(manifest.get("skills")))]
    for folder in folders:
        prefix = f"{folder}/" if folder else ""
        pattern = re.compile(rf"^{re.escape(prefix)}(?:[^/]+/)?SKILL\.md$")
        if any(pattern.match(path) for path in files):
            return True
    return "SKILL.md" in files


def detect_components(hub: GitHub, root: Folder, files: set[str], manifest: Json) -> list[str]:
    """Component kinds in a plugin, from default locations and manifest keys."""
    beta = manifest.get("experimental") or {}
    found = _hook_kinds(hub, root, files, manifest) | _mcp_kinds(hub, root, files, manifest)

    def folder_has(name: str, suffixes: tuple[str, ...]) -> bool:
        return any(f.startswith(f"{name}/") and f.endswith(suffixes) for f in files)

    checks = {
        "skills": _has_skill(files, manifest),
        "commands": manifest.get("commands") or folder_has("commands", (".md",)),
        "agents": manifest.get("agents") or folder_has("agents", (".md",)),
        "lsp": manifest.get("lspServers") or ".lsp.json" in files,
        "monitors": beta.get("monitors")
        or manifest.get("monitors")
        or "monitors/monitors.json" in files,
        "bin": folder_has("bin", ("",)),
        "output-styles": manifest.get("outputStyles") or folder_has("output-styles", (".md",)),
        "themes": beta.get("themes") or manifest.get("themes") or folder_has("themes", (".json",)),
        "workflows": manifest.get("workflows") or folder_has("workflows", (".js",)),
    }
    found |= {kind for kind, present in checks.items() if present}
    return [kind for kind in COMPONENTS if kind in found]


def declared_license(files: set[str], manifest: Json) -> str | None:
    """The SPDX id in the manifest, or "other" for a license in other words or in a file."""
    declared = manifest.get("license")
    if isinstance(declared, str) and SPDX.fullmatch(declared):
        return declared
    has_file = any(re.match(r"(?i)^(licen[cs]e|copying)", f) for f in files)
    return "other" if declared or has_file else None


def runs_code(components: Iterable[str]) -> bool:
    return any(component in CODE_COMPONENTS for component in components)


def _source_repo(url: str) -> str | None:
    """owner/name for a GitHub URL or shorthand, None for any other host."""
    match = re.match(
        r"^(?:https?://(?:www\.)?github\.com/|git@github\.com:)?([\w-]+/[\w.-]+?)(?:\.git)?/?$", url
    )
    return match.group(1) if match else None


def resolve_source(listing: Json, marketplace: Json, repo: str) -> Folder | None:
    """Where a marketplace entry installs from; None when it is not a folder on GitHub."""
    source = listing.get("source")
    if isinstance(source, str):
        base = str((marketplace.get("metadata") or {}).get("pluginRoot") or "")
        bare = "/" not in source and source != "."
        return Folder(repo, _join(base, source) if bare else _join(source))
    if not isinstance(source, dict):
        return None
    rev = str(source.get("sha") or source.get("ref") or "HEAD")
    kind = source.get("source")
    if kind == "github":
        return Folder(str(source.get("repo")), "", rev)
    if kind in ("url", "git-subdir"):
        target = _source_repo(str(source.get("url")))
        return Folder(target, _join(str(source.get("path") or "")), rev) if target else None
    return None


def load_marketplace(hub: GitHub, repo: str) -> Json:
    data = hub.json_file(Folder(repo), MARKETPLACE)
    if data is None:
        raise BrokenError(f"no {MARKETPLACE} in {repo}")
    missing = [
        key
        for key, kind in (("name", str), ("owner", dict), ("plugins", list))
        if not isinstance(data.get(key), kind) or not data[key]
    ]
    if missing:
        raise BrokenError(f"{MARKETPLACE} in {repo} has no valid {', '.join(missing)}")
    owner = repo.split("/")[0].lower()
    if data["name"].lower() in RESERVED_MARKETPLACES and owner != "anthropics":
        raise BrokenError(f"Claude Code refuses the reserved marketplace name '{data['name']}'")
    data["plugins"] = [plugin for plugin in data["plugins"] if isinstance(plugin, dict)]
    return data


def _merge(manifest: Json, listing: Json) -> Json:
    """The manifest plus the component fields its marketplace entry adds."""
    keys = ["commands", "agents", "skills", "hooks", "outputStyles", "themes"]
    if not manifest:
        keys += ["mcpServers", "lspServers", "monitors", "experimental"]
    added = {
        key: _items(manifest.get(key)) + _items(listing[key]) for key in keys if key in listing
    }
    return {**manifest, **{k: v for k, v in added.items() if v}}


def _installed_folder(hub: GitHub, entry: Json, claimed: Folder) -> tuple[Folder, Json]:
    """Follow the install lines to the plugin folder; it must be the folder the entry claims."""
    install = parse_install(entry["install"], "plugin")
    if install is None:
        raise BrokenError("the install lines are not valid")
    marketplace = load_marketplace(hub, install.source)
    if marketplace["name"] != install.marketplace:
        raise BrokenError(
            f"{install.source} names its marketplace '{marketplace['name']}', "
            f"the install line says '{install.marketplace}'"
        )
    listing = next((p for p in marketplace["plugins"] if p.get("name") == install.plugin), None)
    if listing is None:
        raise BrokenError(f"marketplace '{install.marketplace}' has no plugin '{install.plugin}'")
    target = resolve_source(listing, marketplace, install.source)
    if target is None:
        return claimed, listing
    if target.repo.lower() != claimed.repo.lower():
        target = target._replace(repo=str(hub.repo(target.repo)["full_name"]))
    if (target.repo.lower(), target.path) != (claimed.repo.lower(), claimed.path):
        raise BrokenError(
            f"'{install.plugin}' installs from {target.label()}, the entry says {claimed.label()}"
        )
    return target, listing


def check_plugin(hub: GitHub, entry: Json, repo: str) -> Json:
    root, listing = _installed_folder(hub, entry, Folder(repo, plugin_path(entry)))
    manifest = hub.json_file(root, MANIFEST)
    if manifest is None:
        raise BrokenError(f"no {_join(root.path, MANIFEST)} in {repo}")
    if not isinstance(manifest.get("name"), str) or not manifest["name"]:
        raise BrokenError(f"{_join(root.path, MANIFEST)} has no name")
    files = hub.files(root)
    components = detect_components(hub, root, files, _merge(manifest, listing))
    return {
        "components": components,
        "runs_code": runs_code(components),
        "license": declared_license(files, manifest),
    }


def check_marketplace(hub: GitHub, repo: str) -> Json:
    marketplace = load_marketplace(hub, repo)
    files = hub.files(Folder(repo))

    def inspect(listing: Json) -> list[str] | None:
        """Component kinds of a plugin in this repo; None when its folder is missing."""
        root = resolve_source(listing, marketplace, repo) or Folder(repo)
        prefix = f"{root.path}/" if root.path else ""
        local = {f.removeprefix(prefix) for f in files if f.startswith(prefix)}
        if not local:
            return None
        manifest = hub.json_file(root, MANIFEST) if MANIFEST in local else None
        return detect_components(hub, root, local, _merge(manifest or {}, listing))

    def is_local(listing: Json) -> bool:
        return isinstance(listing.get("source"), str)

    local_plugins = [listing for listing in marketplace["plugins"] if is_local(listing)]
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(inspect, local_plugins))
    pairs = list(zip(local_plugins, results, strict=True))
    missing = [str(listing.get("name")) for listing, found in pairs if found is None]
    found = {kind for kinds in results for kind in kinds or []}
    components = [kind for kind in COMPONENTS if kind in found]
    remote = len(marketplace["plugins"]) - len(local_plugins)
    return {
        "components": components,
        "runs_code": runs_code(components) or (None if remote else False),
        "plugins": len(marketplace["plugins"]),
        "remote_plugins": remote,
        "license": declared_license(files, {}),
        "notes": [f"source folder missing for {', '.join(missing)}"] if missing else [],
    }


def check_entry(entry: Json, fetch: Fetch | GitHub, today: date) -> Json:
    hub = fetch if isinstance(fetch, GitHub) else GitHub(fetch)
    repo = github_repo(entry["repo"])
    if repo is None:
        return {"state": "broken", "note": "'repo' is not a GitHub repository"}
    result: Json = {}
    states, notes = ["ok"], []
    try:
        data = hub.repo(repo)
        result["license"] = (data.get("license") or {}).get("spdx_id")
        result["pushed_at"] = data["pushed_at"]
        if str(data["full_name"]).lower() != repo.lower():
            result["moved_to"] = f"https://github.com/{data['full_name']}"
            repo = str(data["full_name"])
        pushed = datetime.fromisoformat(str(data["pushed_at"]).replace("Z", "+00:00")).date()
        if data.get("archived"):
            states.append("archived")
            notes.append("repository is archived")
        elif today - pushed > STALE_AFTER:
            states.append("stale")
            notes.append(f"no push since {pushed}")
        is_plugin = entry["kind"] == "plugin"
        details = check_plugin(hub, entry, repo) if is_plugin else check_marketplace(hub, repo)
        notes += details.pop("notes", [])
        details["license"] = result["license"] or details["license"]
        result |= details
        if result["license"] is None:
            raise BrokenError("no license found")
        if set(entry["components"]) != set(result["components"]):
            result["declared"] = entry["components"]
    except BrokenError as exc:
        states.append("broken")
        notes.append(str(exc))
    except NoVerdictError as exc:
        states.append("unknown")
        notes.append(str(exc))
    result["state"] = max(states, key=SEVERITY.index)
    if notes:
        result["note"] = "; ".join(notes)
    return result


def check_all(entries: list[Json], fetch: Fetch, today: date) -> Json:
    hub = GitHub(fetch)
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda e: check_entry(e, hub, today), entries))
    named = {entry["slug"]: result for entry, result in zip(entries, results, strict=True)}
    return {"checked": today.isoformat(), "entries": dict(sorted(named.items()))}


def report(health: Json) -> str:
    lines = []
    for slug, info in health["entries"].items():
        name = f"entries/{slug}.toml"
        if info["state"] != "ok" or info.get("note"):
            lines.append(f"- {info['state']}: {name} ({info.get('note', '')})")
        if info.get("moved_to"):
            lines.append(f'- moved: {name}, set repo = "{info["moved_to"]}"')
        if "declared" in info:
            lines.append(
                f"- components differ: {name} says {', '.join(info['declared'])}; "
                f"found {', '.join(info['components']) or 'none'}"
            )
    if not lines:
        return f"All entries are healthy (checked {health['checked']}).\n"
    return "\n".join([f"Plugin health, {health['checked']}:", "", *lines]) + "\n"


def main(argv: list[str], root: Path = ROOT, fetch: Fetch = http_fetch) -> int:
    def option(name: str) -> str | None:
        return argv[argv.index(name) + 1] if name in argv else None

    now = option("--now")
    today = date.fromisoformat(now) if now else datetime.now(UTC).date()
    only = {Path(arg).stem for arg in argv if arg.endswith(".toml")}
    entries = [e for e in load_entries(root) if not only or e["slug"] in only]
    try:
        health = check_all(entries, fetch, today)
    except RateLimitedError as exc:
        print(f"rate limited ({exc}); nothing was marked", file=sys.stderr)
        return 3
    if "--no-write" not in argv:
        merged = {**load_health(root)["entries"], **health["entries"]} if only else None
        saved = {**health, "entries": dict(sorted(merged.items()))} if merged else health
        path = root / "data" / "health.json"
        path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    text = report(health)
    print(text, end="")
    target = option("--report")
    if target:
        Path(target).write_text(text, encoding="utf-8")
    return 0 if text.startswith("All entries are healthy") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
