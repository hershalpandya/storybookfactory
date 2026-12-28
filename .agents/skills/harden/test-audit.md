# Test audit

Asks one question of the suite: *if this code broke, would a test notice?* Adapted from OpenClaw's [test-audit](https://github.com/openclaw/openclaw/tree/main/.agents/skills/test-audit) skill (MIT, see [LICENSE-openclaw](LICENSE-openclaw)).

## Before you add a test

For every new or changed test, answer:

1. Which observable behaviour or independent contract does it protect?
2. Which believable bug makes it fail?
3. Why does no existing test catch that? Each contract has one owner, at the highest useful boundary. A second layer needs a risk of its own, such as transport or lifecycle. Prefer a new row in an existing table or shared fixture.
4. Does it need an export, flag, wrapper or hook that no production code calls? Move the test to a real boundary instead.

A regression test fails before the fix, for the intended reason, and passes after it. One test covers the bug: do not repeat it at every layer the bug crossed. A refactor that keeps behaviour should not break it. When one does, check the behaviour before you repair the test.

## Auditing a suite

### 1. Mutate the safety checks

List every check in scope that protects a user or their data: the repo's *Safety checks* setting, plus validation, permissions, limits, refusal to overwrite, and claims such as "verified". Copy the repo to your scratch folder. Remove or invert one check at a time and run the relevant tests.

A mutation that **survives** is a coverage gap. Name the check, the mutation, and the test that would kill it.

*Done when* every listed check is marked killed or survived.

### 2. Mark every test

| Mark | Meaning | Evidence needed |
|------|---------|-----------------|
| Keep | proves a behaviour nothing else proves | none |
| Fix | cannot fail, or proves less than its name says | the change it would miss |
| Merge | proves the same as another test, at a worse seam | the test that keeps the proof |
| Delete | duplicate, or tests code that only tests call | the keeper still kills the mutation with this test removed |

Usual suspects:

- expectations copied from the source or computed by the code under test;
- mocks that supply the answer, and fixtures that claim something the real owner never writes;
- assertions any value passes, and negative tests that pass because of a different guard;
- tests of private helpers or call shapes, and searches of source text;
- production code with no production caller.

Slow or static is not a reason to delete. Keep independent contracts: public APIs, file formats, configuration, migrations, security, packaging, and ordering a user can observe. A test that already fails may have found a real bug: repair the code. Before deleting, read the test, the code it covers, its callers and its history. With evidence missing, keep it. Never aim for a number of deletions.

*Done when* every test in scope has a mark.

### 3. Question the stand-ins

Compare each fake or simulator with the real thing's documentation: errors, exit codes, overwriting, missing or empty input, partial results. A test that passes only because the stand-in is kinder than the real thing proves nothing. Mark what you could not check against the real thing as unverified.

### 4. Time it

Report the slowest tests and their cause, with a fix that keeps every assertion.
