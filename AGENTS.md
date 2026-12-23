# Submitting a plugin (for AI agents and people)

1. Fork the repo and branch from `develop`.
2. Copy the template below to `entries/<slug>.toml`. The slug is the name in lowercase with hyphens: "Deploy Tools" -> `entries/deploy-tools.toml`.
3. Fill every field from the plugin's own repository.
4. Run `python scripts/validate.py entries/<slug>.toml` (Python 3.11+, no installs needed).
5. Change no other file.
6. Open a PR to `develop` and tick the checklist. If CI fails, read the message, fix the file and push again.

No fork? Use the "Add a plugin" issue form.

## Template

```toml
name = "Deploy Tools"
repo = "https://github.com/example/deploy-tools"   # the plugin's repository, root URL
kind = "plugin"                                    # plugin | marketplace
path = "."                                         # optional: plugin folder inside the repo; plugins only
install = [
  "claude plugin marketplace add example/deploy-tools",
  "claude plugin install deploy-tools@example-tools",   # leave this line out for a marketplace
]
components = ["skills", "hooks", "mcp"]
category = "services"                              # an id from data/categories.toml; "marketplaces" for a marketplace
blurb = "Deployment commands, a review agent and a status hook."   # what it does, at most 140 characters
maintainer = false                                 # true only if the maintainer of this list makes it
```

`components` values: `skills`, `commands`, `agents`, `hooks`, `mods`, `mcp` (a server process on the user's machine), `mcp-hosted` (a server behind a URL), `lsp`, `monitors`, `bin`, `output-styles`, `themes`, `workflows`.

`install` rules: line 1 adds the repository that holds `.claude-plugin/marketplace.json`; it may differ from `repo`. In line 2, the part after `@` is the `name` inside that file, not the repository name.

## What CI checks

- Only one file under `entries/` changed. `README.md`, `plugins.json`, `data/health.json` and `docs/` are generated.
- Required keys and types, `kind`, `category` and `components` values, and that the file name matches `name`.
- One entry per repository; `repo` is a GitHub repository root.
- The install lines have exactly the documented form.
- The blurb is plain text without rankings or sales words.
- Advisory: `scripts/health.py` looks the entry up on GitHub. It does not fail the PR, but the entry must pass it before the merge.

## Common rejections

- `README.md` or `plugins.json` edited -> remove those changes; they are generated after the merge.
- No `.claude-plugin/plugin.json` -> add a manifest with `name`, or submit the marketplace that lists the plugin.
- The name after `@` differs from `name` in `marketplace.json` -> copy it from the file.
- The marketplace installs the plugin from another repository or folder -> set `repo` and `path` to that place.
- A single skill without a plugin -> submit it to awesome-claude-skills.
- Several plugins from one repository -> one entry with `kind = "marketplace"`.
- No license, or an archived repository -> add a license; archived repositories are not listed.
