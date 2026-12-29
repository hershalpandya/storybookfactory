<!-- Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/ -->

# Storybook Factory agent instructions

This Python toolkit turns reviewed English transcripts into illustrated French storybooks for CE1 and CP readers. Start with [README.md](README.md) for story setup and [CONTRIBUTING.md](CONTRIBUTING.md) for code, testing, and when to use each skill.

## Working rules

- Keep every private file outside the repository, in the directory `storybook private-dir` prints. A book's recordings, transcripts, references, journals, reviews, notes and outputs go in its own `books/YYYY-MM-short-name/`. Other agent reports, working documents and handoffs go in `reports/` there, and example runs in `trials/`. Create workspaces with `storybook init NAME --workspace`. Keep story details and credentials out of public fixtures, docs, skills and logs. Use synthetic examples such as Pip and the Kite.
- Obtain the owner's authorization before sending story material to an external provider. A back-cover image marked private stays local.
- Use fresh output directories. Keep failed image attempts and their reviews. Record each provider call and capture before reviewing. Report only reviews, image calls, audio checks and physical proofs that occurred.
- Validate current evidence before reusing approval records. Use `check-adaptation`, `check-assets` and the applicable edition or layout preflight.
- Run `uv run --locked pytest` before committing. Update docs for behavior changes and run the offline example when the story workflow changes. Follow the [public repository boundary](docs/OPEN-SOURCE-PREP.md) before pushing.

## Code boundaries

- `store.py` owns storage, hashing, errors and write locking. Import their helpers from there. `private.py` owns the private directory's location and naming rules. `sources.py` owns transcript, story and adaptation reviews.
- `cli.py` wires command modules through `register(subparsers)` and exposes `main(argv=None)`. Use `tests/support.py` for in-process CLI tests and `tests/conftest.py` for shared fixtures. Test modules do not import each other.
- `journal.py` owns attempts and pauses. `generation.py` owns dispatch gates and budget policy. `providers/gemini_http.py` implements the Gemini adapter behind the provider protocol. Avoid automatic provider fallback.
- `edition/` owns versioned editions. Add revision operations to `OPERATIONS` in `edition/revise.py` and document them in [docs/EDITIONS.md](docs/EDITIONS.md). Access older scene-plan projects from edition code through `legacy.export_for_edition`.
- `render.typeset` is the shared typesetting entry point for all workflows. Keep the version in `pyproject.toml`.

## Skills

The skills in `skills-lock.json` are copies from `hershalpandya/skills`. Change them there, never here, then run `npx skills update --source hershalpandya/skills -p -y`. Edit this repository's own skills under `.agents/skills/`. The Claude entry point uses the same directory. `storybook export-workflow` copies the product skills (create-storybook, french-cp-text, storybook-image, journaling and orchestrate), guides, agent entry notes and license notices into a new directory.

- For story work, read [create-storybook](.agents/skills/create-storybook/SKILL.md) first and [storybook-image](.agents/skills/storybook-image/SKILL.md) before image calls. For CP French, use [french-cp-text](.agents/skills/french-cp-text/SKILL.md). Keep the book's record with [journaling](.agents/skills/journaling/SKILL.md). Use [consistency-auditor](.agents/skills/consistency-auditor/SKILL.md) for artwork review.
- To work on a GitHub issue, use [pickup-issue](.agents/skills/pickup-issue/SKILL.md). It and create-storybook share their kickoff, worktree, delegation, cost log and cleanup in [orchestrate](.agents/skills/orchestrate/SKILL.md), which reads this repository's [delivery settings](docs/agents/delivery.md). To review and tighten a range of merged work, use [harden](.agents/skills/harden/SKILL.md). To work through every slice of a plan in `docs/PLAN.md`, use [human-replacement](.agents/skills/human-replacement/SKILL.md), for toolkit code only. A person makes the story decisions listed in the create-storybook skill.
- For tests, use the [test audit](.agents/skills/harden/test-audit.md) in harden. For module boundaries, use [improve-codebase-architecture](.agents/skills/improve-codebase-architecture/SKILL.md). For focused security review, use relevant [security-audit](.agents/skills/security-audit/SKILL.md) guidance.
- Matt Pocock's skills use the [issue tracker](docs/agents/issue-tracker.md), [triage labels](docs/agents/triage-labels.md) and [domain docs](docs/agents/domain.md) settings. Where a shared skill conflicts with this file or a skill of this repository, follow this repository.
- Before removing a worktree, follow the cleanup in [orchestrate](.agents/skills/orchestrate/SKILL.md#4-finish). Removal deletes ignored files without a warning.
- Record story-specific lessons in the private directory's `reports/learnings/`. Suggest an issue for a reusable toolkit lesson, with a synthetic example, and open it after the owner's yes. `.learnings/` holds earlier lessons and their checks.
