# Storybook Factory

<img src="assets/storybook-factory-logo.png" alt="Storybook Factory logo with a paper bird rising from a speech bubble" width="600">

Storybook Factory is a Python toolkit for turning English transcripts into illustrated French storybooks for CE1 readers, or CP readers who are just starting to read. It tracks source and adaptation reviews, recurring characters and sets, illustration attempts, and reading and print PDFs. `storybook transcribe` can draft transcripts from a private recording with Gemini; see [Transcribing](docs/TRANSCRIBING.md).

## Run the offline example

Install Python 3.11 or later and [uv](https://docs.astral.sh/uv/), then run:

```sh
git clone https://github.com/hershalpandya/storybookfactory.git
cd storybookfactory
uv sync --locked
uv run --locked storybook --help
```

Follow [Pip and the Kite](examples/pip-and-the-kite/README.md) to build a four-page reading preview from the sample transcript and review files. After dependency setup, the example runs offline and uses placeholder artwork.

## Start a story

Private files live outside this repository, in a directory beside it named after the checkout, such as `../storybookfactory-private/`. It is not a Git repository, so commits and worktree cleanup never touch it. `storybook private-dir` prints its path, and `STORYBOOK_PRIVATE_DIR` changes it.

| Location | What goes there |
| --- | --- |
| `books/YYYY-MM-short-name/` | One directory per book, with everything that belongs to it |
| `reports/` | Notes and lessons about the toolkit that belong to no single book |
| `trials/` | Example and test runs that can be deleted |

Create a book's workspace by name:

```sh
uv run --locked storybook init 2026-12-my-story --workspace
```

The command prints the new path and refuses any location inside a Git repository. Open the generated `README.md` there for the file map. Reuse the same directory when resuming work. Back up the private directory yourself, since it has no other copy.

| In the book's directory | What goes there |
| --- | --- |
| `progress.md` | The issue number, current step and approvals |
| `inputs/` | Recordings, English UTF-8 transcripts, review drafts, edition plan and book metadata |
| `source-review/` | The source project initialized by `--workspace`, with registered transcripts, approved text and catalogs |
| `planning-edition/` | Optional edition for layouts and first drawings |
| `book-edition/` | The edition created by `storybook edition import`, with art, revision history and generation journals |
| `reports/` | Agent working notes and reviews for this book |
| `outputs/previews/` and `outputs/final/` | Dated build folders containing PDFs, reviewed text and the proof report |

Open this checkout in a coding agent and give it a starting instruction:

> Follow `.agents/skills/create-storybook/SKILL.md` to make a French CE1 (or CP) storybook from my recording or transcript. Stop for my approval of the storyline, the adapted text, the catalogs, the first draft images and the final proof.

For recurring settings, render and stage each page's camera view locally with `edition set-layout --stage` before submitting scene art. The [offline example](examples/pip-and-the-kite/README.md) walks through this step. For exported agent instructions and guides, run `storybook export-workflow NEW_DIRECTORY` from a checkout or a synced, unpacked source archive. The export includes the license and third-party notices.

Run `uv run --locked storybook edition build PATH/TO/BOOK/book-edition --mode reading` for a preview. The command reports the new output path. Add `--final` after the artwork and layout approvals are current.

To set the text inside finished drawings and get a PDF to print and sew at home, use `storybook picture-book` ([guide](docs/BOOK-RENDERING.md#text-inside-the-picture)).

For a manual workflow, see [source preparation](docs/PROJECT-FORMAT.md), [French CE1 and CP adaptation](docs/LANGUAGE-MODULES.md), [edition planning and commands](docs/EDITIONS.md), and [printing and proofing](docs/BOOK-RENDERING.md). The [provider guide](docs/PROVIDERS.md) covers the Gemini adapter and externally operated tools. Get the story owner's authorization before sharing private material with any provider.

## Contribute

Use the [contributor guide](CONTRIBUTING.md) for the code map, test commands and skill workflow. Agents start with [AGENTS.md](AGENTS.md). See [SECURITY.md](SECURITY.md) for private vulnerability reporting.

The toolkit is free to use, modify and share under the [GNU General Public License v3.0 or later](LICENSE). The bundled Marelle 2 font and vendored skills have separate terms, listed in the [third-party notices](THIRD-PARTY-NOTICES.md).

Versions before 0.2.0 stay available under the MIT License. The license covers the toolkit. Using the toolkit does not place your stories, pictures or PDFs under the GPL.

Copyright © 2026 Hershal Pandya. This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. It comes without any warranty, as the license describes.

Maintained by Hershal Pandya. [Hershal Pandya on LinkedIn](https://www.linkedin.com/in/hershalpandya/)
