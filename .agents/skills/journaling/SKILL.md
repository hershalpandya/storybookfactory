---
name: journaling
description: Use while making a storybook to write down what each image call got right and wrong, what the owner corrected and what slowed the run, and at the end of a book to turn that record into toolkit improvements. create-storybook uses it from the first image call to the finish.
---

<!-- Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/ -->
# Keep the book's journal

The CLI already records what was sent and what came back: prompt, inputs, regions, tokens, review decision, `paste_back` and drift. It cannot see whether the picture did what was asked. Write that down here, so the next improvement rests on evidence from a real book instead of a paid test.

The journal is one file, `WORKSPACE/reports/journal.jsonl`, with one JSON object per line. It is private, because it describes the story's pictures. The orchestrator writes it; reviewers return the fields in their report.

**Write each line right after the event and before the next image call.** Record failures and disappointing results as carefully as good ones. Use `null` for something nobody looked at. Never fill in a field from memory or from what the prompt asked for.

## Line 1: `image`, after every image call is reviewed

One line per call, including failed calls and calls made with a subscription tool.

| Field | Write |
| --- | --- |
| `kind`, `date` | `"image"` and the day, as YYYY-MM-DD |
| `journal`, `attempt` | The edition directory or art round, and the attempt ID in it. This links the line to the CLI's own record |
| `slot` | Such as `p04/illustration` or `NAME/profile` |
| `provider` | Tool and model, such as `gemini-nano-banana-2.1` or `codex` |
| `call` | `fresh` for a new picture, `edit` for a change to an existing one |
| `try` | 1 for the first call on this slot, then 2, 3 and so on |
| `asked` | One sentence: for an edit, the change wanted; for a fresh picture, the action it had to show |
| `done` | `yes`, `partly` or `no`: is what was asked visible in the picture? Judge only that, whatever else went wrong |
| `defects` | A list, empty when you looked and found none. See below |
| `cut_visible` | For a pasted-back edit: `true` if you can see the border of the region at full size, else `false`. `null` when nothing was pasted back |
| `next` | `assigned`, `edit`, `redo` (same staging), `restage`, `accepted-with-defect` or `dropped` |

Each defect has:

| Field | Write |
| --- | --- |
| `type` | One of `identity`, `colour-style`, `anatomy`, `text`, `pose-staging`, `prop-set`, `proportion`, `expression-accessory`, `cast-count`, `composition`, `line-work`, `other` |
| `what` | What you see, in one sentence: "her closed eyes are now open" |
| `side` | For an edit: `inside` or `outside` the region. `null` for a fresh picture |
| `new` | For an edit: `true` if the parent did not have it |
| `blocks` | `true` if the picture cannot be used with it |
| `cause` | What probably led to it (a crowded reference, a vague brief, a missing view), or `null`. This is a guess, so keep it apart from `what` |

For an edit, compare two pictures with the parent, side by side at full size. In the attempt, `provider_image` is what the model returned, and `file` is the picture after paste-back. List the defects of `provider_image`, including those outside the region that the paste-back removed: they show how well the model holds a picture still.

```json
{"kind": "image", "date": "2026-12-23", "journal": "book-edition", "attempt": "a1b2", "slot": "p02/illustration", "provider": "gemini-nano-banana-2.1", "call": "edit", "try": 2, "asked": "Pip's kite is plain red", "done": "yes", "defects": [{"type": "expression-accessory", "what": "Pip's closed eyes are now open", "side": "outside", "new": true, "blocks": false, "cause": null}], "cut_visible": false, "next": "assigned"}
```

## Line 2: `owner`, whenever the owner corrects or rejects something

| Field | Write |
| --- | --- |
| `kind`, `date` | `"owner"` and the day |
| `step` | The create-storybook step or stop |
| `about` | The slot, page, passage or document |
| `said` | The owner's words, as close as you can |
| `changed` | What you changed because of it |
| `new_wish` | `true` if it is a new idea, `false` if the toolkit or an agent should have caught it earlier |
| `missed_by` | When `new_wish` is `false`: the check or review that passed it. Otherwise `null` |

## Line 3: `snag`, whenever the workflow costs time or a call

Write one when a command failed or misled you, a guide was unclear or wrong, a check passed something bad or refused something good, or you had to work around the toolkit.

| Field | Write |
| --- | --- |
| `kind`, `date`, `step` | As above, with `"snag"` |
| `command` | The command or guide, without story text |
| `expected`, `happened` | One sentence each |
| `cost` | Image calls lost and rough minutes lost |
| `worked_around` | What got you past it, or `null` |

## Check the file

Before each stop, run `python3 -m json.tool --json-lines JOURNAL` to confirm that every line parses. Then compare the `image` lines with the calls in `edition gemini-report` or `edition art-status`. Each call needs one line. If one is missing, look at the picture again and write it, with `"late": true`.

## At the end of the book

Write `WORKSPACE/reports/journal-summary.md` with these figures, as counts such as "7 of 9":

1. **Fresh pictures:** calls, how many were `done: yes`, and how many were assigned on the first try.
2. **Edits:** calls, how many were `done: yes` on the first edit, and how many had a `new` defect inside the region and outside it.
3. **Paste-back:** applied, refused (with the reasons in `paste_back`), and `cut_visible`.
4. **Defects by `type`,** with the ones that block, and any cause that appears twice or more.
5. **Calls and estimated cost per assigned picture.**
6. **Owner corrections** with `new_wish: false`, by `missed_by`.
7. **Snags,** by calls and minutes lost.

Then decide what to improve. One book is a small sample, so treat fewer than 10 edits as a hint only.

| The journal shows | Improve |
| --- | --- |
| Edits often `partly` or `no` | The edit wording. If better wording does not help, propose a masked edit or another model to the owner |
| `new` defects mostly `inside` | Smaller regions and a fuller `--keep` list |
| Paste-back often refused, or `cut_visible` | The region advice, then the blend or its limits in the toolkit |
| One defect type or cause leads on fresh pictures | The brief, the references or the frozen checks for it |
| The same `missed_by` twice | That check |
| Edits nearly always `yes` with no blocking defect | Nothing. Leave edits alone |

Give the owner the summary and your proposals in order of calls saved. After their yes, open an issue for each accepted toolkit change, with figures and a synthetic example such as Pip and the Kite. Keep story details, names, pictures and quotes in the private journal. In a checkout, `self-improve` covers how a lesson becomes a rule or a check.
