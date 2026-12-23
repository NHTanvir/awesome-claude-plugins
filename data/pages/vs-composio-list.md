# awesome-claude-plugins vs the Composio list

[composio-community/awesome-claude-plugins](https://github.com/composio-community/awesome-claude-plugins) keeps example plugin folders in its own repository. Clone it and you can load them at once with `claude --plugin-dir`. Use it to read and copy small examples. Use this list to find a plugin or marketplace that you install from its author.

| | Composio list | this list |
| --- | --- | --- |
| Content | Plugin folders copied into the repo, plus links | Links to each author's repository |
| How to add | Edit the README and copy your folder | Add one file, `entries/<slug>.toml` |
| Install commands | One clone command for the repo | Two exact commands per entry, checked against the marketplace file |
| Runs-code flag | No | Yes, read from the repository |
| License | README badge says MIT, no license file | Each plugin's own license; the list is CC0-1.0 |
| Pull requests merged in 30 days | 0 of 263 pull requests and issues | New list; the target is an answer in 48 hours |
| Machine-readable | No | `plugins.json` |

Numbers were measured on 2026-12-20 and will change. Check the repository before you quote them.
