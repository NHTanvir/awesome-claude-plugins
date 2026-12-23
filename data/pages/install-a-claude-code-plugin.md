# How do I install a Claude Code plugin?

Add the marketplace that lists the plugin, then install the plugin from it. Run both in your shell:

```sh
claude plugin marketplace add <owner>/<repo>
claude plugin install <plugin>@<marketplace>
```

- `<owner>/<repo>` is the GitHub repository that holds `.claude-plugin/marketplace.json`.
- `<marketplace>` is the `name` inside that file. It often differs from the repository name.
- In a running session, `/plugin marketplace add` and `/plugin install` do the same. Then run `/reload-plugins`.
- From Claude Code 2.1.292, one command does both: `claude plugin install <plugin> --marketplace <owner>/<repo>`.

## Look inside before you install

A plugin can run programs with your user rights. Open its repository and read:

1. `hooks/hooks.json`: the command each hook runs, and `modules` if it is a mod.
2. `.mcp.json` and the `mcpServers` key in `.claude-plugin/plugin.json`: each server's command or URL.
3. `bin/`: every file in it.

Or clone the repository and let Claude Code list the parts without starting a session:

```sh
claude --plugin-dir <plugin directory> plugin details <plugin name>
```

## Check, update and remove

```sh
claude plugin list
claude plugin details <plugin>
claude plugin update <plugin>@<marketplace>
claude plugin uninstall <plugin>@<marketplace>
claude plugin marketplace remove <marketplace>
```

Removing a marketplace also uninstalls its plugins. Add `--scope project` to an install to share a plugin with everyone who clones the project.

Sources: [plugin commands](https://code.claude.com/docs/en/plugins/cli-reference) and [plugin security](https://code.claude.com/docs/en/plugins/security), read on 2026-12-23.
