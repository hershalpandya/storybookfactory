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


def test_cp_marks_become_annotations_on_clean_text(tmp_path):
    source = tmp_path / "book.txt"
    typed = "Les‿a|mi(s) ti|r(ent) la fi|ce|ll(e)."
    source.write_text(f"== 1\nThe friends pull.\n--\n{typed}\n== 2\nThe friend.\n--\nL'a|mi !\n", encoding="utf-8")
    out = tmp_path / "drafts"
    report = json.loads(run("book-text", source, out, "--language", "fr-CP").stdout)
    assert (report["words"], report["longest_page_words"]) == (6, 5)
    first, second = json.loads((out / "adapted.json").read_text(encoding="utf-8"))["pages"]
    assert first["text"] == "Les amis tirent la ficelle."
    found = {kind: [m["text"] for m in first["annotations"] if m["kind"] == kind]
             for kind in ("syllable", "silent", "liaison")}
    assert found == {"syllable": ["Les", "a", "mis", "ti", "rent", "la", "fi", "ce", "lle"],
                     "silent": ["s", "ent", "e"], "liaison": ["s"]}
    link = next(m for m in first["annotations"] if m["kind"] == "liaison")
    assert (link["start"], link["target"]) == (2, 4)
    assert all(m["context_reviewed"] is False and m["note"] for m in first["annotations"])
    assert second["text"] == "L’ami\u00a0!"
    assert [m["text"] for m in second["annotations"]] == ["L’a", "mi"]
    assert "Les‿a\\|mi(s) ti\\|r(ent)" in (out / "side-by-side.md").read_text(encoding="utf-8")
    # A well-marked page draws no advice.
    assert len(run("check-language", "fr-CP", out / "adapted.json").stdout.splitlines()) == 1


@pytest.mark.parametrize("marked, message", [
    ("lu|n(e", "never closed"),
    ("lun)e(", "without '('"),
    ("l((u))ne", "Nested"),
    ("lune()", "Empty"),
    ("lune(!)", "only letters"),
    ("lu||ne", "between two letters"),
    ("lune| ici", "between two letters"),
    ("les‿ amis", "between two letters"),
    ("_amis", "between two letters"),
])
def test_cp_mark_errors_name_the_page_and_write_nothing(tmp_path, marked, message):
    source = tmp_path / "book.txt"
    source.write_text(f"== 1\nPip.\n--\nPip.\n== 2\nMoon.\n--\n{marked}\n", encoding="utf-8")
    error = run("book-text", source, tmp_path / "drafts", "--language", "fr-CP", ok=False).stderr
    assert "Page 2" in error and message in error
    assert not (tmp_path / "drafts").exists()
