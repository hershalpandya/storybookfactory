# Delivery settings

The shared skills `orchestrate`, `pickup-issue`, `harden` and `human-replacement` read these settings. So does `create-storybook`, for cleanup and the cost log.

## Checks

- While working: the affected test module. Before committing: `uv run --locked pytest`.
- Before pushing: inspect the staged diff and run `uv run --locked pytest tests/test_public_tree.py`, as the [public repository boundary](../OPEN-SOURCE-PREP.md) describes.
- Exercise the change with `uv run --locked storybook`. When the story workflow changes, build the [offline example](../../examples/pip-and-the-kite/README.md) in a fresh directory and look at the PDF pages. Use simulated provider responses.

## Approvals

An independent agent review may approve toolkit code, tests and docs. A person makes every decision that `create-storybook` leaves to a person.

## Stops

- Weakening or removing a human review gate, a privacy check or a budget limit, unless the user asked for that in their own words.
- Sending story material anywhere.

## Paid calls

Every paid or external provider call is a stop: state the provider, the number of calls and the estimated cost. A book run follows the budget its owner approved in `create-storybook`.

## Private material

This repository is public. Private files stay outside it, in the directory `storybook private-dir` prints, which is beside the main checkout and not a Git repository. Working notes go in its `reports/`, books in `books/` and throwaway runs in `trials/`. Give subagents absolute paths there. If a sandbox blocks writing to it, ask the user once, at Go, for access.

Reproduce problems with synthetic examples such as Pip and the Kite. When an issue needs a real project, keep that evidence in `reports/` and describe only the general defect in public.

## Skills for the work

- `create-storybook` and `storybook-image` when the story or image workflow changes. Keep the skill, the docs and the CLI in agreement.
- `security-audit` guidance for untrusted files, provider I/O, credentials and dependencies.

## Labels and releases

- In progress: there is no label, so assign the issue to the user.
- PRs: a matching existing label, such as `bug`, `enhancement` or `documentation`.
- Pushing a `v*` tag or publishing a release is a stop.

## Cost log

USD per provider from the journals, with the number of calls and the budget. Then the plan limits used and the token counts.

## Cleanup

Only this run's own worktree. In the private directory, delete only the `trials/` this run made.

## Harden

- **Severity:** by harm: private story material exposed or money spent without approval, then story files or approvals lost, then a wrong book, then everything else.
- **Safety checks:** human review gates, budget and dispatch gates, the no-fallback rule for providers, write locking and hashes, privacy checks, and refusal to overwrite.
- **Stand-ins:** simulated provider responses. Compare them with the provider's documentation.
- **Change list:** the private directory's `reports/`. Open a neutral issue for each accepted fix. Handle a vulnerability as [SECURITY.md](../../SECURITY.md) says.

## Human replacement

- **Sources of truth:** the guides in `docs/` and `CONTRIBUTING.md`.
- **Invariants:** the code boundaries and working rules in [AGENTS.md](../../AGENTS.md).
- **Out of scope:** making or revising a book. That is `create-storybook`, run with its owner.
- **Human-only:** story decisions, provider accounts and billing, listening to audio, and physical proofs.
