# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""One hand-edited file with each page's text in two languages, split into the JSON and table other steps use."""

from pathlib import Path
import re

from . import french, french_cp
from .languages import get_module
from .store import ProjectError, atomic_writer, emit, require, write_json

PAGE = re.compile(r"^== (\d+)[ \t]*\n(.*?)\n--[ \t]*\n(.*?)(?=\n== \d|\Z)", re.S | re.M)
SPACING = {"fr-CE1": french.fix_spacing, "fr-CP": french.fix_spacing}


def curl(text):
    """Turn straight English quotation marks and apostrophes into typographic ones."""
    return re.sub(r'"([^"]*)"', "“\\1”", text).replace("'", "’")


def read(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    found = [(int(number), source.strip(), adapted.strip()) for number, source, adapted in PAGE.findall(text)]
    marked = len(re.findall(r"^== ", text, re.M))
    require(found and len(found) == marked, "Each page needs '== NUMBER', English text, a line '--' and adapted text")
    require([number for number, _, _ in found] == list(range(1, len(found) + 1)), "Number the pages 1, 2, 3 in order")
    for number, source, adapted in found:
        require(source and adapted, f"Page {number} needs text in both languages")
    return found


def reading_marks(number, text):
    try:
        clean, annotations = french_cp.parse(text)
    except ProjectError as exc:
        raise ProjectError(f"Page {number}: {exc}") from exc
    return {"page": number, "text": clean, "annotations": annotations}


def split(args):
    syllables = "syllable" in get_module(args.language)["annotation_kinds"]
    fix = SPACING.get(args.language, str)
    pages = [(number, curl(source), fix(adapted)) for number, source, adapted in read(args.text)]
    adapted_pages = [reading_marks(n, a) if syllables else {"page": n, "text": a} for n, _, a in pages]
    count = french_cp.words if syllables else str.split
    words = [len(count(page["text"])) for page in adapted_pages]
    require(not args.output.exists(), f"Output directory already exists: {args.output}; choose a new path")
    args.output.mkdir(parents=True)
    write_json(args.output / "english.json",
               {"format_version": 1, "human_reviewed": False, "pages": [{"page": n, "text": s} for n, s, _ in pages]})
    write_json(args.output / "adapted.json",
               {"format_version": 1, "language": args.language, "human_approved": False,
                "pages": adapted_pages})

    def cell(text):
        return re.sub(r"\n+", "<br>", text.replace("|", "\\|"))

    rows = "".join(f"| {n} | {cell(s)} | {cell(a)} |\n" for n, s, a in pages)
    with atomic_writer(args.output / "side-by-side.md", "w", encoding="utf-8") as target:
        target.write(f"# The book, page by page\n\nDrafts to read and correct.\n\n| Page | English | {args.language} |\n"
                     f"| --- | --- | --- |\n{rows}")
    emit({"output": str(args.output), "pages": len(pages), "words": sum(words),
          "longest_page_words": max(words)})


def register(subparsers):
    p = subparsers.add_parser("book-text", help="Split a two-language page text into JSON drafts and a reading table")
    p.add_argument("text", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--language", required=True)
    p.set_defaults(func=split)
