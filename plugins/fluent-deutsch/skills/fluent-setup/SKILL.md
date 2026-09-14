---
name: fluent-setup
description: Set up or update the dedicated German learner profile in Codex when the learner explicitly requests onboarding or preference changes. Preserve existing progress.
---

Read `../../CODEX.md` relative to this file first.

Run `python3 "${FLUENT_PLUGIN_ROOT}/scripts/init-deutsch.py"` to create any missing blank databases. It never replaces existing files. Read current state with `scripts/read-db.py`.

German is already selected. Ask only for missing information needed for the next lesson, one question at a time. Explain in Russian by default. Current A2.2 and 15-minute practice preferences are provisional; ask about level if the learner wants assessment, and adapt through exercises. Target level and deadline can stay null until the learner supplies them.

For profile updates, back up the profile and edit only requested fields. Preserve every progress database. Do not use update-db.py for setup; it records completed sessions. Do not copy template example patterns, vocabulary, achievements or sessions into real data. Never report setup as a practice session.

If the learner explicitly requests a reset, explain the actual scope and back up current data before resetting only the six known JSON databases. Preserve backups and transcripts. Otherwise never reset progress.
