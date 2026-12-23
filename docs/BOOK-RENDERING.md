# Book rendering

After approving the adaptation, staging `scenes.json` and registering passing image assets, create private book metadata. In format 3, run `storybook layout-preflight PROJECT METADATA` with the intended font before staging image calls. It checks story and cover text without artwork and records the picture boxes used by the renderer. A reviewed liaison stays together when lines wrap. The finished render uses the same metadata and font. In formats 2 and 3, put optional cover scenes in the scene plan under `covers.front` and `covers.back`. The renderer uses their registered illustration assets.

```json
{"title":"A kite", "author":"A storyteller", "dedication":"For a friend", "date":"2026", "back_title":"The end"}
```

Only `title` is required. Older version-1 plans can reference optional artwork with `cover_image` and `back_image` paths relative to the metadata file. Review that artwork before rendering. Run `storybook render PROJECT metadata.json NEW_OUTPUT_DIRECTORY`. The output directory must not already exist. The command validates the approved adaptation, scene plan and registered image hashes, then writes `reading.pdf`, `single-sided.pdf`, `duplex.pdf`, `single-sided-printer-safe.pdf`, `duplex-printer-safe.pdf`, `duplex-bound.pdf` and `reviewed-text.json`. The JSON retains the exact adaptation, contextual marks and page-to-passage mapping, because the shaped PDF lettering is rasterized. Treat the output as private if the story is private.

All PDFs use one A4 landscape page per sheet side. The regular print files have sewing marks 9 mm from the physical binding edge. The duplex file is ordered for short-edge flip: even PDF pages use the right binding edge and colouring on the left. When the cover, story and back would total an odd number of pages, a marked blank page is inserted immediately before the back cover in the duplex file; the other files contain no inserted page. The printer-safe versions center and proportionally shrink page content into an 8 mm minimum margin, darken grey pronunciation marks, and draw sewing marks 10.5 mm from the binding edge. Their scale is 194/210, approximately 92.38%: nominal 15 pt text becomes approximately 13.86 pt before printer scaling. The regular editions remain separate and retain 9 mm marks. An 8 mm margin is not printable on every device. The bound duplex file (`duplex-bound.pdf`) leaves room for sewing and folding: page content is scaled to 92% and shifted away from the binding, so artwork and text start about 34 mm from the binding edge on fronts and about 41 mm on backs, with about 18 mm at the outer edge; reading marks are darkened as in the printer-safe files and sewing marks sit 12 mm from the binding edge. Nominal 15 pt text becomes about 13.8 pt. `storybook edition build PROJECT OUTPUT --mode duplex-bound` renders only that file (repeat `--mode` for more).

Print on A4 landscape at **100% / Actual size**, one PDF page per sheet side; disable fit-to-page, booklet and multiple-pages-per-sheet settings. For duplex select **flip on the short edge**. Sew through the left edge of fronts; the right edge of backs aligns with it. Print and inspect one sheet first to check feed orientation, both sides, alignment and clipping before printing the book.

Marelle 2 is the bundled font for French. A `fr-CP` edition or scene-plan book sets 22 pt body text with 40 pt lines and colours its [syllables](LANGUAGE-MODULES.md#french-cp), so print it in colour. The printer-safe and bound scales apply to it too. Pillow must have libraqm support to shape text; an explicit `--font PATH` can select a suitable TrueType font for another language. Font coverage, shaping, annotation positioning and readability need human inspection, especially with a new script. The renderer fails on missing or stale assets and text that exceeds its layout; revise the scene pagination when text does not fit. Inspect every page for artwork, annotation, overlap and margins, and review the physical print and sewn proof. Registrations and approval flags record assertions; they do not verify artwork or language quality.

Edition reading previews compress opaque story illustrations as JPEG at their
existing pixel dimensions. Final builds and print modes use the original
artwork encoding path.

## Text inside the picture

`storybook picture-book PLAN.json NEW_OUTPUT_DIRECTORY` sets each page's text in the white paper of a finished drawing, without a box or band. It has no colouring graphics. It works without an edition and checks no approvals, so confirm the text, art and layout with the owner yourself. Keep the plan and art in the book's private directory; the output must be a new directory outside Git.

```json
{
  "format_version": 1,
  "series": "Pip", "title": "Le cerf-volant", "dedication": "Pour Nell.", "end_text": "Fin",
  "text_file": "adapted.json",
  "cover": {"art": "cover.png", "art_box": [0.28, 0.25, 0.43]},
  "back": {"art": "kite.png", "art_box": [0.27, 0.36, 0.46]},
  "pages": [
    {"art": "p01.png", "art_box": [0, 0.03, 1], "text_box": [0.06, 0.13, 0.31], "size": 17,
     "heal": [{"box": [0.89, 0.86, 0.94, 0.89], "from": [-0.06, 0]}], "fade": [0.93, 0.99],
     "extras": [{"art": "kite.png", "art_box": [0.7, 0.02, 0.27]}]}
  ]
}
```

- Every box starts with left, top and width, as fractions of the page. Height follows from the picture or the text. Art paths are relative to the plan and must stay in its directory. Transparent parts of a PNG count as white paper. A drawing may run past the page edge and is cut there; one wholly off the page is refused.
- Give each page a `text`, or name a `text_file` whose `pages` list has one `text` per page in order.
- A page's `annotations`, on the plan's page or in the `text_file`, are drawn as [reading marks](LANGUAGE-MODULES.md#french-cp). The plan's `language` names the module and defaults to the `text_file`'s. Marks from a `text_file` apply only to pages that keep its wording; the report lists the others in `marks_ignored`. A `fr-CP` page is 22 pt with 40 pt lines unless the plan sets a size; print it in colour.
- `heal` copies clean paper over a scribble, such as a signature the image model invented: `box` is left, top, right and bottom in the picture, and `from` is how far away the clean paper lies. `fade` dissolves the drawing into white between two places across its width. `extras` adds small drawings.
- `text_over_drawing` in the report lists each line that touches the drawing. Move the text box, narrow it or lower the size until the list is empty. Ask for the white space when you request the drawing; the image model leaves it only when told where.

It writes `reading.pdf` and `print-and-sew.pdf`; `--mode` selects one and `--page-images` adds a JPEG per page.

**Print and sew.** Every side is A4 landscape. Pages shrink to 90%, which leaves about 22 mm before the page content at the binding edge and 8 mm at the outer edge. Three crosses 12 mm from the binding edge mark the holes. When the number of pages is odd, a blank side goes before the back cover, so that "Fin" is the outside of the last sheet. Print at actual size, both sides, **flip on the short edge**, and check the first sheet: the back must be the right way up when you turn it like a page, and the crosses must meet when you hold it to the light. Then stack the sheets, pierce the crosses and sew.
