# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""The two-language page text and its split drafts."""

import json

import pytest

from support import run

TEXT = """== 1
"Look!" said Pip. It's windy.
--
— Regarde ! dit Pip. C'est le vent « du nord ».
== 2
Nell runs.

She laughs.
--
Nell court.

Elle rit.
"""


def test_split_text_passes_the_french_typography_check(tmp_path):
    source = tmp_path / "book.txt"
    source.write_text(TEXT, encoding="utf-8")
    out = tmp_path / "drafts"
    report = json.loads(run("book-text", source, out, "--language", "fr-CE1").stdout)
    assert report["pages"] == 2
    run("check-language", "fr-CE1", out / "adapted.json")
    adapted = json.loads((out / "adapted.json").read_text(encoding="utf-8"))
    assert adapted["human_approved"] is False
    assert adapted["pages"][1] == {"page": 2, "text": "Nell court.\n\nElle rit."}
    assert json.loads((out / "english.json").read_text(encoding="utf-8"))["pages"][0]["text"] == (
        "“Look!” said Pip. It’s windy.")
    assert "| 2 | Nell runs.<br>She laughs. | Nell court.<br>Elle rit. |" in (
        out / "side-by-side.md").read_text(encoding="utf-8")
    assert "already exists" in run("book-text", source, out, "--language", "fr-CE1", ok=False).stderr


@pytest.mark.parametrize("text, message", [
    (TEXT.replace("== 2", "== 3"), "in order"),
    (TEXT.replace("--\nNell court.\n\nElle rit.\n", ""), "Each page needs"),
    ("Nell runs.", "Each page needs"),
])
def test_a_page_is_never_dropped_silently(tmp_path, text, message):
    source = tmp_path / "book.txt"
    source.write_text(text, encoding="utf-8")
    assert message in run("book-text", source, tmp_path / "drafts", "--language", "fr-CE1", ok=False).stderr
    assert not (tmp_path / "drafts").exists()
