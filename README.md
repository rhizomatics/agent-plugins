# Rhizomatics Agent Plugins

[![managed by hq](https://raw.githubusercontent.com/rhizomatics/hq/main/assets/badge-managed-by-hq.svg)](https://hq.rhizomatics.org.uk/)

Plugin marketplace for [Rhizomatics](https://www.rhizomatics.org.uk) open source tools. Each plugin carries skills that teach a coding agent how to use one of the tools.

## Install

### Claude Code

In [Claude Code](https://claude.com/claude-code), add the marketplace once:

```bash
claude plugin marketplace add rhizomatics/agent-plugins
```

Then install the plugins you want:

```bash
claude plugin install homeassistant-repl@rhizomatics
```

### OpenChamber

In **Settings → Skills → Catalog**, add `rhizomatics/agent-plugins` as a source, then install the skills you want, for every project
or for one.

### OpenCode

Add this to `~/.config/opencode/opencode.json`, or to a project's `opencode.json`. It loads every skill here, with whichever model
you use, and picks up new versions by itself:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://raw.githubusercontent.com/rhizomatics/agent-plugins/main/skills/"]
}
```

### Other agents

For GitHub Copilot, Codex, Cursor, Gemini and more, use the [`skills` CLI](https://skills.sh):

```bash
npx skills add rhizomatics/agent-plugins
```

## Plugins

| Plugin | What it teaches an agent | Source |
| ------ | ------------------------ | ------ |
| `homeassistant-repl` | Running Python against a running Home Assistant with `ha-repl`, for custom component development | [rhizomatics/homeassistant-repl](https://github.com/rhizomatics/homeassistant-repl) |

## Adding a plugin

The plugin lives in the tool's own repo, so its skills are versioned with the code they describe, in a folder of
its own (`plugin/`), so that folder can be submitted to the Claude plugin directory without the tool's code:

1. In the tool's repo, add `plugin/.claude-plugin/plugin.json`, a square `plugin/.claude-plugin/icon.png` and
   `plugin/skills/<name>/SKILL.md`. Keep the folder to Markdown, JSON and images.
2. Add an entry for it to [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) here, with a
   `git-subdir` source: `url` the tool's repo, `path` `plugin`.
3. Run `claude plugin validate .` here and `claude plugin validate plugin` in the tool's repo.

`skills/` holds copies of each plugin's skills, for the agents that need the files here. The
[Sync skills](.github/workflows/sync-skills.yml) workflow updates them daily and when the marketplace changes: never edit them by hand.
