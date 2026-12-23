# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Picture books: text in the drawing's white paper, the print-and-sew layout, and the height line-up."""

import json

import pytest
from PIL import Image, ImageChops, ImageDraw

from storybook_toolkit import picture_pages, render
from support import run, write

MM = render.MM


def drawing(path, box=(500, 100, 850, 600)):
    image = Image.new("RGB", (900, 640), (253, 253, 253))
    ImageDraw.Draw(image).rectangle(box, fill=(60, 120, 90))
    image.save(path)


def kite_plan(root, pages=2, **page):
    drawing(root / "kite.png")
    entry = {"text": "Pip lance le cerf-volant.", "art": "kite.png", "art_box": [0, 0.05, 0.9],
             "text_box": [0.06, 0.2, 0.3], **page}
    return {"format_version": 1, "series": "Pip", "title": "Le cerf-volant", "dedication": "Pour Nell.",
            "end_text": "Fin", "cover": {"art": "kite.png", "art_box": [0.3, 0.3, 0.4]},
            "back": {"art": "kite.png", "art_box": [0.3, 0.4, 0.4]}, "pages": [dict(entry) for _ in range(pages)]}


def record_sides(monkeypatch):
    """Record, for every PDF side, the box its page picture was drawn in."""
    sides = []

    class Recorder(picture_pages.canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            sides.append([])

        def drawImage(self, image, x, y, width, height, *args, **kwargs):
            sides[-1].append((self.getPageNumber(), x, y, width, height))
            return super().drawImage(image, x, y, width, height, *args, **kwargs)

    monkeypatch.setattr(picture_pages.canvas, "Canvas", Recorder)
    return sides


@pytest.mark.parametrize("pages, printed, blank", [(1, 4, 3), (2, 4, None)])
def test_sewn_book_has_whole_sheets_and_ends_on_the_back_cover(tmp_path, monkeypatch, pages, printed, blank):
    sides = record_sides(monkeypatch)
    plan = write(tmp_path / "plan.json", kite_plan(tmp_path, pages))
    report = json.loads(run("picture-book", plan, tmp_path / "out", "--mode", "print-and-sew").stdout)
    assert (report["printed_sides"], report["paper_sheets"]) == (printed, printed // 2)
    assert report["text_over_drawing"] == [] and report["approvals"] == "not checked"
    assert [side[0] for side in sides[0]] == [n for n in range(1, printed + 1) if n != blank]
    assert [path.name for path in (tmp_path / "out").iterdir()] == ["print-and-sew.pdf"]


def test_every_printed_side_leaves_room_for_the_stitches(tmp_path, monkeypatch):
    sides = record_sides(monkeypatch)
    plan = write(tmp_path / "plan.json", kite_plan(tmp_path))
    run("picture-book", plan, tmp_path / "out", "--mode", "print-and-sew")
    for number, x, y, width, height in sides[0]:
        left, right = x, render.W - x - width
        binding, outer = (left, right) if number % 2 else (right, left)
        assert binding > 20 * MM and outer >= 7.9 * MM
        assert y >= 7.9 * MM and render.H - y - height >= 7.9 * MM


def test_text_that_runs_into_the_drawing_is_reported(tmp_path):
    plan = write(tmp_path / "plan.json", kite_plan(tmp_path, 1, text_box=[0.6, 0.2, 0.3]))
    report = json.loads(run("picture-book", plan, tmp_path / "out", "--mode", "reading").stdout)
    assert report["text_over_drawing"] and report["text_over_drawing"][0]["page"] == 1
    assert (tmp_path / "out" / "reading.pdf").read_bytes().startswith(b"%PDF")


def test_text_comes_from_the_shared_text_file(tmp_path):
    plan = kite_plan(tmp_path, 1)
    del plan["pages"][0]["text"]
    write(tmp_path / "adapted.json", {"pages": [{"page": 1, "text": "Le vent souffle."}]})
    loaded = picture_pages.load_plan(write(tmp_path / "plan.json", {**plan, "text_file": "adapted.json"}))
    assert loaded["pages"][0]["text"] == "Le vent souffle."
    write(tmp_path / "adapted.json", {"pages": []})
    assert "one entry" in run("picture-book", tmp_path / "plan.json", tmp_path / "out", ok=False).stderr


@pytest.mark.parametrize("change, message", [
    ({"art": "../kite.png"}, "stay within"),
    ({"text_box": [0.06, 0.96, 0.3]}, "off the page"),
    ({"text": " "}, "needs text"),
    ({"art_box": [0, 0.05]}, "needs 3 numbers"),
])
def test_unusable_pages_are_refused_without_output(tmp_path, change, message):
    plan = write(tmp_path / "plan.json", kite_plan(tmp_path, 1, **change))
    assert message in run("picture-book", plan, tmp_path / "out", ok=False).stderr
    assert not (tmp_path / "out").exists()


def test_output_is_new_and_outside_git(tmp_path):
    plan = write(tmp_path / "plan.json", kite_plan(tmp_path, 1))
    (tmp_path / "used").mkdir()
    assert "already exists" in run("picture-book", plan, tmp_path / "used", ok=False).stderr
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    assert "inside the Git repository" in run("picture-book", plan, tmp_path / "repo" / "out", ok=False).stderr


def test_repairs_remove_a_scribble_and_fade_one_side(tmp_path):
    image = Image.new("RGB", (900, 600), "white")
    ImageDraw.Draw(image).rectangle((700, 500, 760, 530), fill="black")
    healed = picture_pages.heal(image, [{"box": [0.75, 0.8, 0.88, 0.92], "from": [-0.4, 0]}])
    assert ImageChops.invert(healed.convert("L")).getextrema()[1] < 5
    faded = picture_pages.fade(Image.new("RGB", (900, 600), "navy"), 0.5, 0.6)
    assert faded.getpixel((100, 300)) == (0, 0, 128) and faded.getpixel((880, 300)) == (255, 255, 255)


def test_height_lineup_scales_each_figure_to_its_real_height(tmp_path):
    for name, box in (("pip", (400, 200, 500, 300)), ("nell", (100, 20, 300, 620))):
        drawing(tmp_path / f"{name}.png", box)
    run("height-lineup", tmp_path / "line.png", "--figure", tmp_path / "pip.png", "0.5",
        "--figure", tmp_path / "nell.png", "1.5", "--pixels-per-metre", "200")
    with Image.open(tmp_path / "line.png") as sheet:
        ink = ImageChops.invert(sheet.convert("L")).point(lambda v: 255 if v > 60 else 0)
    split = 90 + 100 + 45  # margin, Pip's width at this scale, half the gap
    pip, nell = ink.crop((0, 0, split, ink.height)).getbbox(), ink.crop((split, 0, *ink.size)).getbbox()
    assert abs((nell[3] - nell[1]) / (pip[3] - pip[1]) - 3) < 0.05
    assert abs(pip[3] - nell[3]) <= 1  # both stand on the same floor
    blank = tmp_path / "blank.png"
    Image.new("RGB", (50, 50), "white").save(blank)
    assert "no figure" in run("height-lineup", tmp_path / "x.png", "--figure", blank, "1", ok=False).stderr
    assert "pixels-per-metre" in run("height-lineup", tmp_path / "x.png", "--figure", blank, "1",
                                     "--pixels-per-metre", "0", ok=False).stderr


def test_transparent_paper_becomes_page_white(tmp_path):
    image = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    ImageDraw.Draw(image).rectangle((500, 100, 850, 600), fill=(60, 120, 90, 255))
    plan = kite_plan(tmp_path, 1)
    image.save(tmp_path / "kite.png")
    sheets, overlaps = picture_pages.compose(plan, tmp_path, render.FONT)
    assert overlaps == []
    assert sheets[1].getpixel((40, 1200)) == (255, 255, 255)
    run("height-lineup", tmp_path / "line.png", "--figure", tmp_path / "kite.png", "1")
    with Image.open(tmp_path / "line.png") as sheet:
        assert abs(sheet.height - 2 * 90 - 720) <= 1


@pytest.mark.parametrize("where, change, message", [
    ("page", {"heal": "abc"}, "Page 1 heal must be a list"),
    ("page", {"heal": [5]}, "Page 1 heal must be a list"),
    ("page", {"fade": 5}, "fade needs 2 numbers"),
    ("page", {"extras": ["kite.png"]}, "Page 1 extras must be a list"),
    ("page", {"extras": 5}, "Page 1 extras must be a list"),
    ("page", {"art_box": [0, 0, 1e-6]}, "width"),
    ("page", {"art_box": [1.5, 0, 0.5]}, "off the page"),
    ("plan", {"cover": "x"}, "cover needs art"),
    ("plan", {"back": {"art_box": [0, 0, 1]}}, "back needs art"),
    ("plan", {"series": 5}, "series must be text"),
    ("plan", {"end_text": 5}, "end_text must be text"),
])
def test_a_malformed_plan_names_the_field(tmp_path, where, change, message):
    plan = kite_plan(tmp_path, 1, **(change if where == "page" else {}))
    if where == "plan":
        plan.update(change)
    result = run("picture-book", write(tmp_path / "plan.json", plan), tmp_path / "out", ok=False)
    assert message in result.stderr and not (tmp_path / "out").exists()


def syllables(*texts, start=0):
    marks = []
    for text in texts:
        marks.append({"kind": "syllable", "start": start, "end": start + len(text), "text": text})
        start += len(text)
    return marks


def coloured(sheet):
    """Which syllable colours appear on a sheet."""
    pixels = [colour for _, colour in sheet.crop((0, 400, 1400, 800)).getcolors(1 << 20)]
    return [any(max(abs(a - b) for a, b in zip(pixel, colour)) < 12 for pixel in pixels)
            for colour in render.SYLLABLE_COLOURS]


def test_picture_book_colours_the_syllables_of_its_text_file(tmp_path):
    plan = kite_plan(tmp_path, 1)
    del plan["pages"][0]["text"]
    plan["text_file"] = "adapted.json"
    write(tmp_path / "adapted.json",
          {"language": "fr-CP", "pages": [{"text": "lune", "annotations": syllables("lu", "ne")}]})
    path = write(tmp_path / "plan.json", plan)
    loaded = picture_pages.load_plan(path)
    sheet = picture_pages.compose(loaded, tmp_path, render.FONT)[0][1]
    assert coloured(sheet) == [True, True]
    # fr-CP sets its own default size.
    loaded["pages"][0]["size"] = 22
    assert not ImageChops.difference(sheet, picture_pages.compose(loaded, tmp_path, render.FONT)[0][1]).getbbox()
    # Other wording in the plan does not take the file's marks.
    plan["pages"][0]["text"] = "Pip rit."
    loaded = picture_pages.load_plan(write(path, plan))
    assert coloured(picture_pages.compose(loaded, tmp_path, render.FONT)[0][1]) == [False, False]
    assert json.loads(run("picture-book", path, tmp_path / "out", "--mode", "reading").stdout)["marks_ignored"] == [1]


@pytest.mark.parametrize("language, marks, message", [
    ("fr-CP", syllables("lu", "ne"), "Page 1: Annotation span and text must match"),
    ("fr-CE1", syllables("Pi"), "Page 1: Annotation kind is not supported"),
    (None, syllables("Pi"), "Page 1: annotations need a known language"),
    ("fr-XX", syllables("Pi"), "Page 1: annotations need a known language"),
])
def test_marks_that_do_not_fit_are_refused_without_output(tmp_path, language, marks, message):
    plan = kite_plan(tmp_path, 1, annotations=marks)
    if language:
        plan["language"] = language
    result = run("picture-book", write(tmp_path / "plan.json", plan), tmp_path / "out", ok=False)
    assert message in result.stderr and not (tmp_path / "out").exists()
