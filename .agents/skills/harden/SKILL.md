---
name: harden
description: "Hardening pass: parallel read-only reviews (architecture, security, tests, standards, spec, docs), merged into one change list, fixed with regression tests, and landed. Use when the user asks to harden the repo or a range of changes, to audit the test suite, or when `human-replacement` finishes a slice."
argument-hint: "Optional scope: a git range or path (default: the whole repo)"
---

# Harden

Find what earlier work got wrong while it is cheap to fix, and land the fixes as one reviewed change.

**Scope** is the git range or path you were given, else the whole repo. Reviewers read any file they need, and report only what the scope adds, breaks or exposes. A bug found outside the scope goes on the change list as **planned**, unless it does the worst harm in the severity order: then it is in scope.

**Settings** are under *Harden* in the repo's `docs/agents/delivery.md`: the severity order, the safety checks, the stand-ins and where the change list goes. Without them, rank by harm to users and their data, and save the change list in `docs/audits/`.

**Subagents are required.** If you cannot start them, stop and say so: reviewing your own work in one context is not this skill.

**Reviewers are read-only.** Each works in its own scratch folder outside the checkout, on a copy when it needs to run or mutate code, with synthetic data and the repo's stand-ins. They use no network, touch no real account, device or user data, and start no agents. Give them linked skills as files to read: a subagent cannot invoke every skill.

To audit only the tests, run step 1, then [test-audit.md](test-audit.md) in place of step 2, then the rest.

## 1. Baseline

Branch off the latest `origin/main`, in a worktree as [orchestrate](../orchestrate/SKILL.md#2-worktree) describes. Run the repo's checks, and note the test count and time.

*Done when* the checks are green, or every failure that was already there is on the change list.

## 2. Review

Spawn one fresh subagent per row, in parallel. Give each the scope, its own ID prefix, its scratch folder, and the report format below.

| ID | Review | Follow |
|----|--------|--------|
| A | Architecture | [improve-codebase-architecture](../improve-codebase-architecture/SKILL.md), as far as the candidate list: explore yourself instead of spawning an agent, and skip its grilling |
| S | Security | [security-audit](../security-audit/SKILL.md). A git range is a diff review; the whole repo is a focused review, unless the user approved the cost of a full audit |
| T | Tests | [test-audit.md](test-audit.md) |
| C | Standards | the Standards axis of [code-review](../code-review/SKILL.md) |
| B | Spec | the Spec axis of `code-review`, against the scope's issues, specs and requirements. Also run the main workflows twice, out of order, and interrupted halfway |
| D | Docs | every command, flag, path, status and safety claim in the docs, checked against the code. `GLOSSARY.md` vocabulary; one home per fact |

Every finding has: ID, severity, `file:line`, the concrete input that goes wrong, evidence (a **repro** that ran, or "from reading"), and the smallest fix.

*Done when* all six reports are in. A missing review is named in the final report, never assumed clean.

## 3. One change list

Reports are leads, not facts. Confirm each finding in the code yourself, merge the ones that share a root cause (keep every ID), and give each merged finding one outcome:

- **fix**: wrong now, and the right behaviour is not in doubt;
- **planned**: a piece of work of its own. Say what it must come before;
- **owner**: changes a requirement, an ADR or agreed behaviour. Write the question and your recommended answer;
- **rejected**: with the reason, so that the next pass does not find it again.

Write the list to `<yyyy-mm>-<scope>.md` in the change-list folder, in the shape of an earlier one if there is one. In a public repo, handle an unfixed vulnerability as `SECURITY.md` says and leave its details out of the list.

*Done when* every ID from every report appears exactly once.

## 4. Fix

Take the fixes in severity order. Each behavioural fix starts from its repro as a **red** test, through the public seam ([tdd](../tdd/SKILL.md)). When two fixes touch the same mechanism, redesign the mechanism once instead of patching it twice.

Add a test for every safety check that a mutation survived. A test that asserts the bug is changed, and the change is explained in the test.

*Done when* every **fix** has a test that fails without it, and the checks are green.

## 5. Plan and docs

Update the docs so that they describe the code as it now is. Put every **planned** and **owner** finding in `docs/PLAN.md`, as a slice (in the order it must happen, in the [plan format](../human-replacement/plan-format.md)) or a known gap. In a repo without a plan file, open an issue for each instead. In a public repo, plan files and issues are public too, so keep an unfixed vulnerability out of both and follow `SECURITY.md`. Record a hard-to-reverse change in an ADR.

*Done when* a reader can tell what is unsafe to do today, and what fixes it.

## 6. Land

Commit. Then get an independent review: a fresh subagent that has not seen this work gets the diff and the change list, tries to break the fixes (random errors and kills at every step, for code that changes user data), and answers `APPROVE` or `REJECT` with findings. Fix what is real, each with a test, and get another review after a `REJECT`.

Open the PR with [pr](../pr/SKILL.md), wait for green CI, and merge if you were told to (a `human-replacement` run counts as told). Then log the cost and clean up as in [orchestrate](../orchestrate/SKILL.md#4-finish).

*Done when* the PR is merged, or is ready and waiting for the user's yes.

## Report

Lead with the worst harm found. Then: the fixes, the planned work, the owner's questions, the link to the change list, and what was **not** checked (partial reviews, real services behind the stand-ins, other platforms).
