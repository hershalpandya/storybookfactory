---
name: create-storybook
description: Use when creating, resuming or revising an illustrated storybook with the storybook CLI, from a voice recording or English transcripts through the reviewed story, French adaptation, catalogs, artwork and printed proof. For the image generation and review loop itself, use storybook-image.
---

<!-- Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/ -->
# Create a storybook

Read [Orchestrate](../orchestrate/SKILL.md) first. It covers the kickoff, worktree, delegation, cost log and cleanup. This skill adds the story work and its stops, and works without a repository settings file: the rules below stand in for it.

The order keeps the cost down: words are settled before pictures, and a few pictures before the rest. Paid work starts only from something the owner has approved.

| Step | Ends at |
| --- | --- |
| [1. Kickoff](#1-kickoff) | Go |
| [2. Storyline](#2-storyline) | **Stop 1:** the owner approves the English story |
| [3. Adaptation](#3-adaptation) | **Stop 2:** a competent reader approves the text |
| [4. Catalogs and page plan](#4-catalogs-and-page-plan) | **Stop 3:** the owner approves the cast, props, sets and pages |
| [5. First draft images](#5-first-draft-images) | **Stop 4:** the owner approves the drawings and the look |
| [6. Remaining images](#6-remaining-images) | Every slot assigned and reviewed |
| [7. Proof](#7-proof) | **Stop 5:** the owner approves the book |
| [8. Finish](#8-finish) | Issue closed, private files kept |

## Rules for every step

- **People decide at the stops.** An agent review never counts as the person's answer. An agent never sets a human review field, or signs with a person's name, on its own judgment. Two more decisions always belong to the owner: raising a budget, and resuming after a failed or paused provider call, except for an agent recovery already authorized under `docs/EDITIONS.md`.
- **Report only what happened.** Claim a review, audio check, image call or physical proof only when it took place.
- **Story material stays private.** Keep all of it, with agent notes in `reports/`, in `WORKSPACE`: the absolute path of the book's directory, `books/YYYY-MM-short-name/` in the directory `storybook private-dir` prints. Use the month the book began and a short name in lower-case words joined by hyphens. That directory sits outside the repository, so commits and worktree cleanup never reach it. Give subagents absolute paths there. If a sandbox blocks writing to it, ask the user once, at Go, to give the session access. Send story material to an outside service only after the owner agrees to that service, and keep subagents within the agent service they already agreed to use.
- **One writer.** You run every command that changes the source project, catalogs, edition or journal. The one exception is the subagent making an image call, which records its own attempt while you leave the project alone. Other subagents write drafts and findings to separate files.
- **Keep the book journal.** Follow [Journaling](../journaling/SKILL.md) from kickoff to finish. After each image call, owner correction or snag, write its line before you go on.
- **Language.** Use English for the conversation, instructions and image requests.

Resolve `docs/` paths from the checkout or workflow export root. Run the CLI as `uv run --locked storybook` from the worktree. Below, `SOURCE` is `WORKSPACE/source-review`, `PLANNING` is `WORKSPACE/planning-edition` and `EDITION` is `WORKSPACE/book-edition`.

| Tier | Story tasks |
| --- | --- |
| **Low** | Run `compare`, `check-adaptation`, `edition check`, `edition next` and dry runs and report the output. Inventory catalog entries and existing art. Render set layouts and contact sheets from a finished plan. |
| **Medium** | Draft the reconciled source, the adaptation, the ledger, catalog entries and scene briefs from settled decisions. Compare a draft with its source. Review French wording and pronunciation marks. Carry out one authorized image call. Review captures and page consistency. |
| **Orchestrator** | Talk with the user, settle conflicts between sources, decide staging and scene splits, record director reviews, track the budget, apply revisions and assignments, and assemble the proof. |

Draft scene briefs and review different pages in parallel. Give each reviewer the current revision ID, only the passages or images it needs, and repeat the review if a later revision changes what it checked.

## 1. Kickoff

Ask for whatever the request and saved files leave open:

- New book, or an existing one to [resume](#resume-or-revise)? A new series, or a continuation that reuses an earlier catalog and art?
- The input: a voice recording, or one or more English UTF-8 transcripts?
- The intended reader and the story language. `storybook languages` lists the modules. French CE1 and French CP have guidance, and `test-xx` is only a test fixture. For French, ask the reader's level: CE1, or CP for a child just starting to read. If the language has no module, say it is unsupported.
- Who approves the storyline, and who can judge the adapted text?
- The image provider and the largest amount to spend. Recommend from the cost order in `docs/PROVIDERS.md`: a free tier if the provider has one for images, then a tool the owner already pays for, then the cheapest supported model on a paid key.
- Agreement to send the recording, and the story images and prompts, to each named service.

After Go, open the **tracking issue** in the checkout's GitHub repository, assign it to the user and add this skill's steps as a checklist. The repository is public, so use a neutral title such as "Create a storybook (December 2026)" and leave out the story's title, plot, names, text, art and local paths. Tick the steps as they finish. If the user cannot open issues there, or there is no repository, keep the checklist in `WORKSPACE/progress.md`.

For a new book, run `storybook init YYYY-MM-short-name --workspace`. It creates the workspace in the private directory and prints the path. Read the generated file map and keep to it: recordings in `inputs/recordings/`, transcripts in `inputs/transcripts/`, and drafts, index and metadata in `inputs/drafts/`. Record the issue number, the current step and each approval in `WORKSPACE/progress.md` as you go.

## 2. Storyline

Read `docs/PROJECT-FORMAT.md`.

1. **Transcribe a recording on a paid key only.** It is a personal voice, and free tiers may use what they receive to improve their products. Have the owner confirm that the key's project has billing enabled, since the toolkit cannot tell. Use `storybook transcribe` when `storybook --help` lists it, and follow its guide. Otherwise ask the owner for a transcript.
2. Register each transcript with `storybook register SOURCE FILE`. With two or more, run `storybook compare SOURCE`. The tool does not check a transcript against the audio.
3. Draft the reconciled story-only English JSON. Keep the narrator's voice, events and foreign phrases. Leave out unrelated asides. Cite transcript IDs and locations. Record disputed wording and uncertainty where you find it.
4. Have a fresh reviewer compare the draft with every transcript for omissions, additions and order.

**Stop 1: storyline.** Show the story as an ordered list of events with the full draft, what you left out, and each disputed or uncertain passage as a question. When the owner has checked fidelity, order, omissions and citations and approves, run `storybook review SOURCE DRAFT`.

## 3. Adaptation

Read `docs/LANGUAGE-MODULES.md` and the selected module.

1. Draft the adaptation, linked to the source hash and passages. For `fr-CP`, follow the sibling [french-cp-text](../french-cp-text/SKILL.md) skill to write and mark it.
2. Have a fresh reviewer check fidelity, natural language, reading level, grammar and every pronunciation mark in context, including French silent letters and liaisons.

**Stop 2: adapted text.** Show the text beside its English source with the open language questions. When a competent person approves it, run `storybook approve-adaptation SOURCE DRAFT` and `storybook check-adaptation SOURCE`. Flags and hashes record that approval. They do not certify the language.

## 4. Catalogs and page plan

Read `docs/SCENE-ASSETS.md` and `docs/EDITIONS.md`. Everything in this step is text and local rendering, so it costs no image calls.

1. Build an ordered ledger from source passages to events and pages, and check it for omissions and duplicates.
2. Run `storybook init-catalogs SOURCE`. Define each character and each recurring prop or set element, with its conditions, reference views and visible part counts. Import compatible references from earlier books.
3. Write the edition index and metadata, with a brief for every slot that names a recurring setting or a standalone scene. The offline example has sample input files.
4. Import the index into the planning edition with `storybook edition import PLANNING SOURCE INDEX METADATA`, and run `storybook edition check PLANNING`. Leave out the briefs' `references` to drawings that do not exist yet, because an import refuses a reference that is not registered.
5. Render each recurring setting with `edition set-layout PLANNING ... --stage`.

**Stop 3: catalogs and page plan.** Show each character, prop and set in a few plain lines (looks, clothes, marks, size beside the others), the page-by-page list of text and picture, and the staged layouts. Apply the owner's changes and show those parts again. Done when the owner approves all three.

## 5. First draft images

Read the sibling `storybook-image/SKILL.md`. Make a small batch, because a wrong face or style found here costs a few calls and found later costs the book.

1. Restate the image provider, the calls planned for this step and their cost. For Gemini, set the `generation` policy to only this step's slots, with `max_submissions` just high enough for them. Each edition counts its own submissions, so add up the spend of both editions yourself.
2. Make the character drawings in the planning edition, then the props and sets that need one. `storybook profile-brief` gives the wording. For Gemini, define each drawing with a `missing_root` revision at `image_size` 1K and generate its `KEY/profile` slot.
3. Show the owner the drawings side by side. After their yes, store each one with `storybook register-reference SOURCE`, and run `storybook check-catalogs SOURCE`.
4. Add the `references` to the index and import the book into `EDITION`. References are fixed at import, so register every drawing the book needs first. Stage the layouts again there.
5. Make one pilot page: its illustration and its colouring picture. Choose a page with the main character in a recurring setting.

**Stop 4: first drafts.** This stop has two looks: the drawings before they become references, then the pilot page. Show each with the defects your review found and the spend so far, and ask about likeness, style and mood. After a change, redo only the affected pieces. If a changed drawing is already registered, register the new one and import into a new edition directory. When the owner approves, state the calls and cost expected for the rest, and get a yes to that budget.

## 6. Remaining images

1. Open the remaining slots and raise `max_submissions` to the approved budget. Climb the cost order in `docs/PROVIDERS.md` only when the cheaper rung has failed on that picture.
2. Follow `storybook edition next EDITION`. Before each dry run, use `edition check` and the scene handoff to inspect text fit, staging, visible contact and reference order, and record the director review.
3. Make one call at a time. Give the subagent the slot, provider, submissions left and frozen checks. It makes that single call, captures the result and reports back. You decide on any retry.
4. Have a fresh reviewer check each capture and return the [book journal](../journaling/SKILL.md) fields. Write the line, then assign the picture and record its visual review. A new assignment or revision can reopen dependent reviews.
5. Sweep the finished pages for consistency. In a checkout, use `consistency-auditor`.

Ask the owner before the budget runs out, with the open slots and the amount needed. Done when `edition check` lists no open art slot.

## 7. Proof

Read `docs/BOOK-RENDERING.md` and `docs/BOOK-STANDARD.md`.

1. Run `storybook edition build EDITION --mode reading`. Review every page for consistency, text and illustration fit, shaped annotations and legibility.
2. Record the text layout review, then build with `--final`. Keep `reviewed-text.json` and `proof-report.json` beside the PDFs.

**Stop 5: owner proof.** Give the owner the PDFs. Record their decision as the owner proof for that revision. For a duplex print, use A4 landscape at actual size with short-edge flip. The owner checks a test sheet first, then the print and sewing. Record the physical proof only after that.

## 8. Finish

Follow the finish phase in [Orchestrate](../orchestrate/SKILL.md#4-finish), with these additions:

- **Cost.** Take provider costs from the journals: image figures from `edition gemini-report` or `edition art-status`, and transcription from its saved output. Add calls per accepted picture.
- **Book journal.** Write the summary in [Journaling](../journaling/SKILL.md#at-the-end-of-the-book) and show the owner what it suggests improving.
- **Issue.** The book is never committed, so close the issue by hand once the owner proof is recorded. Leave it open while the owner still wants the physical proof tracked.
- **Toolkit fixes.** If the run changed code, docs or skills, take those through a separate issue and PR (pickup-issue in a checkout) with synthetic examples.
- **Private files.** Keep all of `WORKSPACE`: recordings, transcripts, reviews, catalogs, journals, failed attempts, art, revisions and outputs. None of it is in Git, so this may be the only copy. Check that nothing of the book is in the worktree, then remind the owner to back up the folder. In the private directory, delete only the `trials/` this run made.

## Resume or revise

Read `WORKSPACE/progress.md`, the book journal, the source review, `edition.json`, inventory, journals, current revision and output proof before new work. Run `check-adaptation` and `edition check`, and revisit the dependencies the change report names. Continue at the first step whose stop has no recorded approval. A change to approved work reopens its stop and the later ones that depend on it. Each build writes to a fresh folder, so keep the existing outputs.

For an older `scenes.json` project, use the scene-plan commands in `docs/SCENE-ASSETS.md` and `docs/BOOK-RENDERING.md`, or import it into an edition using `docs/EDITIONS.md`.
