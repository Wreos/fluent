# Fluent Deutsch for Codex

A German-focused Codex adaptation of [m98/fluent](https://github.com/m98/fluent), with the original learning workflows and Python database helpers.

## Start

Install this plugin using a Codex marketplace. Start a new conversation in `~/Documents/Deutsch`, then invoke `$fluent-learn` or request a German lesson in ordinary language. Python 3.9+ and Bash are required; no pip packages are needed.

The twelve skills cover onboarding, mixed practice, review, vocabulary, writing, typed conversation, reading, progress, feedback, session analysis, SM-2, and database updates. Russian explanations are the initial default; change the profile for other preferences. A2/A2.2 is a provisional starting point, not an assessment.

`python3 scripts/init-deutsch.py` creates missing blank databases without overwriting existing files. The default data directory is `~/Documents/Deutsch/data`; `FLUENT_DATA_DIR` overrides it. Existing profiles are preserved. Personal data is never stored in the plugin cache or committed to this repository.

## Native lifecycle hooks

Codex discovers `hooks/hooks.json` from the installed plugin. Review and trust the four definitions using `/hooks` in Codex CLI. New or changed definitions remain inactive until trusted; installation alone does not establish trust.

| Event | Behavior |
|---|---|
| SessionStart | Supplies learner status and due reviews as structured context |
| PostToolUse | Validates the six known JSON databases and rotates backups after Bash or file editing tools |
| PreCompact | Creates the upstream pre-compaction database snapshot |
| SessionEnd | Creates the upstream daily database snapshot |

The small `scripts/codex-hook.py` adapter delegates to the upstream scripts. `session-start.py`, `validate-data.py`, `precompact-backup.sh`, and `session-end.py` retain their upstream implementations. The adapter handles Codex payloads, output and `PLUGIN_ROOT` paths. It scopes events to the learner workspace: the data directory's parent, or `FLUENT_WORKSPACE_DIR` when explicitly configured. Other projects receive no learner context and trigger no backups.

PostToolUse checks the six known files because shell and apply_patch calls do not consistently provide `tool_input.file_path`. It does not interpret or execute text from tool arguments. Validation failures are reported; completed tool writes are not rolled back.

SessionEnd means the end of a Codex conversation, not the end of a lesson. The tutor still writes pending answer checkpoints and calls `update-db.py` once with completed lesson results. Hooks do not grade answers, replay transcripts or invent session updates. The updater creates pre-write backups and rejects duplicate session IDs. Individual file writes are atomic; six-file updates are not one transaction. Avoid simultaneous lessons sharing a database.

## Verification

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

Tests use explicit temporary databases and invoke the exact hook commands, including paths with spaces. They cover all four events, corrupt JSON, unrelated project isolation, backup contents and duplicate session rejection. A separate installed-plugin discovery check should confirm all four definitions appear in Codex `/hooks`.

## Upstream maintenance

This directory lives on the fork's `codex-native-hooks` branch under `plugins/fluent-deutsch/`. The original Claude plugin stays intact at the repository root. Keep `main` aligned with upstream, merge upstream changes into the adaptation branch, then review and test changes before reinstalling. Automated syncing is not configured.

Source attribution and the original commit are in `UPSTREAM.md`; MIT licensing is preserved in `LICENSE`.

Native hook behavior follows [Codex Hooks](https://learn.chatgpt.com/docs/hooks).
