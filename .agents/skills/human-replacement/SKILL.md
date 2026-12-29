---
name: human-replacement
description: "Autonomously drive every remaining slice of docs/PLAN.md as the human proxy: design, spec, tickets, implementation and hardening for each, compacting between slices. For code work only."
disable-model-invocation: true
argument-hint: "Optional slice filter and/or model choices (defaults to all remaining slices in docs/PLAN.md and platform orchestrator defaults)"
---

# Human Replacement

Act as the **top-level orchestrator** and **human proxy** to drive every remaining slice in `docs/PLAN.md` to merged, closed completion. Delegate all design, spec, ticket and code work to **orchestrator-class** subagents. Your role is to control the slice loop, answer subagent questions as the proxy, enforce the repo's invariants, verify completion gates, and compact between slices.

**Settings** below means the repo's `docs/agents/delivery.md`, and mostly its *Human replacement* section: sources of truth, invariants, what is out of scope, and what only a human may do. If that section is missing, stop and ask the user to fill it in from the [template](../orchestrate/delivery-template.md).

## Before you start

**The plan file is a prerequisite.** `docs/PLAN.md` must already hold the slices, written down in a `grill-with-docs` session with the user, in the [plan format](plan-format.md). The user answers that session, never the proxy. If the file is missing, or has no slices you can put in order, stop. Tell the user to run `grill-with-docs` for the plan first, and point to the format.

**Code work only.** This skill builds and changes software. It never creates or revises content that has its own skill and human decisions, such as a game or a storybook. The settings name that work. Leave out a slice, or the part of one, that needs it, and list it for the user in the final report.

## Platform and model selection

Match the runtime you are running in unless the user specifies models in the prompt. Honor any models they choose, for the top-level orchestrator or for Subagents A, B and H and their own subagents, and pass them explicitly on every spawn and handoff. The Low and Medium tiers follow [orchestrate](../orchestrate/SKILL.md#3-delegate).

| Platform | Default orchestrator model (A, B, H) | Subagents and messages | Compaction between slices |
| --- | --- | --- | --- |
| **Claude Code** | Claude Opus (`opus`, high effort); user may override (e.g., `sonnet`) | Agent/Task tool with isolated worktree (`isolation: "worktree"`); resume the same agent ID across the design phase | `claude-handoff` (`claude --bg --model <chosen>`) with checkpoint file; fallback: prompt `/compact` |
| **Antigravity** | `inherit` (or `Gemini Neon (High)` / `Gemini Neon (Medium)` / `pro`) | `invoke_subagent` (`TypeName: "self"`, `Workspace: "share"` or `"branch"`); message the same `conversationId` in the design phase | `conversations` skill (`CreateConversation` with chosen model) + checkpoint; fallback: prompt `/compact` |

`grill-with-docs`, `to-spec` and `to-tickets` can be invoked only by a user. Give subagents the skill files to read and follow, here and wherever a skill cannot be invoked.

## Setup

1. Read the agent instructions, `docs/PLAN.md`, the settings and the sources of truth they name, `GLOSSARY.md`, `docs/adr/`, `docs/agents/issue-tracker.md` and `docs/agents/triage-labels.md`.
2. Confirm the GitHub target with `gh repo view --json nameWithOwner`.
3. If resuming from a checkpoint file, read it first to restore model choices, slice filters and recorded skips, and re-check live GitHub state before acting. Compare open and closed issues with the plan to build the ordered queue of remaining slices. Honor any slice filter. Record human-only and out-of-scope items as skipped for the final report.

## Slice loop

For each remaining slice in plan order, fetch `origin/main` and check whether a spec issue already exists on GitHub, so that an interrupted run resumes at the first unfinished phase.

### Phase A: design, spec and tickets (Subagent A)

Every slice goes through all three skills, in this order. Skip a step only when its result already exists: resume at step 4 if the spec issue exists without sub-issues.

1. **Spawn Subagent A.** Launch one persistent **orchestrator-class** subagent (e.g. role `Slice <N> Architect`) with write and subagent capabilities, in an isolated worktree on a branch from the latest `origin/main`. Reuse the same conversation across steps 2–4, so that the spec and tickets inherit the full design context.
2. **[grill-with-docs](../grill-with-docs/SKILL.md) for this slice.** Ground it in the plan and the domain docs. A ends its turn with each round of questions; answer them under the [proxy decision policy](#proxy-decision-policy) until no design question is open and A confirms the shared understanding.
   - *Done when:* every design branch is resolved, the slice in `docs/PLAN.md` has its scope and done-when, new terms are in `GLOSSARY.md`, and hard-to-reverse trade-offs are in `docs/adr/`. If tracked files changed, have A commit them, open a PR with `pr`, pass CI and merge to `main`, keeping its worktree until step 4 finishes. Then fetch `origin/main`.
3. **[to-spec](../to-spec/SKILL.md) for this slice.** Review A's proposed test seams (prefer the fewest, highest behavioral seams), confirm them, and have A publish the spec issue.
   - *Done when:* `#<spec>` is open on GitHub with label `ready-for-agent`.
4. **[to-tickets](../to-tickets/SKILL.md) for this slice.** Review the breakdown (vertical tracer bullets sized for one fresh context window, minimal accurate blocking edges) until you approve it. Have A publish every ticket in dependency order as a sub-issue of `#<spec>`, with native `blocked_by` edges per `docs/agents/issue-tracker.md`.
   - *Done when:* all sub-issues exist with label `ready-for-agent` and their blocking edges. Retire A and verify its worktree is removed.

### Phase B: ticket loop (Subagent B)

Repeat until `#<spec>` has no open `ready-for-agent` sub-issue left:

1. **Select the first unblocked ticket.** Query the sub-issues of `#<spec>` per `docs/agents/issue-tracker.md` for `state == "open"` and `issue_dependencies_summary.blocked_by == 0`, sorted by issue number. Skip tickets labelled `ready-for-human` and log them for escalation. Check for an open PR or active worktree on the ticket, so that you do not repeat another session's work. If open tickets remain but none is unblocked, halt the slice and report the deadlock.
2. **Spawn a fresh Subagent B** for `#<ticket>`: **orchestrator-class** (e.g. role `Ticket #<ticket> Implementer`), with write and subagent capabilities, in a fresh isolated worktree from the latest `origin/main`.
3. **Run [pickup-issue](../pickup-issue/SKILL.md) with B** on `#<ticket>`.
   - **Before Go:** inspect B's questions and delegation plan. Confirm that bounded work goes to the Low and Medium tiers and that `code-review` and `pr` are included. Answer open questions under the proxy decision policy, then send **Go**.
   - **After Go:** let B work through review, CI, the cost log, merge, closure and cleanup. Answer questions under the policy, and halt at a human-only boundary.
4. **Verify and advance.** Check on GitHub and in Git that `#<ticket>` is closed, its PR is merged into `main`, and B's worktree is gone. If B fails or stalls, retry the ticket once with a fresh B and a summary of what failed. On a second failure, halt and report the exact blocker.

### Phase C: harden the slice (Subagent H)

Once every sub-issue of `#<spec>` is closed, spawn a fresh **orchestrator-class** subagent (e.g. role `Slice <N> Hardener`) with write and subagent capabilities, in an isolated worktree from the latest `origin/main`. Have it run [harden](../harden/SKILL.md) with the slice as its scope: the range from the commit before the slice's first PR to `origin/main`, with `#<spec>` as the spec.

Answer the **owner** questions on its change list under the proxy decision policy; one that changes a requirement goes to the user. H then lands its PR.

- *Done when:* H's PR is merged, its change list is saved, every finding it did not fix is in `docs/PLAN.md` (an unfixed vulnerability in a public repo goes where `SECURITY.md` says), and H's worktree is gone. Re-read the plan: slices H added join the queue in their place. If H fails, retry once with a fresh subagent, then halt and report.

### Close the slice

Post a closing summary on `#<spec>` listing each sub-issue with its merged PR, and the hardening PR with its change list. Close `#<spec>`, mark the slice shipped in `docs/PLAN.md` if no PR has done so, and verify that `git worktree list` shows no leftover worktree of the slice.

### Compact between slices

When at least one slice remains in the queue, compact the top-level orchestrator before starting it, so that old design rounds and ticket logs do not fill the context:

1. **Write a checkpoint** to `$TMPDIR` in the style of `handoff`: timestamp, completed slices with spec and PR numbers, remaining queue, chosen models, and skipped items. Reference issues and repo paths instead of copying their content.
2. **Compact**, in this order of preference:
   - An in-place compaction tool, if the runtime has one: give it the checkpoint and continue the loop.
   - **Claude Code:** `claude-handoff` (`claude --bg --name "human-replacement: <next slice>" --model <chosen>`) seeded with the checkpoint and an instruction to run `human-replacement` on the remaining slices. Then exit this session cleanly.
   - **Antigravity:** the `conversations` skill (`CreateConversation` with `$ANTIGRAVITY_PROJECT_ID`, the chosen model, and a prompt naming the checkpoint and `human-replacement`). Then exit this session cleanly.
   - Otherwise, give the user the checkpoint path and ask them to run `/compact` or start a fresh session from it.

## Proxy decision policy

- **Ground every answer in primary sources:** `docs/PLAN.md`, the settings' sources of truth, `GLOSSARY.md`, `docs/adr/` and `#<spec>`. When they do not settle something important, ask the user.
- **Protect the invariants** in the settings and the ADRs, and use `GLOSSARY.md` vocabulary. Challenge a recommendation that drifts from them. Accept sound defaults decisively to keep momentum.
- **Keep context sparse:** pass pointers (issue numbers, doc paths, commit SHAs) instead of long excerpts.
- **Never answer for the user** on a human-only boundary. Halt and give them a concise decision brief when progress needs:
  - credentials, OAuth setup, physical devices or live accounts;
  - a paid call beyond a budget the user has already approved;
  - an approval the settings reserve for a person, or a change that weakens one;
  - weakening or removing a review gate, a privacy check, a safety check or a budget limit, even when a spec or ticket says so;
  - sending private material anywhere;
  - a release or a `v*` tag;
  - an irreversible change of scope or product that the docs do not settle;
  - a `ready-for-human` ticket, or a ticket that failed twice;
  - anything else the settings list.

## Finish

Done when every remaining slice in scope has its spec and all sub-issues closed and merged to `main`, and has been hardened, or an explicit human-only blocker is reported.

Report:

- slices completed: spec, closed sub-issues, merged PRs, hardening PR and change list, docs PRs;
- skipped work: human-only items, and content that needs its own skill;
- active escalations;
- the final `git worktree list` cleanup status.
