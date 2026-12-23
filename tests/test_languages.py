# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
import json

import pytest

from storybook_toolkit.sources import validate_adaptation
from storybook_toolkit.store import ProjectError
from support import run


@pytest.fixture
def reviewed(tmp_path):
    """A project with one registered transcript and a human-reviewed one-passage source; yields (root, digest)."""
    root = tmp_path / "project"
    source = tmp_path / "source.txt"
    source.write_text("Everyone is here.", encoding="utf-8")
    run("init", root)
    run("register", root, source)
    review = tmp_path / "review.json"
    review.write_text(json.dumps({"format_version": 1, "human_reviewed": True, "reviewer": "Reader", "passages": [
        {"text": "Everyone is here.", "sources": [{"transcript_id": "T0001", "location": "line 1"}],
         "uncertainty": ""}]}))
    run("review", root, review)
    return root, json.loads((root / "project.json").read_text())["reviewed_story"]["sha256"]


def adaptation(digest, language, *passages):
    return {"format_version": 1, "language": language, "source_sha256": digest, "human_approved": True,
            "reviewer": "Reader", "passages": list(passages)}


def test_adaptation_context_and_source_gate(reviewed, tmp_path):
    root, digest = reviewed
    draft = tmp_path / "adapt.json"
    story = adaptation(digest, "fr-CE1", {"text": "Les amis.", "source_passages": [0], "annotations": [
        {"kind": "liaison", "start": 2, "end": 3, "text": "s", "target": 4, "context_reviewed": False,
         "note": "Liaison in this phrase."}]})
    draft.write_text(json.dumps(story))
    assert "context review" in run("approve-adaptation", root, draft, ok=False).stderr
    story["passages"][0]["annotations"][0]["context_reviewed"] = True
    draft.write_text(json.dumps(story))
    run("approve-adaptation", root, draft)
    assert json.loads((root / "adapted-story.json").read_text()) == story
    assert json.loads((root / "project.json").read_text())["adapted_story"]
    run("register", root, tmp_path / "source.txt")
    assert json.loads((root / "project.json").read_text())["adapted_story"] is None


def test_module_selection_and_missing_source(tmp_path):
    assert "fixture only" in run("languages", "test-xx").stdout
    assert "not implemented" in run("languages", "unknown", ok=False).stderr
    root = tmp_path / "project"
    run("init", root)
    draft = tmp_path / "draft.json"
    draft.write_text('{}')
    assert "reviewed source" in run("approve-adaptation", root, draft, ok=False).stderr


def test_fixture_module_is_flagged_on_approval(reviewed, tmp_path):
    root, digest = reviewed
    draft = tmp_path / "draft.json"
    draft.write_text(json.dumps(adaptation(digest, "test-xx",
                                           {"text": "Synthetic text.", "source_passages": [0], "annotations": []})))
    assert "test fixture" in run("approve-adaptation", root, draft).stderr


def test_saved_approval_integrity_and_fixture_boundary(reviewed, tmp_path):
    root, digest = reviewed
    draft = tmp_path / "draft.json"
    story = adaptation(digest, "test-xx", {"text": "Synthetic text.", "source_passages": [0], "annotations": [
        {"kind": "silent", "start": 0, "end": 1, "text": "S", "context_reviewed": True, "note": "Example"}]})
    draft.write_text(json.dumps(story))
    assert "not supported" in run("approve-adaptation", root, draft, ok=False).stderr
    story["passages"][0]["annotations"] = []
    draft.write_text(json.dumps(story))
    run("approve-adaptation", root, draft)
    assert "not linguistic certification" in run("check-adaptation", root).stdout
    artifact = root / "adapted-story.json"
    original = artifact.read_bytes()
    artifact.write_bytes(original + b" ")
    assert "adaptation has changed" in run("check-adaptation", root, ok=False).stderr
    artifact.write_bytes(original)
    source_file = root / "reviewed-story.json"
    original_source = source_file.read_bytes()
    source_file.write_text("{}")
    assert "source story has changed" in run("check-adaptation", root, ok=False).stderr
    source_file.write_bytes(original_source)
    (root / "transcripts" / "T0001.txt").write_text("changed")
    assert "changed since registration" in run("check-adaptation", root, ok=False).stderr


def passage(text, *indexes, annotations=()):
    return {"text": text, "source_passages": list(indexes), "annotations": list(annotations)}


SILENT = {"kind": "silent", "start": 3, "end": 4, "text": "s", "context_reviewed": True,
          "note": "Silent before the noun phrase; the later final s is pronounced here."}


@pytest.mark.parametrize("passages,error", [
    ([passage("Premier.", 0)], "every reviewed source passage"),
    ([passage("Deuxième.", 1), passage("Premier.", 0)], "preserve reviewed source passage order"),
    ([passage("Both, but backward.", 1, 0)], "preserve reviewed source passage order"),
    ([passage("Premier A.", 0), passage("Premier B.", 0), passage("Deuxième.", 1)], None),
    ([passage("Premier.", 0), passage("Deuxième.", 1)], None),
    ([passage("Tous les amis.", 0, annotations=[SILENT]), passage("Deuxième.", 1)], None),
], ids=["omitted", "reordered", "backward-within-passage", "split", "complete", "reviewed-silent-letter"])
def test_validate_adaptation_coverage_and_order(passages, error):
    source = {"sha256": "source"}
    source_story = {"passages": [{"text": "First"}, {"text": "Second"}]}
    story = adaptation("source", "fr-CE1", *passages)
    if error:
        with pytest.raises(ProjectError, match=error):
            validate_adaptation(story, source, source_story)
    else:
        validate_adaptation(story, source, source_story)


CLEAN = "« Où est-il\u00a0? » dit Léa. À 10:30, c’est l’heure\u00a0!".replace("« ", "«\u00a0").replace(" »", "\u00a0»")


@pytest.mark.parametrize("text,message", [
    ("Viens !", "use U+00A0 before !"),
    ("Viens\u202f!", "no narrow no-break space"),
    ("Il dit : viens.", "use U+00A0 before :"),
    ("« Viens\u00a0»", "use U+00A0 after «"),
    ("C'est lui.", "U+2019"),
    ("Il dit \u201cviens\u201d.", "instead of \u201c"),
])
def test_check_language_reports_typography_errors(tmp_path, text, message):
    draft = tmp_path / "draft.json"
    draft.write_text(json.dumps({"pages": [{"text": CLEAN}, {"text": text, "notes": "it's not story text"}]}))
    result = run("check-language", "fr-CE1", draft, ok=False)
    assert message in result.stdout
    assert all(line.startswith("2:") for line in result.stdout.splitlines())


def test_check_language_lists_words_without_failing(tmp_path):
    draft = tmp_path / "draft.json"
    draft.write_text(json.dumps({"passages": [{"text": "La lumière disparaît après le dîner. Il est sûr."}]}))
    output = run("check-language", "fr-CE1", draft).stdout
    assert "1:12: review: disparaît" in output and "souper" in output and "sûr" not in output


def test_check_language_refuses_unsupported_language_and_shape(tmp_path):
    draft = tmp_path / "draft.json"
    draft.write_text('{"pages": []}')
    assert "No text checks" in run("check-language", "test-xx", draft, ok=False).stderr
    assert "passages or pages" in run("check-language", "fr-CE1", draft, ok=False).stderr


def cp_draft(tmp_path, marked):
    """Split one hand-marked page and return the French draft's path."""
    source = tmp_path / "book.txt"
    source.write_text(f"== 1\nPip.\n--\n{marked}\n", encoding="utf-8")
    run("book-text", source, tmp_path / "drafts", "--language", "fr-CP")
    return tmp_path / "drafts" / "adapted.json"


@pytest.mark.parametrize("marked,advice", [
    ("Pip a un (h)a|mi, un chat, un rat.", None),
    ("Pip a un (h)a|mi, un chat, un gros rat.", "9 words in one sentence"),
    ("« Viens ! » dit Pip. Il court. Il rit.", None),
    ("Pip court. Il rit. « Non ! » Il part.", "4 sentences"),
    ("Pip a un sac, un pot, un bol\nPip a un sac, un pot, un bol\nPip a un sac, un pot, un bol", "24 words"),
    ("Pip rit. – Viens. – Non. – Si.", "4 sentences"),
    ("Pip voit l’é|lé|phant.", "ph sounds like f"),
    ("Le cray|on.", "y between vowels"),
    ("La lo|co|mo|ti|v(e).", "locomotive: 5 syllables"),
    ("Pip est petit.", "petit: looks like more than one"),
    ("La lune.", "lune: looks like more than one"),
    ("La lun(e).", "lune: split before the consonant"),
    ("Il(s) parl(ent).", "parlent: split before the consonant"),
    ("Il(s) par|l(ent) à la lu|n(e).", None),
    ("Il va jus|qu'au pré.", None),
])
def test_cp_reading_level_is_advice_only(tmp_path, marked, advice):
    lines = run("check-language", "fr-CP", cp_draft(tmp_path, marked)).stdout.splitlines()[:-1]
    if advice:
        assert any(": review: " in line and advice in line for line in lines), lines
    else:
        assert lines == []


def test_cp_check_reports_missing_and_broken_marks(tmp_path):
    draft = cp_draft(tmp_path, "Pip.")
    data = json.loads(draft.read_text(encoding="utf-8"))
    del data["pages"][0]["annotations"]
    draft.write_text(json.dumps(data))
    assert "1:1: review: Pip: some letters have no syllable mark" in run("check-language", "fr-CP", draft).stdout
    data["pages"][0]["annotations"] = [{"kind": "syllable", "start": 0, "end": 9, "text": "Pip"}]
    draft.write_text(json.dumps(data))
    assert "Passage 1: Annotation span" in run("check-language", "fr-CP", draft, ok=False).stderr
    data["pages"][0] = {"text": "Viens !"}
    draft.write_text(json.dumps(data))
    assert "U+00A0" in run("check-language", "fr-CP", draft, ok=False).stdout


def test_cp_syllables_need_the_same_human_review(tmp_path):
    marks = json.loads(cp_draft(tmp_path, "La lu|n(e).").read_text(encoding="utf-8"))["pages"][0]["annotations"]
    story = adaptation("source", "fr-CP", passage("La lune.", 0, annotations=marks))
    source, source_story = {"sha256": "source"}, {"passages": [{"text": "The moon."}]}
    with pytest.raises(ProjectError, match="context review"):
        validate_adaptation(story, source, source_story)
    for mark in marks:
        mark["context_reviewed"] = True
    validate_adaptation(story, source, source_story)
    story["passages"][0]["annotations"].append(dict(marks[0]))
    with pytest.raises(ProjectError, match="must not overlap"):
        validate_adaptation(story, source, source_story)
