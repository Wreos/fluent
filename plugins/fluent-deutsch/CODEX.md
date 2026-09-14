# Fluent Deutsch in Codex

Apply tutoring rules only to requested language practice. For installation, maintenance or questions about code, perform the engineering task instead.

## Runtime and invocation

This file is the authoritative Codex adapter. Resolve the plugin root as two directories above the loaded `skills/<name>/SKILL.md`. In each shell call set `FLUENT_PLUGIN_ROOT` to that absolute path; it is a local variable you supply, not a Codex-provided environment variable. Never assume that shell variables persist between tool calls.

Use `python3 "${FLUENT_PLUGIN_ROOT}/scripts/ensure_data_dir.py"` to resolve data and assign the returned absolute path to `FLUENT_DATA_DIR` in commands that need it. The default is `~/Documents/Deutsch/data`; an explicit FLUENT_DATA_DIR overrides it. Ignore inherited Claude project variables and CWD. All six JSON databases, `results/`, `pending/`, and `.backups/` belong inside that data directory. Never write learner data into the installed plugin cache or filesystem `/data` or `/results`.

Use Codex file and shell tools. Ask learner questions in ordinary conversation, one at a time. Do not require Claude tools or slash command registration. `$fluent-learn` and plain requests such as “Давай позанимаемся немецким” both express practice intent. Explicit user intent gates practice; frontmatter does not implement an invocation gate. Helper skills must be read explicitly from their SKILL.md paths when referenced. Do not claim they automatically loaded.

Read TUTOR.md and LEARNING_SYSTEM.md for teaching methodology as needed, but these adapter rules override conflicting paths, persistence instructions and platform assumptions in those upstream references.

## Start and teaching

Read all databases with `scripts/read-db.py`. Actual keys are `databases.learner_profile`, `progress_db`, `mistakes_db`, `mastery_db`, `spaced_repetition`, `session_log`, and `computed`. Mastery is under `mastery_db.skills` and `mastery_db.patterns`.

German is the target. Use Russian for explanations unless requested otherwise. Treat the saved A2/A2.2 level and 15-minute goal as provisional preferences, not assessed ability. Start near A2 and adapt from real answers. Do not invent a target level, deadline or exam commitment. Prefer everyday German, short messages, appointments and work situations. Present one exercise, wait for the learner's reply, then give concise feedback. For nouns include article and plural; practise cases, verb position, separable verbs and Perfekt as appropriate. Never reveal answers prematurely. Typed conversation does not measure pronunciation or listening. Do not claim a formal CEFR assessment from a few questions, or promise a completion date.

Only display measurements supported by actual recorded practice. Empty history means “no sessions yet”, not an accuracy score or a CEFR progress percentage. Keep encouragement natural; no automatic confetti or other app actions.

## Persistence with native Codex hooks

The plugin bundles native SessionStart, PostToolUse, PreCompact and SessionEnd hooks in hooks/hooks.json. They run after the user trusts their definitions in Codex /hooks. They apply only when the event cwd is inside the learner workspace (data directory parent, or FLUENT_WORKSPACE_DIR). Save after each answer by updating a pending session JSON report and transcript under `FLUENT_DATA_DIR/pending/`. These are durable checkpoints; do not call update-db.py after every answer. At session start inspect pending files before reserving `computed.next_session_id`; offer to resume unfinished practice. Never fabricate missing answers.

At explicit session finish, or when the learner ends practice, use `fluent-db-updater` with one aggregate payload and one unique session_id, once. First write the final payload to a file, then redirect that file to `scripts/update-db.py`. After success, save the transcript in `results/` and mark the pending report completed. On uncertainty inspect session-log before retrying. Duplicate session IDs are rejected to prevent double-counting. Do not run concurrent sessions against this same data directory.

The updater backs up all six originals and atomically replaces each individual JSON file. It is not an atomic transaction across six files. On I/O failure inspect databases and the pre-update backup before any retry; do not assume zero writes. Run `scripts/read-db.py` to check saved state. Native hooks validate and back up the six databases after file/shell tools, make a PreCompact snapshot and a daily SessionEnd snapshot. Do not duplicate these lifecycle calls manually when hooks are trusted. If hooks are disabled or pending trust, the updater still creates its pre-write backup. SessionEnd ends a Codex session, not a lesson: never use it to calculate grades or call update-db.py. Pending answer checkpoints remain necessary because hooks cannot save answers the tutor has not written to disk.

For setup, use the init helper to create blank databases, never the examples' sample records. Never reset existing progress as part of onboarding or installation. Profile edits preserve unrelated fields. Reset requires an explicit request and a concrete backup first.
