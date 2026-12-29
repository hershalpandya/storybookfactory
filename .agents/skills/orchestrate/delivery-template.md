# Delivery settings: template

Copy the block below to `docs/agents/delivery.md` in the repository and fill it in. Keep each setting to a few lines, and link to a document that already states the rule. Leave out a heading that does not apply: [orchestrate](SKILL.md#repo-settings) says what a missing setting means.

```markdown
# Delivery settings

The shared skills orchestrate, pickup-issue, harden and human-replacement read these settings.

## Checks

The commands to run before committing and before merging, and how to exercise a change through its normal entry point.

## Approvals

What an independent agent review may approve after Go, and what only a person may approve.

## Stops

What a run must ask about and wait for, whatever the plan says.

## Paid calls

Which calls cost money, the cap for a run, and what Go already authorizes.

## Private material

What must stay out of issues, PRs, commits and logs, and where it goes instead.

## Skills for the work

This repo's own skills and when to use them.

## Labels and releases

The in-progress label, release-notes labels, and who may tag or publish a release.

## Cost log

What to add to the shared cost log.

## Cleanup

Caches, other worktrees, devices and private folders.

## Harden

- **Severity:** findings ranked by harm, worst first.
- **Safety checks:** what the test audit must mutate.
- **Stand-ins:** fakes and simulators, and what they imitate.
- **Change list:** where it is saved. Default: `docs/audits/`.

## Human replacement

- **Sources of truth:** the documents the proxy answers from, besides `docs/PLAN.md`.
- **Invariants:** what no slice may change.
- **Out of scope:** work that is not code, with the skill that does it.
- **Human-only:** what the run must stop for.
```
