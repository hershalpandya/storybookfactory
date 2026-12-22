# Source

Vendored unmodified from https://github.com/mattpocock/skills at commit 6634aff3416b6cd9cc6ac825ab68349096ff35eb, MIT License (see LICENSE). Each `skills/<group>/<name>` directory upstream is `.agents/skills/<name>` here:

- **engineering:** `ask-matt`, `code-review`, `codebase-design`, `diagnosing-bugs`, `domain-modeling`, `grill-with-docs`, `implement`, `implement-spec`, `improve-codebase-architecture`, `pr`, `prototype`, `research`, `retro`, `setup-matt-pocock-skills`, `tdd`, `to-spec`, `to-tickets`, `triage`, `wayfinder`, `wizard`
- **productivity:** `grill-me`, `grilling`, `handoff`, `teach`, `to-questionnaire`, `wait-what`, `writing-for-agents`
- **misc:** `git-guardrails-claude-code`, `migrate-to-shoehorn`, `scaffold-exercises`
- **in-progress:** `claude-handoff`, `ea`, `loop-me`, `perfect-docs`, `setup-ts-deep-modules`, `software-factory`, `writing-beats`, `writing-fragments`, `writing-shape`

Upstream marks the `in-progress` group as beta. `git-guardrails-claude-code` installs a hook only when someone asks for it. `code-review` has the same name as a skill built into Claude Code, so first-party skills link to the file.

## Update

1. Download the new commit into a temporary directory and read the diff against this copy. Skills are instructions that agents follow, so check new commands, hooks and links.
2. Replace each listed directory as a whole. Add new skills, and remove the ones upstream dropped. Stop if a new name matches a first-party skill.
3. Update the commit and the lists above, then run `uv run --locked pytest`.
