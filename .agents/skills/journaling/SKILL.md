---
name: journaling
description: Use while making a storybook to write down what each image call got right and wrong, what the owner corrected and what slowed the run, and at the end of a book to turn that record into toolkit improvements. create-storybook uses it from kickoff to finish.
---

<!-- Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/ -->
# Keep the book journal

The CLI's own journals hold what was sent, what came back, and a pass or fail with free-text evidence. They cannot show how often an edit does what was asked, or which defects recur. The **book journal** records that in fixed fields, so the next improvement rests on evidence from a real book.

It is one file, `WORKSPACE/reports/journal.jsonl`, with one JSON object per line and no blank lines. It is private, because it describes the story's pictures. The orchestrator writes it; reviewers return the fields in their report.

**Write each line right after the event and before the next image call.** Record failures as carefully as successes. Use `null` for anything that does not apply or that nobody looked at. Never fill in a field from memory or from what the prompt asked for.

## `image`: after every image call

One line per call, once it is reviewed or has failed. Include calls made with a subscription tool.

| Field | Write |
| --- | --- |
| `kind`, `date` | `"image"` and the day, as YYYY-MM-DD |
| `edition`, `run`, `attempt` | Edition directory, `edition-gemini` or the art round, and the attempt ID. `run` and `attempt` are `null` for a call the CLI does not record, such as a character drawing made with a subscription tool |
| `slot` | Such as `p04/illustration` or `NAME/profile`. Give each drawing its own name, such as `NAME-front/profile` |
| `provider` | Tool and model, such as `gemini-nano-banana-2.1` or `codex` |
| `call` | `profile` for a reference drawing, `fresh` for a new page picture, `edit` for a change to any existing picture |
| `try` | Count the calls on this slot in this file: 1, 2, 3 and so on |
| `edit_try` | The same count for edits only. `null` unless `call` is `edit` |
| `asked` | One sentence. Edit: the change wanted. Fresh: the action to show. Profile: the subject and view |
| `error` | The provider's error for a failed call. Then `done`, `defects`, `paste_back` and `cut_visible` are `null` |
| `done` | `yes`, `partly` or `no`: does the candidate picture show what was asked? Judge only that, whatever else went wrong |
| `defects` | A list, empty when you looked and found none. See below |
| `paste_back` | `applied`, or `refused: ` and the reason, as the first capture reported it. A later `--region` overwrites it in the CLI. `null` when the edit had no region |
| `region_moves` | How many times the region was moved after the call |
| `cut_visible` | After a paste-back: `true` if you can see the region's border at full size, else `false`. `null` if nothing was ever pasted back |
| `next` | What you decided: `assign`, `register`, `edit`, `redo` (same staging), `restage`, `retry` (after a failed call) or `drop` |
| `kept_defect` | `true` if the picture is used although it has a known defect |

**Which pictures to compare for an edit.** Look at full size, side by side with the parent. The *candidate* is the attempt's `file`. When there is a `provider_image`, look at that too: it is what the model returned, before the paste-back.

Each defect has:

| Field | Write |
| --- | --- |
| `type` | `identity`, `colour-style`, `anatomy`, `text`, `pose-staging`, `prop-set`, `proportion`, `expression-accessory`, `cast-count`, `composition`, `line-work` or `other` |
| `what` | What you see, in one sentence: "her closed eyes are now open" |
| `in` | `provider` if the paste-back removed it, `candidate` if only the candidate has it (such as a visible cut), else `both`. Without a `provider_image`, write `candidate` |
| `side` | For an edit with a region: `inside` or `outside` it |
| `new` | For an edit: `true` if the parent did not have it |
| `blocks` | `true` if the candidate cannot be used because of it. Always `false` for `provider` |
| `cause` | What probably led to it, such as a crowded reference or a vague brief. This is a guess, so keep it out of `what` |

```json
{"kind": "image", "date": "2026-12-23", "edition": "book-edition", "run": "edition-gemini", "attempt": "a1b2", "slot": "p02/illustration", "provider": "gemini-nano-banana-2.1", "call": "edit", "try": 2, "edit_try": 1, "asked": "Pip's kite is plain red", "error": null, "done": "yes", "defects": [{"type": "expression-accessory", "what": "Pip's closed eyes are now open", "in": "provider", "side": "outside", "new": true, "blocks": false, "cause": null}], "paste_back": "applied", "region_moves": 0, "cut_visible": false, "next": "assign", "kept_defect": false}
```

## `owner`: whenever the owner corrects or rejects something

Start at kickoff. Corrections to the story, the text and the cast count as much as corrections to pictures.

| Field | Write |
| --- | --- |
| `kind`, `date` | `"owner"` and the day |
| `step` | The create-storybook step, 1 to 8 |
| `about` | The slot, page, passage or document |
| `said` | The owner's words, as close as you can |
| `changed` | What you changed because of it |
| `new_wish` | `true` for a new idea, `false` if the toolkit or an agent should have caught it earlier |
| `missed_by` | When `new_wish` is `false`: `source-review`, `adaptation-review`, `catalog`, `brief`, `director-review`, `picture-review`, `drift-gate`, `consistency-sweep`, `layout-check` or `none` when no check covers it |

## `snag`: whenever the workflow costs time or a call

Write one when a command failed or misled you, a guide was unclear or wrong, a check passed something bad or refused something good, or you had to work around the toolkit.

| Field | Write |
| --- | --- |
| `kind`, `date`, `step` | As above, with `"snag"` |
| `command` | The command or guide |
| `expected`, `happened` | One sentence each |
| `calls_lost`, `minutes_lost` | Numbers. Minutes may be rough |
| `worked_around` | What got you past it |

## Check the file

Before each stop:

1. Run `python3 -m json.tool --json-lines WORKSPACE/reports/journal.jsonl`. It fails on a line that does not parse.
2. Compare the `image` lines with the CLI: `edition gemini-report` for every edition directory, and `edition art-status` for each art round. Every recorded call needs one line. If one is missing, look at the picture again and write it, with `"late": true`.

## At the end of the book

Write `WORKSPACE/reports/journal-summary.md` with these figures, as counts such as "7 of 9". Leave failed calls out of figures 1 to 4 and give their number. A slot's *first* call or edit is its lowest `try` or `edit_try` that did not fail.

1. **New pictures:** `profile` and `fresh` separately. Calls, how many were `done: yes`, and how many were assigned or registered on the first call.
2. **Edits:** with a region and without separately. Calls, how many first edits were `done: yes`, and how many had a `new` defect: inside the region, outside it, and left in the candidate.
3. **Paste-back:** applied, refused with each reason, saved by moving the region (refused, then a `cut_visible` that is not `null`), and `cut_visible`.
4. **Defects by `type`:** all, those that block, and any `cause` that appears twice or more.
5. **Cost:** page calls per picture in the finished book, and the sum of `cost_estimate_usd` from every edition directory. Subscription calls have a count and no dollars.
6. **Owner corrections** with `new_wish: false`, by `missed_by`.
7. **Snags,** by calls and minutes lost.

Then decide what to improve. One book is a small sample, so treat fewer than 10 edits as a hint only.

| The journal shows | Improve |
| --- | --- |
| Edits often `partly` or `no` | The edit wording. If better wording does not help, propose a masked edit or another model to the owner |
| `new` defects mostly `inside` | Smaller regions and a fuller `--keep` list |
| Paste-back often refused, or `cut_visible` | The region advice, then the blend or its limits in the toolkit |
| One defect type or cause leads on new pictures | The brief, the references or the frozen checks for it |
| The same `missed_by` twice | That check |
| Edits nearly always `yes` with no blocking defect | Nothing. Leave edits alone |

Give the owner the summary and your proposals, in order of calls saved. After their yes, open an issue for each accepted toolkit change, with figures and a synthetic example such as Pip and the Kite. Keep story details, names, pictures and quotes in the private files. In a checkout, copy each recurring cause to `reports/learnings/ERRORS.md` in the private directory, and look there for repeats before the next book.
