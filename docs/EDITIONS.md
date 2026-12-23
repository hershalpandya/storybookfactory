# Transcript-to-book editions

The toolkit starts from UTF-8 transcripts. The editor reconciles their wording and authors the event and visual briefs. The software preserves evidence, checks continuity and dependencies, assembles proofs, and gates production export.

## Start a book

```sh
storybook init BOOK/source
storybook register BOOK/source transcript-a.txt
storybook register BOOK/source transcript-b.txt
storybook compare BOOK/source
storybook review BOOK/source reconciled.json
storybook approve-adaptation BOOK/source french.json
storybook init-catalogs BOOK/source
storybook import-catalog-entry BOOK/source BOOK/previous characters lead
storybook edition import BOOK/edition BOOK/source edition-index.json metadata.json
storybook edition check BOOK/edition
storybook edition build BOOK/edition BOOK/edition/preview
```

`BOOK` stands for a directory outside any Git repository. All example project paths contain private material. The final two commands use the same frozen edition and typography as release. You can use the existing projects, source review, adaptation, root reference, catalog transfer, and asset commands without migrating them. Keep the old project available if it is the source of an import. Repeat the identical import to verify that the original revision is still present. Reimports preserve any newer active revision.

The private JSON import index contains ordered `events`, `pages` and `covers`, and optionally a `world` and a Gemini `generation` policy. The layout uses the packaged shaped Marelle 2 font, or a font from `--font`. Metadata follows [book rendering](BOOK-RENDERING.md). The edition copies source, transcript, adaptation, font and image bytes into content-addressed project-local files. `edition.json` identifies the active revision and `revisions/` holds historical manifests.

- Define each event with an `id`, `actor`, `action`, `speaker` and zero-based `source_passages`. Preserve disputed transcript readings and the editor's decision in the matching reviewed source passage. The reviewed-text export includes this evidence for each event.
- Define each story page with a stable `id`, ordered `events`, `text`, `annotations` and `art`. Annotation offsets are zero-based Unicode character offsets on the page text. Include the linked character as `target` in a sounded liaison. A `fr-CP` page also needs a `syllable` mark for each written syllable; see [French CP](LANGUAGE-MODULES.md#french-cp). Every event must appear exactly once in story order.
- Supply `art.illustration` and `art.colouring` as separate objects with a `disposition` (`reuse`, `edit`, `new` or `unresolved`), `reason` and `brief`. Each brief needs an English `description`, an optional ordered `references` array of keys such as `characters/lead/summer/front`, and optional camera, movement, prop and blocking details. Give the colouring artwork its own pose and roster. Use `file` relative to the source project, `registered_page` to copy the corresponding asset from its registry, or leave it unassigned. Covers are keyed by `front` and `back`. Each has an `id`, the matching `role` and one illustration slot.
- Import qualifying series references with `import-catalog-entry` before building the index. Use the top-level `roots` map to add descriptive metadata keyed by catalog/subject/state/view, for example location, pose and crop. Use `permitted_uses` to restrict references. Include optional `comparison_references` on a brief to bind ordered existing art across pages. Each item specifies `page`, optional `kind` and a description of its `role`.
- Use [world declarations](WORLD-TIMELINE.md) for positions and continuity. A scene can track `transfers` with `item`, `from`, `to` and `reason` for an item declared in `initial_custody`. Transfers occur after the scene's movements and require a shared zone. Add a `required_custody` assertion when a scene depends on a delivery. Use named events and private data for locations, mechanisms and all story-specific facts.
- To import an independently reviewed adaptation for an owner proof, provide its project-relative `adaptation` path, `adaptation_sha256` and `language_reviewer_role`. Record the source approval separately. Carry the language artifact's real `human_approved` value and review identity.

References are fixed at import, and an import refuses a reference that is not registered. When a book's characters still have to be drawn, import a planning edition without those references into its own directory. Stage layouts and make the drawings there with `missing_root` definitions, store the approved drawings with `register-reference`, then import the book into a new directory. Each edition counts its own submissions.

The [offline example](../examples/pip-and-the-kite/README.md) shows how the source, edition and output directories fit together.

## Revise and review

```sh
storybook edition revise BOOK/edition operations.json
storybook scene-handoff BOOK/edition --page first --kind illustration
storybook image-checklist BOOK/edition first illustration candidate.png
storybook edition review BOOK/edition first/illustration --revision REVISION \
  --role visual --reviewer 'Review name' --decision approved --evidence 'Observed features'
storybook edition review BOOK/edition text --revision REVISION \
  --role independent-ai --reviewer 'Review name' --decision approved --evidence 'Checked wording, marks and shaped layout'
storybook edition build BOOK/edition BOOK/edition/release --final
```

A revision file contains the current `revision` digest, an `editor`, a `reason`, and ordered `operations`. Use `text` with `page`, `text` and `annotations`. Wording changes either supply new `briefs` or explain the unchanged visual meaning with `editorial_reason`. Use `root` with a root key, replacement `file` relative to the operation file, and review `evidence`. Every `file` an operation names must be a relative path that stays inside the edition directory or the operation file's own folder; absolute paths and `../` escapes are refused, so a revision file received from someone else cannot pull other files into the edition or into a provider request. Use `stage` to replace one slot brief, and `assign` with `page`, `kind`, `file`, `disposition` and `reason` after resolving an image.

Use `split` with the original `page` and two `parts`, each with `id`, `events`, `offset` and distinct `briefs` for both slot kinds. The first offset marks the end of the first part, and the second offset marks the start of the second part after any separating whitespace. Retain the original first-page ID. `carry` can list a still-relevant artwork kind in one split part. Use `merge` with `page`, the next page ID in `with`, the combined `text`, `annotations` and slot `briefs`. Use `reorder` with `pages` and, when the editor has deliberately changed event order, `event_order`. Use `unassign` with `page`, `kind` and a `reason` to start one slot again from its brief; the old image stays in `content/`. `layout` sets `keep_french_punctuation`; `generation` sets the Gemini policy; `missing_root` defines a reference sheet from source crops. Each operation is one function in the `OPERATIONS` table of `storybook_toolkit/edition/revise.py`. Include a corrected top-level `world` when operation changes affect transitions, visibility or page IDs.

An annotation update reopens text layout and owner proof review. For edits to art inputs the change report identifies the affected slots, comparison references and previous decisions. You can use role `director` to sign off the scene packet before any provider call. Use a named visual reviewer to observe actual pixels at use size. Record the owner's PDF decision separately with `edition review ... owner-proof --role owner` and the edition revision.

Run `storybook edition build EDITION --mode reading` to use the default output
location. A workspace writes each build to a dated folder in `outputs/previews/`
or, with `--final`, `outputs/final/`. A standalone edition has its own
`outputs/` directory. The build prints the folder path and includes a short
revision ID in its name. Pass a new output path as the second argument to
choose a different location. Keep cast sheets and rendered layout references
under `book-edition/artwork-preparation/` when they are part of a workspace.

The release gate requires every art slot to have a resolved, verified, uniquely assigned image and a current visual approval. It also requires a current text layout approval. The build writes reading and five print variants (`--mode` selects some), reviewed text and a proof report. An odd duplex edition adds an explicit reverse side before the back cover. Owner proof and actual physical print and sewing status are separately verifiable.

## Gemini dispatch

To choose the provider and store an API key, or to use a subscription tool such as Codex instead, see [Providers](PROVIDERS.md) and run `storybook provider status PROJECT`.

Google Gemini is the image provider for editions. The only implemented API model is `gemini-nano-banana-2.1`, chosen for cost: it has the lowest standard per-image price at both 1K and 2K. Nano Banana 2 Lite matches it at 1K but has no 2K output, and Nano Banana Pro costs several times more. Using one model for every slot also keeps the style consistent. The edition's `generation` object supplies this `model`, the allowed `slots` and a lifetime `max_submissions` ceiling. Set it at import, or later with a revision operation such as `{"op": "generation", "model": "gemini-nano-banana-2.1", "slots": ["p18/illustration", "p20/colouring"], "max_submissions": 8}`. Slots are story pages and the front cover (`cover/illustration`); the private back cover is refused. The ceiling counts every submission in the edition's Gemini journal, so it must exceed the number already made. `storybook edition gemini PROJECT PAGE/illustration --dry-run` lists the ordered inputs, roles, output dimensions and budget. Use `gemini-probe` to check local environment or Keychain credential presence. An authenticated request is a separate step. Use `GEMINI_API_KEY` or the macOS login Keychain service `Storybook Toolkit Gemini API` (override the name with `STORYBOOK_KEYCHAIN_SERVICE`), account `storybook`; see [providers](PROVIDERS.md). Store the key privately.

The paid call requires current director approval. Results are recorded under `generation-runs/edition-gemini/`. Check a captured attempt's actual art, then record `gemini-quality PROJECT ATTEMPT pass|localized|unusable --reviewer NAME --seconds SECONDS --evidence OBSERVATIONS`. Use `assign` with `attempt` to promote a current passing capture. The disposition defaults to `reuse`. Record the separate edition visual review. A localized defect permits one edit with `--parent ATTEMPT --edit 'the one change' --keep 'a nearby thing' --region x0,y0,x1,y1`. The edit request holds the change, the `--keep` list and an instruction to leave everything else the same. It leaves out the scene brief, which describes a whole picture to draw. Stop and record the owner's decision after provider or quality failures. Use `gemini-resume` with owner and reconciliation evidence for a paused journal only after the condition has been resolved. Ambiguous submissions require billing/provider reconciliation before further dispatch. The adapter has one provider and performs no automatic retry. Rerunning an identical packet after a failed attempt makes no call until the owner releases it: `gemini-resume PROJECT --owner NAME --evidence TEXT --resubmit ATTEMPT` works whether or not the journal is paused, and each release allows one resend.

Wire format: Google accepts only `image/jpeg` output, so the adapter requests JPEG and converts the decoded pixels to PNG for intake; the attempt's `provider_output` records the JPEG digest. PNG inputs travel as JPEG quality 92 (`wire_encoding` in the packet) to stay under the 20 MB inline limit; the journal still hashes the stored PNG. If a response breaks mid-stream, the adapter reads the interaction id from the partial body and fetches the stored interaction by id, which makes no new generation; otherwise the attempt stays ambiguous with that id recorded.

Edit controls, from Google's documentation as checked 23 December 2026. None has been measured with this toolkit, and the adapter sends none of them. The wording of the edit request follows Google's advice and is also unmeasured.

| Control | What Google documents |
| --- | --- |
| Pixel mask | `gemini-nano-banana-3` only: a PNG the size of the base image, white where the edit may change it. Google documents no mask for the supported `gemini-nano-banana-2.1`, so `--region` does not limit what the model changes. The toolkit uses it afterwards, for the paste-back and the drift gate. |
| `seed` | In the API's general settings. Its effect on image output is not documented. |
| `thinking_level` | `minimal`, `medium` (default) or `high` on both models. Thinking tokens are billed. |
| `previous_interaction_id` | Continues a stored interaction. Google recommends multi-turn conversation for iterating on an image; its image examples use `gemini-nano-banana-3`. |
| Reference roles | No field beyond the mask feature's `base_image` and `mask`. The packet states roles in the prompt. |

Current reference and price basis as checked 23 December 2026. A maximum of 14 inputs, with up to four character and ten object references, includes the edit parent in the total. Standard image output for the selected model is approximately $0.0336 at 1K and $0.0504 at 2K; the adapter requests 2K for illustrations and 1K for colouring and profiles. Inputs (about $1.50 per million tokens) and thinking ($7.50) are separate, so attach only the references a slot needs. Google's Batch API costs about half but returns results asynchronously and is not implemented. Retries cost far more than resolution, so the frozen checks and one-edit limit are the main cost controls. The private back-cover image is excluded from requests. [Google image generation](https://ai.google.dev/gemini-api/docs/image-generation) · [Interactions API](https://ai.google.dev/api/interactions-api) · [Google pricing](https://ai.google.dev/gemini-api/docs/pricing).

Use a `layout` revision operation with `keep_french_punctuation: true` to
keep French punctuation and guillemets with the adjoining words. Imported proofs
retain their original wrapping until that option is selected. A `fr-CP` import
selects it, with the CP type size and line height.

Use `storybook edition gemini-report PROJECT` to inspect submissions,
first-submission and first-delivered-image passes, timed reviews, and pause
status. Use provider usage and billing to reconcile actual monetary cost.

## Run a small, reviewed image round

For an explicitly authorized tool that an agent operates outside the CLI,
freeze a small round with `edition art-round PROJECT RUN ROUND.json`. The
round defines `provider`, `objective`, `slots` and a submission `limit`.
Use `edition art-start PROJECT RUN PAGE/KIND SHOT.json` immediately before a
call. The shot records the exact `prompt`, ordered local `inputs` with
`file`, `sha256` and `role`, and a `checks` map with specific visible
criteria. Include the edited parent as the first attachment when applicable.

Use `art-capture PROJECT RUN ATTEMPT --file OUTPUT.png` for the returned file.
Then give `art-review PROJECT RUN ATTEMPT OBSERVATIONS.json` the reviewer
name and `criteria` with one `decision` and observed `evidence` per frozen
check. Close with `art-close PROJECT RUN --lessons TEXT` before planning the
next round. For passing attempts, an edition `assign` operation can use the
`round` and `attempt` fields together. Check the artwork again in context
and record its edition visual approval.

### Preserve recurring visual checks

Put required visible expectations in the slot brief under
`visual_checks`, keyed by stable criterion IDs. A round shot can add checks
without replacing existing ones. Use `art-start --dry-run` to inspect the
merged rubric, provider input order, local comparison art and print slot
before reserving an attempt. The dry run uses no submission.

Reviewers can log `uncertain` when pixels do not establish a feature. A
`repair` with `region`, `instruction` and the exact blocking `criteria`
records several observations that one local edit can address. For a targeted
shot, use `edit_parent` with its previous `round` and `attempt`. The parent
must be first in `inputs`. Its complete rubric survives the edit, including
checks that already passed. An unsuccessful targeted edit requires new
staging before trying a fresh composition.

Use `edition art-status PROJECT RUN` to recover after an interruption. It
shows the frozen and current revisions, remaining reservations, candidate
digests, comparison references, review observations and the next action for
each attempt. Add `--attempt ID` to retrieve one record. Resolve a pending
transfer or review before scheduling another image. This command is read-only.

Rebuild a prior proof without changing the active edition with
`storybook edition build PROJECT NEW_OUTPUT --revision REVISION`. Add
`--reading-only` when you need only the reading PDF. The proof report in
each output directory records the revision used for that build.

## Plan v2 consistency tools

These guarantees run locally and make no provider call.

- **Policy switches.** The `generation` revision operation accepts `max_inputs` (input budget per call; 5 recommended), `strict_references` (refuse a dispatch whose reference is a scene shared by three or more subjects), `drift_max` (largest share of pixels an edit may change outside its target, e.g. `0.01`), `checks` (`text`, `colouring`: add these findings to `edition check` and the release gate) and `max_failures_per_slot` (pause only when one slot keeps failing, instead of on every unusable image).
- **Checks from the text.** `storybook edition textspec PROJECT [--page ID]` lists checks for characters and elements declared in the edition's `textspec.json`. A brief satisfies a requirement with a `visual_checks` entry of the same ID or waives it in `text_exemptions` with a reason. See [project vocabulary](#project-vocabulary-and-relationships).
- **Cast sheets.** `storybook edition cast-sheet PROJECT OUT.png --root KEY=HEIGHT ...` places clean single-subject references left to right on white. Attach it to a brief as `layout_reference` (`file`, `role`); it tells the model exactly who is on the page, in order and at relative scale.
- **Reference sheets.** A `missing_root` revision operation defines a `KEY/profile` call with `sources` (crops), `prompt`, `aspect_ratio` and `image_size`: for example four characters isolated on white in one 2K call, or five colouring outlines in a grid. `storybook edition split-sheet PROJECT ATTEMPT OUTDIR --rows p01,p02,p03 --rows p04,p05` cuts a passed outline sheet into one page image per subject and reports each page's colouring metrics.
- **Drift gate.** An edit (`--parent ATTEMPT` or `--parent assigned`) sends only the image being edited and declares its target with `--region x0,y0,x1,y1` (fractions, repeatable). The region is required when the policy sets `drift_max`. When the policy sets `drift_max`, `gemini-quality ... pass` measures the parent against the result and refuses the pass if more than `drift_max` of the pixels outside the targets changed, or if any small cell outside them changed a lot (a hotspot around a small element), or if the average colour of a cell moved (such as a pale wash that disappeared). `storybook edition ab PROJECT BEFORE AFTER --region ...` runs the same checks on any two files. A faint tint over the whole page or a very small feature can still pass, so compare the two pictures by eye as well.
- **Paste-back.** When an edit with a `--region` is captured, the toolkit puts only the target regions into the parent, before anyone reviews it. Every pixel outside them is then the parent's own, and the result has the parent's size. The attempt's `file` is the combined picture; `provider_image` keeps what the provider returned, and the drift gate still measures that. The paste-back is refused when the cut would show: the edit moved the rest of the picture, its change continues past a region's border, or there is too little detail outside the regions to check. The provider's picture then stays the candidate and `paste_back` in the attempt gives the reason. Draw the region around the whole effect, including shadows and light. To move the region of an unreviewed edit, run the same command with the new `--region`: it repeats the paste-back without a provider call. A policy with `drift_max` refuses this, because its gate judges the region declared before the call. An edit without a region is not pasted back.
- **Colouring checks.** Flat grey or shaded areas (more than 2% of the page) and stroke widths outside 4-8 px at 1000 px wide are reported for colouring slots.
- **Recovery without the owner.** If a response breaks and the journal pauses with an interaction id, `storybook edition gemini-readback PROJECT` reads the stored result back by id (no new generation), and `gemini-resume PROJECT --agent --owner NAME --evidence TEXT` records it as an agent recovery under the owner's standing authorization.
- **Following the book.** `storybook edition next PROJECT` prints the single next action (review a capture, edit, assign, generate, book sweep). `storybook edition sheets PROJECT OUT.jpg [--kind colouring]` makes a contact sheet of every page. `storybook edition scorecard PROJECT [--issues LEDGER.json]` reports calls, passes, edits, drift rejects, estimated cost per assigned slot, model versions, owner resumptions and agent recoveries.

## Project vocabulary and relationships

Put `textspec.json` beside `edition.json` to specify what the text checks should
recognize. Vocabulary comes from this file. Exact counts use supported French
number words next to the noun, with support for common intervening adjectives.
Punctuation between the number and noun breaks the match.

```json
{
  "words": {"salle": ["room", ["room"]], "rideaux": ["curtain", ["curtain-a", "curtain-b"]]},
  "plural_forms": ["rideaux"],
  "named": [["camille", "character-a"]],
  "contacts": [["touch(e|ent) le mur", "the character touches the wall"]],
  "occupied_zones": {"room": "interior"}
}
```

- Each word maps to a check group and corresponding catalog IDs. Add the forms
  that occur in the edition. Declare irregular plurals in `plural_forms`.
- `named` and `contacts` use regular expressions on lowercase, accent-folded text.
  Names produce `text-named-ID` checks. Contacts produce `text-contact-N` checks
  in declaration order.
- `occupied_zones` maps an element ID to a zone in `world.initial_occupancy`.
  A check is generated when text mentions that element or the brief references it.
- For an older edition, bring its vocabulary, contacts and occupied zones into
  `textspec.json`, then compare `edition textspec` with its saved visual checks.

## Set plans and rendered layouts

For new editions, declare every story illustration before the first fresh scene
submission. Put `"setting": "garden"` in each illustration brief for the same
recurring setting, even when two pages use the same camera. For a one-off scene,
use `"standalone_reason": "This setting appears only on this page."` Review
every declaration together. Use a `stage` revision operation to update an
imported brief. Existing editions can adopt the gate by classifying their scenes.
Draft previews can build before this preflight is complete.

Keep one plan at `set-plans/SETTING.json` inside the edition, where `SETTING`
is the ID declared in the brief. Coordinates are in metres with x east, z north
and y up.

- `objects`: a map from story element IDs to geometry. Use `ground` with x and z
  ranges, `box` with x, z, width, depth and height, `sphere` with x, y, z and radius,
  or `polygon` with three or more `[x, y, z]` vertices. A `group` combines solid
  shapes in a `parts` list. Older plans with specialized shape names can model
  the same elements using groups.
- Give each element a `label`, `facts` and, if useful, a `count` expectation.
  Use `fixture: true` for order and placement checks. Set `describe: false`
  to keep an element out of the left-to-right sentence and use `visible_note`
  for an extra statement when it is visible. Derived checks and descriptions
  use the pixels visible after foreground elements are rendered.
- `actors`: one coloured block per character or moving element. Set `width`,
  `height`, `colour`, `label` and `colour_name`.
- `shots`: one entry per page, with a `camera` and positions for
  the characters. The camera accepts `pos` ([x, y, z]), `yaw` (degrees,
  with 0 looking north), `fov` and `pitch`. A character position is
  `[x, z]` or `[x, z, y]`.

```sh
P=PATH/TO/BOOK
storybook edition set-layout "$P/book-edition" set-plans/setting.json page-id \
  "$P/book-edition/artwork-preparation/layout-page-id" --stage
```

This renders the 2D perspective PNG locally and stages it in a revision.
Repeat for each page with a fresh output directory. With `--top` images
from inside the edition, it stages a composed `sheet.png` instead. The
generated `derived.json` shows what is visible, the layout sentence and the
checks. Without `--stage`, the command renders a local preview only.

Inspect the layouts beside the story beats. Check camera direction, fixture
count and order, and planned actor visibility. Add authored `visual_checks`
for exact actions and details such as a partly hidden prop. Keep those checks
observable from the framing. During review use `storybook image-checklist`
and inspect the actual capture, including close crops for ambiguous details.
Use the layout for composition and comparison images for identities and style.

Run `edition check` or `edition next` and inspect the dry-run packet. A fresh
scene submission for a recurring setting requires the staged layout in the
packet. When using `art-start`, put the exact staged file and SHA in the shot's
`inputs`, use its role and include the derived sentence in the prompt. Stage all planned
layouts before opening an external art round, which is tied to its starting
revision. When a
shared plan changes, re-render and restage its pages before dispatching them.
The existing layout step in [Pip and the Kite](../examples/pip-and-the-kite/README.md)
is an offline example.

To measure consistency, ask a reviewer who did not make the images to answer the derived checks for each image, labelled at random. Then run `storybook edition set-score PROJECT answers.json --key key.json` for the agreement rate per image and per arm.
