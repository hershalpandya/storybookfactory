# Plan format

`docs/PLAN.md` holds the slices that `human-replacement` works through. Write it with the user in a `grill-with-docs` session that covers several slices: `grill-with-docs` records terms and decisions, and this format records the plan. The rest of the file is free: background, phases and known gaps can sit around the slices.

A **slice** is one improvement a user could notice, or one that later slices need, small enough for one spec and a handful of tickets.

```markdown
## Slices

In the order they must happen.

### Slice 3: Export to CSV

- **Status:** designed
- **Delivers:** what works at the end that did not work before.
- **Not included:** what a reader might expect and will not get.
- **Depends on:** Slice 2, or none.
- **Done when:** what someone can do or see that proves it.

## Known gaps

What is wrong or missing and belongs to no slice yet.
```

**Status** is one of `designed`, `in progress (#spec)`, `shipped (#spec)` or `human only`.

An existing plan may keep its own layout, such as a table. Each slice needs at least a name, a status, what it delivers, and a place in the order. The slice's own `grill-with-docs` step settles a missing *Not included* or *Done when*, and writes it into the plan.

In a public repository, the plan is public. Leave private material out of it.
