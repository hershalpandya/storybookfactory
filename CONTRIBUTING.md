# Contributing to Storybook Factory

## Develop from a checkout

Install [uv](https://docs.astral.sh/uv/) and use Python 3.11 or newer. From the repository root:

```sh
uv sync --locked
uv run --locked storybook --help
uv run --locked pytest
```

The tests use temporary projects and simulated provider responses. You can run them after dependency setup with provider keys unset. To verify a workflow change, run the affected test module and build the [offline example](examples/pip-and-the-kite/README.md). CI tests Python 3.11 and 3.14 and scans dependencies. When changing dependencies, update `uv.lock` and verify the locked sync in the same PR.

Keep private files outside the repository, in the directory `uv run --locked storybook private-dir` prints: books in `books/`, agent reports and work notes in `reports/`, and example runs in `trials/`.

## Find the right code

| Location | Responsibility |
| --- | --- |
| `src/storybook_toolkit/cli.py` | Wire CLI subcommands to their command modules |
| `src/storybook_toolkit/sources.py`, `catalog.py`, `world.py` | Reviewed source, adaptation, shared reference catalogs and continuity |
| `src/storybook_toolkit/edition/`, `legacy/` | Versioned editions and older scene-plan projects |
| `src/storybook_toolkit/generation.py`, `journal.py`, `providers/` | Provider policy, attempt records and network adapters |
| `src/storybook_toolkit/picture_pages.py`, `book_text.py`, `transcribe.py`, `french.py` | Text inside pictures with the print-and-sew file, two-language page text, recordings and French checks |
| `src/storybook_toolkit/store.py`, `render.py` | Storage, shared typesetting and PDF output |
| `tests/`, `examples/`, `docs/` | Regression tests, the runnable sample, and reference material |

Use the shared fixtures in `tests/conftest.py`. Exercise CLI behavior through `tests/support.py` and keep real subprocess tests for entry-point contracts. Use neutral fixtures and inspect observable outputs such as exit codes, manifests and PDFs. When a bug needs a test, first reproduce it at the closest public boundary and verify that the test fails for the expected reason.

## Use skills during development

Read [AGENTS.md](AGENTS.md) at the start. Open the applicable skill before starting that kind of work.

| When | Skill and expected output |
| --- | --- |
| Pick up a GitHub issue | [Pickup issue](.agents/skills/pickup-issue/SKILL.md). Agree on the decisions and delegation plan, then carry the issue through review, tests, merge and closure. |
| Change behavior or review a test | [Test audit](.agents/skills/harden/test-audit.md). Identify the independent contract and a regression the test catches. Use the pytest commands above for proof. |
| Diagnose a hard bug or flaky test | [Diagnosing bugs](.agents/skills/diagnosing-bugs/SKILL.md). Use its reproduce-and-minimize steps to build a repeatable local check, then review new test coverage with the test audit. |
| Tighten a range of merged work | [Harden](.agents/skills/harden/SKILL.md). Review it from six sides, then fix what is real. |
| Work through a plan of several slices | [Human replacement](.agents/skills/human-replacement/SKILL.md). Toolkit code only. The slices are written down first in `docs/PLAN.md`. |
| Review the module structure | [Improve codebase architecture](.agents/skills/improve-codebase-architecture/SKILL.md). Identify where a simpler interface would help callers or tests before changing a boundary. |
| Change untrusted file handling, provider I/O or credentials | [Cloudflare security-audit](.agents/skills/security-audit/SKILL.md). Use the relevant review guidance and save audit reports under the private directory's `reports/`. |
| Work on a book or illustration round | [Create storybook](.agents/skills/create-storybook/SKILL.md) for source through proof and [storybook-image](.agents/skills/storybook-image/SKILL.md) for provider calls and review. |
| Record what worked and failed while making a book | [Journaling](.agents/skills/journaling/SKILL.md). Write one line per image call, owner correction and snag in the private directory, then summarize what to improve. |
| Write or mark French for a CP reader | [French CP text](.agents/skills/french-cp-text/SKILL.md). Decodable text with syllables, silent letters and liaisons marked for a person to approve. |
| Audit artwork | [Consistency auditor](.agents/skills/consistency-auditor/SKILL.md) to log observed defects. Suggest an issue for a cause that repeats. |

The pickup-issue and create-storybook skills share their start, delegation and finish in [orchestrate](.agents/skills/orchestrate/SKILL.md), with this repository's settings in [docs/agents/delivery.md](docs/agents/delivery.md).

The skills in `skills-lock.json` are unmodified copies from `hershalpandya/skills`, which also holds the pinned Matt Pocock and Cloudflare skills. Change them there. `npx skills check` shows what is out of date or edited here, and `npx skills update --source hershalpandya/skills -p -y` updates them. Updating needs access to that private repository; using the skills does not.

## Open a pull request

1. Update the example or reference docs if a command, file format or output layout changes.
2. Run `uv run --locked pytest` and inspect the staged files for private material. See the [public repository boundary](docs/OPEN-SOURCE-PREP.md).
3. Describe the behavior change and verification in the PR. Use `gh pr checks --watch` to follow CI and `gh run view RUN_ID --log-failed` for failure details.
