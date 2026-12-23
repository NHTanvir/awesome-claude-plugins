# Contributing

The steps and the template are in [AGENTS.md](AGENTS.md). This page is the selection policy.

## Selection criteria

- It is a Claude Code plugin with `.claude-plugin/plugin.json`, or a marketplace with `.claude-plugin/marketplace.json`, in a public GitHub repository.
- The install lines resolve: the marketplace file has the name after `@`, lists the plugin, and installs it from the repository in the entry.
- The repository has a README and a license, and is not archived.
- One entry per repository. A repository with several plugins is one marketplace entry.
- The blurb says what the plugin does, in your own words.

Not accepted: single skills, prompts and MCP servers without a plugin, copies of plugin folders, blurbs with rankings or sales words, and links to directory sites or shorteners.

## Review

- A correct one-file PR passes `pr.yml`. The review target is 48 hours.
- When `runs_code` is true, the maintainer reads the hooks and the server commands before merging.
- PRs are merged with a merge commit, never squashed, so your commit stays in the history.
- After the merge, `render.yml` rebuilds `README.md`, `plugins.json` and `docs/`.
- A weekly job checks every entry and updates one "Plugin health" issue. States: `ok`, `stale` (no push for 12 months), `archived`, `broken` (a rule above no longer holds) and `unknown` (GitHub gave no answer; never counted as broken).

## Maintainer setup (once)

```sh
gh api -X PUT repos/NHTanvir/awesome-claude-plugins/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=first_time_contributors_new_to_github
gh repo edit NHTanvir/awesome-claude-plugins --add-topic awesome,awesome-list,claude-code,claude-code-plugin,claude-code-plugins,claude-plugins,claude-code-plugin-marketplace,claude-code-marketplace \
  --add-topic plugin-marketplace,claude,anthropic,claude-code-hooks,mcp,ai-coding,coding-agents \
  --description "awesome-claude-plugins is a CI-checked list of Claude Code plugins and plugin marketplaces with install commands, manifest checks and a runs-code flag"
```

The first command lets `pr.yml` run on most first-time contributors' PRs without a click. The second is needed because awesome-lint fails without a description and the topics `awesome` and `awesome-list`. Merge only when `pr.yml` is green. Do not make it a required check, because `render.yml` pushes the generated files straight to `develop`.

## Development

```sh
uv sync
uv run ruff check . && uv run mypy && uv run pytest
uv run python scripts/validate.py
GITHUB_TOKEN=$(gh auth token) uv run python scripts/health.py
uv run python scripts/render.py
```
