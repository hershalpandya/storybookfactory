# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Picture books with the text set in each drawing's own white paper, plus a file to print and sew at home.

``picture-book`` reads one plan of finished pictures. It checks no approvals: ``edition build --final`` does that
for books with separate text and picture areas.
"""

from io import BytesIO
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from . import render
from .languages import MODULES, mark_error, typesetting
from .private import outside_git
from .store import ProjectError, emit, load, project_file, require

DPI = 300
PX = DPI / 72  # pixels per point
SIZE = (round(render.W * PX), round(render.H * PX))
TEXT_SIZE = 17
LINE_SPACING = 1.6
PARAGRAPH_GAP_PT = 5
PAPER = 250  # picture tones from here up count as blank paper and become page white
CLEAR = 235  # a darker tone under a text line means that it runs into the drawing
MODES = ("reading", "print-and-sew")
# Print and sew: content shrinks, and the space gained goes mostly to the binding edge.
SEW_SCALE = 0.90
SEW_OUTER = 8 * render.MM
SEW_MARKS = (0.22, 0.5, 0.78)
TITLES = (("series", 0.055, 20), ("title", 0.115, 44), ("dedication", 0.905, 18))


def numbers(value, count, name):
    require(isinstance(value, list) and len(value) == count
            and all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value),
            f"{name} needs {count} numbers, as fractions of the page")
    return value


def check_drawing(value, name):
    """Check one placed picture: its file and its box."""
    require(isinstance(value, dict) and isinstance(value.get("art"), str), f"{name} needs art")
    x, y, width = numbers(value.get("art_box"), 3, f"{name} art_box")
    require(1 / SIZE[0] <= width <= 1, f"{name} art_box: the width must be above 0 and at most 1")
    require(-width < x < 1 and y < 1, f"{name} art_box puts the picture off the page")


def items(page, key, name):
    """An optional list of objects."""
    value = page.get(key, [])
    require(isinstance(value, list) and all(isinstance(item, dict) for item in value),
            f"{name} {key} must be a list of objects")
    return value


def load_plan(path):
    plan = load(path)
    require(isinstance(plan, dict) and plan.get("format_version") == 1, "The plan needs format_version 1")
    require(isinstance(plan.get("title"), str) and plan["title"].strip(), "The plan needs a title")
    for key in ("series", "dedication", "end_text"):
        require(isinstance(plan.get(key, ""), str), f"{key} must be text")
    for key in ("cover", "back"):
        if key in plan:
            check_drawing(plan[key], key)
    pages = plan.get("pages")
    require(isinstance(pages, list) and pages and all(isinstance(page, dict) for page in pages),
            "The plan needs a nonempty pages list")
    if "text_file" in plan:
        source = load(project_file(path.parent, plan["text_file"]))
        texts = source.get("pages") if isinstance(source, dict) else None
        require(isinstance(texts, list) and len(texts) == len(pages) and all(isinstance(t, dict) for t in texts),
                f"text_file needs one entry in pages for each of the {len(pages)} planned pages")
        plan.setdefault("language", source.get("language", ""))
        for page, text in zip(pages, texts):
            page.setdefault("text", text.get("text"))
            # The file's marks count offsets in the file's wording, so other wording does not get them.
            if text.get("annotations") and "annotations" not in page:
                if page["text"] == text.get("text"):
                    page["annotations"] = text["annotations"]
                else:
                    page["marks_ignored"] = True
    require(isinstance(plan.get("language", ""), str), "language must be text")
    module = MODULES.get(plan.get("language"))
    for number, page in enumerate(pages, 1):
        require(isinstance(page.get("text"), str) and page["text"].strip(), f"Page {number} needs text")
        marks = items(page, "annotations", f"Page {number}")
        if marks:
            require(module, f"Page {number}: annotations need a known language, in the plan or its text_file")
            error = mark_error(page["text"], marks, module["annotation_kinds"])
            require(not error, f"Page {number}: {error}")
        check_drawing(page, f"Page {number}")
        for extra in items(page, "extras", f"Page {number}"):
            check_drawing(extra, f"Page {number} extras")
        for repair in items(page, "heal", f"Page {number}"):
            numbers(repair.get("box"), 4, f"Page {number} heal box")
            numbers(repair.get("from"), 2, f"Page {number} heal from")
        if "fade" in page:
            start, end = numbers(page["fade"], 2, f"Page {number} fade")
            require(start != end, f"Page {number} fade needs two different places")
        size = page.get("size", TEXT_SIZE)
        require(isinstance(size, (int, float)) and not isinstance(size, bool) and 8 <= size <= 60,
                f"Page {number}: size must be from 8 to 60 points")
        numbers(page.get("text_box"), 3, f"Page {number} text_box")
    return plan


def open_picture(path):
    """Read a picture as RGB. Transparent parts are paper, so they become white."""
    try:
        with Image.open(path) as source:
            image = source.convert("RGBA")
    except (OSError, ValueError) as exc:
        raise ProjectError(f"Cannot decode image {path}: {exc}") from exc
    return Image.alpha_composite(Image.new("RGBA", image.size, "white"), image).convert("RGB")


def heal(image, repairs):
    """Copy clean paper from a nearby place over a scribble, such as a signature the image model invented."""
    w, h = image.size
    for repair in repairs:
        x0, y0, x1, y1 = repair["box"]
        dx, dy = repair["from"]
        mask = Image.new("L", image.size, 0)
        ImageDraw.Draw(mask).rectangle((x0 * w, y0 * h, x1 * w, y1 * h), fill=255)
        image.paste(ImageChops.offset(image, round(-dx * w), round(-dy * h)), (0, 0),
                    mask.filter(ImageFilter.GaussianBlur(w / 316)))
    return image


def fade(image, start, end):
    """Let the drawing dissolve into white from ``start`` to ``end`` across its width, with an uneven edge."""
    small = Image.new("L", (400, 268))
    values = []
    for y in range(small.height):
        shift = 0.012 * math.sin(y / 23) + 0.008 * math.sin(y / 9 + 1)
        for x in range(small.width):
            t = min(1, max(0, (x / small.width - start - shift) / (end - start)))
            values.append(round(255 * (1 - t * t * (3 - 2 * t))))
    small.putdata(values)
    return Image.composite(image, Image.new("RGB", image.size, "white"), small.resize(image.size, Image.BICUBIC))


def place(sheet, root, name, box, *, repairs=(), fades=None):
    """Multiply a picture onto the sheet, so its paper disappears into the page. Box: left, top, width."""
    x, y, width = box
    image = heal(open_picture(project_file(root, name)), repairs)
    if fades is not None:
        image = fade(image, *fades)
    image = image.point(lambda v: 255 if v >= PAPER else round(v * 255 / PAPER))
    w = round(width * SIZE[0])
    image = image.resize((w, max(1, round(w * image.height / image.width))), Image.LANCZOS)
    at = (round(x * SIZE[0]), round(y * SIZE[1]))
    require(at[1] + image.height > 0, f"{name}: art_box puts the picture off the page")
    under = sheet.crop((*at, at[0] + image.width, at[1] + image.height))
    # Multiply only on the page: a crop past the edge is black there and is cut off again by paste.
    sheet.paste(ImageChops.multiply(under, image), at)


def center(sheet, text, y, size, font_path):
    line = render._centered_image(text, size, font_path)
    k = PX / render.SCALE
    line = line.resize((round(line.width * k), round(line.height * k)), Image.LANCZOS)
    sheet.paste(line, ((SIZE[0] - line.width) // 2, round(y * SIZE[1])), line)


def set_text(sheet, text, marks, box, size, spacing, font_path, number):
    """Set the text on one baseline grid and return the lines that touch the drawing."""
    x, y, width = box
    font = render._font(font_path, size)
    ascent = -font.getbbox("ldHÉ", anchor="ls")[1]
    drawing = sheet.convert("L")
    k = PX / render.SCALE
    pad = 25  # the margin render._line_image leaves around the ink
    top = y * render.H
    touching = []
    for start, end in render._lines(text, font, width * render.W, marks, keep_french_punctuation=True):
        if start == end:
            top += PARAGRAPH_GAP_PT
            continue
        line = render._line_image(text, marks, start, end, font)
        ink = font.getbbox(text[start:end], anchor="ls")
        at = (round(x * SIZE[0] + (ink[0] - pad) * k), round(top * PX + (ascent + ink[1] - pad) * k))
        line = line.resize((round(line.width * k), round(line.height * k)), Image.LANCZOS)
        ink_box = (at[0], round(top * PX), at[0] + line.width, round((top + size * 1.5) * PX))
        require(x >= 0 and y >= 0 and ink_box[2] <= SIZE[0] and ink_box[3] <= SIZE[1],
                f"Page {number}: the text runs off the page; use a wider box, a higher box or a smaller size")
        if drawing.crop(ink_box).getextrema()[0] < CLEAR:
            touching.append(text[start:end])
        sheet.paste(line, at, line)
        top += size * spacing
    return touching


def compose(plan, root, font_path):
    """Return the finished sheets (cover, story pages, back) and the text lines that touch a drawing."""
    cover = Image.new("RGB", SIZE, "white")
    if "cover" in plan:
        place(cover, root, plan["cover"]["art"], plan["cover"]["art_box"])
    for key, y, size in TITLES:
        if plan.get(key):
            center(cover, plan[key], y, size, font_path)
    sheets, overlaps = [cover], []
    settings = typesetting(plan.get("language"))
    default_size = settings.get("text_size", TEXT_SIZE)
    spacing = settings["line_pt"] / default_size if settings else LINE_SPACING
    for number, page in enumerate(plan["pages"], 1):
        sheet = Image.new("RGB", SIZE, "white")
        place(sheet, root, page["art"], page["art_box"], repairs=page.get("heal", ()), fades=page.get("fade"))
        for extra in page.get("extras", ()):
            place(sheet, root, extra["art"], extra["art_box"])
        overlaps += [{"page": number, "line": line}
                     for line in set_text(sheet, page["text"], page.get("annotations", []), page["text_box"],
                                          page.get("size", default_size), spacing, font_path, number)]
        center(sheet, str(number), 0.945, 12, font_path)
        sheets.append(sheet)
    back = Image.new("RGB", SIZE, "white")
    if "back" in plan:
        place(back, root, plan["back"]["art"], plan["back"]["art_box"])
    if plan.get("end_text"):
        center(back, plan["end_text"], 0.20, 40, font_path)
    return sheets + [back], overlaps


def draw_sheet(pdf, sheet, box, quality):
    data = BytesIO()
    sheet.save(data, "JPEG", quality=quality, subsampling=0)
    data.seek(0)
    pdf.drawImage(ImageReader(data), *box)


def write_reading(path, sheets, title):
    pdf = canvas.Canvas(str(path), pagesize=(render.W, render.H))
    pdf.setTitle(title)
    for sheet in sheets:
        draw_sheet(pdf, sheet, (0, 0, render.W, render.H), 91)
        pdf.showPage()
    pdf.save()


def sew_box(front):
    """Where the page lands on a sheet side: fronts bind on the left, their backs on the right."""
    x = render.W * (1 - SEW_SCALE) - SEW_OUTER if front else SEW_OUTER
    return x, render.H * (1 - SEW_SCALE) / 2, render.W * SEW_SCALE, render.H * SEW_SCALE


def write_print_and_sew(path, sheets, title):
    """A4 landscape, both sides, flip on the short edge. Returns the number of sides, always even."""
    # The back cover must be the outside of the last sheet, so an odd book gets a blank side before it.
    sides = sheets[:-1] + [None] * (len(sheets) % 2) + sheets[-1:]
    pdf = canvas.Canvas(str(path), pagesize=(render.W, render.H))
    pdf.setTitle(title)
    arm = 2 * render.MM
    for index, sheet in enumerate(sides):
        front = index % 2 == 0
        if sheet is not None:
            draw_sheet(pdf, sheet, sew_box(front), 92)
        pdf.setStrokeGray(0.6)
        pdf.setLineWidth(0.6)
        x = render.BOUND_MARK if front else render.W - render.BOUND_MARK
        for fraction in SEW_MARKS:
            y = render.H * fraction
            pdf.line(x - arm, y, x + arm, y)
            pdf.line(x, y - arm, x, y + arm)
        pdf.showPage()
    pdf.save()
    return len(sides)


def picture_book(args):
    plan = load_plan(args.plan)
    output = outside_git(args.output)
    require(not output.exists(), f"Output directory already exists: {output}; choose a new path")
    sheets, overlaps = compose(plan, args.plan.parent, args.font or render.FONT)
    output.mkdir(parents=True)
    title = " : ".join(plan[key] for key in ("series", "title") if plan.get(key))
    modes = args.mode or MODES
    report = {"output": str(output), "pages": len(sheets), "text_over_drawing": overlaps, "approvals": "not checked"}
    ignored = [number for number, page in enumerate(plan["pages"], 1) if page.get("marks_ignored")]
    if ignored:
        report["marks_ignored"] = ignored
    if "reading" in modes:
        write_reading(output / "reading.pdf", sheets, title)
    if "print-and-sew" in modes:
        report["printed_sides"] = write_print_and_sew(output / "print-and-sew.pdf", sheets, title)
        report["paper_sheets"] = report["printed_sides"] // 2
    if args.page_images:
        for number, sheet in enumerate(sheets):
            sheet.resize((1500, round(1500 * SIZE[1] / SIZE[0])), Image.LANCZOS).save(
                output / f"page-{number:02d}.jpg", quality=88)
    emit(report)


def height_lineup(args):
    """Stand character pictures side by side at their true heights, as a size reference for the image model."""
    require(1 <= args.pixels_per_metre <= 5000, "--pixels-per-metre must be from 1 to 5000")
    figures = []
    for file, metres in args.figure:
        try:
            metres = float(metres)
        except ValueError as exc:
            raise ProjectError(f"{file}: the height must be a number of metres") from exc
        require(0 < metres < 10, f"{file}: the height must be between 0 and 10 metres")
        image = open_picture(file)
        paper = Image.new("RGB", image.size, image.getpixel((5, 5) if min(image.size) > 5 else (0, 0)))
        box = ImageChops.difference(image, paper).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
        require(box, f"{file} shows no figure on its plain background")
        scale = metres * args.pixels_per_metre / (box[3] - box[1])
        figure = image.crop(box)
        figures.append(figure.resize((max(1, round(figure.width * scale)), max(1, round(figure.height * scale))),
                                     Image.LANCZOS))
    gap = 90
    height = max(figure.height for figure in figures) + 2 * gap
    sheet = Image.new("RGB", (sum(f.width + gap for f in figures) + gap, height), "white")
    x = gap
    for figure in figures:
        sheet.paste(figure, (x, height - gap - figure.height))
        x += figure.width + gap
    require(not args.output.exists(), f"{args.output} already exists; choose a new path")
    sheet.save(args.output)
    emit({"output": str(args.output), "figures": len(figures), "size": list(sheet.size)})


def register(subparsers):
    p = subparsers.add_parser("picture-book", help="Set text inside finished pictures and write PDFs to read, "
                                                   "print and sew")
    p.add_argument("plan", type=Path)
    p.add_argument("output", type=Path, help="New directory outside Git")
    p.add_argument("--mode", action="append", choices=MODES, help="Write only this PDF (repeatable)")
    p.add_argument("--page-images", action="store_true", help="Also save a JPEG of each page")
    p.add_argument("--font", type=Path)
    p.set_defaults(func=picture_book)
    p = subparsers.add_parser("height-lineup", help="Line up character pictures at their true heights")
    p.add_argument("output", type=Path)
    p.add_argument("--figure", nargs=2, action="append", required=True, metavar=("PNG", "METRES"))
    p.add_argument("--pixels-per-metre", type=int, default=720)
    p.set_defaults(func=height_lineup)
