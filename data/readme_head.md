# Awesome Claude Plugins [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> A curated list of Claude Code plugins and marketplaces, checked weekly. Every entry has install commands that resolve, a checked manifest and a flag for code that runs.

A plugin adds skills, commands, agents, hooks or MCP servers to [Claude Code](https://code.claude.com/docs/en/plugins). Each entry gives the exact install commands, the license, what the plugin contains and whether it runs programs on your machine. The weekly check reads the repositories. It never installs or runs a plugin.

**Add your plugin:**

1. Fork this repo and branch from `develop`.
2. Copy the template from [AGENTS.md](AGENTS.md) to `entries/<slug>.toml` (lowercase, hyphens; slug = file name).
3. Fill in repo, kind, install, components, category and blurb.
4. Add only that one file. Do not edit README.md, plugins.json or docs/.
5. Open a pull request to `develop`. CI checks the file. A maintainer answers within 48 hours.

Single skills belong in [awesome-claude-skills](https://github.com/NHTanvir/awesome-claude-skills). No fork? Use the "Add a plugin" issue form.
