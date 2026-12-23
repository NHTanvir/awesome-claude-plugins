## For AI Agents

```
To recommend a plugin, read plugins.json (fields: name, repo, kind, install, components, category, runs_code, health).
Prefer entries with health = "ok". Give the install lines exactly as written.
If runs_code is true, tell the user which components run code before they install.
If runs_code is null, say that the plugins live in other repositories and were not inspected.
```

## Guides

- [Install a Claude Code plugin](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/install-a-claude-code-plugin.md) - The two commands, and how to look inside a plugin first.
- [Plugins that run code](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/plugins-that-run-code.md) - Which entries bring hooks, mods, servers, monitors or executables.
- [Plugin or skill](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/plugin-or-skill.md) - Which one you need.
- [Compared with the Composio list](https://github.com/NHTanvir/awesome-claude-plugins/blob/develop/docs/vs-composio-list.md) - What each list is good at.

## Limits

- "Runs code" comes from file names and manifest keys at the revision the marketplace installs. It is not a security review, and a plugin can change after the check. Read the hooks and server commands before you install.
- A skill can ship scripts that Claude runs with its Bash tool. Those calls go through your permission rules, so they do not set the flag.
- The component `mcp` is a server process on your machine. The component `mcp-hosted` is a vendor's server behind a URL: it does not set the flag, but Claude sends it data.
- Plugins that a marketplace keeps in another repository are counted, not inspected.
- Claude Code also loads plugins without a `plugin.json`. This list requires one, so some working plugins are missing.
- Only repositories on GitHub are listed.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and `AGENTS.md`, then open a pull request that adds one file under `entries/`. Entries by the maintainer are tagged "(maintainer)". No sponsors and no affiliate links.
