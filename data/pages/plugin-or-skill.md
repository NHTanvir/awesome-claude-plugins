# Plugin or skill: which do I need?

A **skill** is one folder with a `SKILL.md` file. A **plugin** is a package that can hold several skills together with commands, agents, hooks, MCP servers and more.

| You want | Use |
| --- | --- |
| One set of instructions for Claude, for you or one project | A skill in `~/.claude/skills/` or `.claude/skills/` |
| The same skill in other coding agents | A skill; the `SKILL.md` format is an open standard |
| Something that runs by itself on an event, such as a formatter after each edit | A plugin with a hook |
| Tools from an outside service | A plugin with an MCP server, or the MCP server alone |
| Several parts that belong together, with updates | A plugin in a marketplace |
| A set of plugins for your team | A marketplace |

Where to submit:

- A plugin or a marketplace goes in this list. It needs `.claude-plugin/plugin.json` or `.claude-plugin/marketplace.json`.
- A single skill, or a folder of skills without a plugin manifest, goes in [awesome-claude-skills](https://github.com/NHTanvir/awesome-claude-skills).

Source: [Claude Code plugin docs](https://code.claude.com/docs/en/plugins), read on 2026-12-23.
