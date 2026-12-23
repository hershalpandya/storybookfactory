# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""The Gemini adapter (wire format, errors, cost) and the dispatch policy gates of an edition."""

from base64 import b64encode
from copy import deepcopy
from http.client import IncompleteRead
from io import BytesIO
import json
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest
from PIL import Image, ImageChops, ImageDraw

from storybook_toolkit import edition, gemini
from storybook_toolkit.providers import gemini_http
from storybook_toolkit.store import ProjectError, load, write_json
from support import revise, run, stub_http


def test_gemini_error_detail_reports_provider_message_only():
    body = b'{"error": {"code": 400, "message": "Invalid  value\\nfor image_size", "status": "INVALID_ARGUMENT"}}'
    assert gemini.error_detail(HTTPError("u", 400, "x", {}, BytesIO(body))) == "Invalid value for image_size"
    assert gemini.error_detail(HTTPError("u", 400, "x", {}, BytesIO(b"<html>"))) == ""


def test_gemini_jpeg_output_is_converted_to_png_pixels():
    source = BytesIO()
    Image.new("RGB", (30, 20), (120, 60, 30)).save(source, "JPEG")
    png, info = gemini.to_png(source.getvalue())
    with Image.open(BytesIO(png)) as image:
        assert image.format == "PNG" and image.size == (30, 20)
    assert info["mime_type"] == "image/jpeg" and info["converted_to"] == "image/png"
    with pytest.raises(ProjectError, match="decoded"):
        gemini.to_png(b"not an image")


def test_gemini_resume_releases_a_failed_attempt_once(tmp_path):
    path, record = gemini.journal(tmp_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    record["attempts"]["a1"] = {"case": "c", "status": "failed", "slot": "p/illustration"}
    write_json(path, record)
    args = SimpleNamespace(project=tmp_path, owner="Owner", evidence="Request format fixed",
                           resubmit="a1", reconcile=None, resubmission=None)
    gemini.resume(args)
    saved = load(path)
    assert saved["attempts"]["a1"]["resubmission"] == "allow" and not saved.get("paused")
    assert saved["resumptions"][-1]["attempt"] == "a1"
    with pytest.raises(ProjectError, match="not yet released"):
        gemini.resume(args)
    with pytest.raises(ProjectError, match="not paused"):
        gemini.resume(SimpleNamespace(**{**vars(args), "resubmit": None}))


def test_gemini_png_attachments_travel_as_jpeg(tmp_path):
    path = tmp_path / "ref.png"
    Image.new("RGBA", (40, 30), (10, 200, 30, 0)).save(path)
    data, mime = gemini.wire_bytes(path)
    assert mime == "image/jpeg" and data[:3] == b"\xff\xd8\xff"


def test_gemini_partial_response_yields_interaction_id():
    assert gemini.partial_id(IncompleteRead(b'{\n  "id": "v1_AbC-123_xyz",\n  "status"')) == "v1_AbC-123_xyz"
    assert gemini.partial_id(IncompleteRead(b'{"steps": [')) is None
    assert gemini.partial_id(ValueError("x")) is None


def test_gemini_cost_estimate_uses_recorded_tokens():
    used = {"status": "captured", "usage": {"total_input_tokens": 8000, "total_output_tokens": 2000,
                                              "total_thought_tokens": 1000}}
    assert abs(gemini.cost_estimate(used) - (0.012 + 0.06 + 0.0075)) < 1e-9
    assert gemini.cost_estimate({"status": "failed"}) == 0.0
    lost = {"status": "reconciled", "image_size": "2K", "reconciliation": "treat as delivered and billed"}
    assert gemini.cost_estimate(lost) > 0.05


def test_gemini_dry_run_warns_about_scene_references_and_missing_neighbours():
    scene = {"image": {"sha256": "s"}}
    manifest = {"roots": {f"characters/{name}/summer/side": scene for name in ("a", "b", "c")}}
    packet = {"kind": "illustration", "parent": None,
              "ordered_inputs": [{"file": "content/s.png", "sha256": "s", "roles": ["a summer side"]}]}
    warnings = gemini.packet_warnings(manifest, packet)
    assert any("3 subjects" in w for w in warnings) and any("neighbour" in w for w in warnings)
    packet["ordered_inputs"][0]["roles"] = ["Match its style"]
    manifest["roots"] = {"characters/a/summer/side": scene}
    assert gemini.packet_warnings(manifest, packet, [{"sha256": "s"}]) == []


def set_policy(root, tmp_path, **options):
    revise(root, tmp_path / "policy.json", {"op": "generation", "model": gemini.MODEL,
                                             "slots": ["outbound/illustration"], **options})


def test_strict_references_refuse_one_scene_shared_by_three_subjects(delivery, tmp_path):
    _, root, _, _ = delivery
    set_policy(root, tmp_path, max_submissions=3, strict_references=True)
    manifest = edition.load_edition(root)
    shared = manifest["roots"]["characters/marine/flying/front"]
    for subject in ("lumen", "display"):
        manifest["roots"][f"characters/{subject}/flying/front"] = deepcopy(shared)
    edition.publish(root, manifest, manifest["revision"])
    args = SimpleNamespace(project=root, slot="outbound/illustration", parent=None, edit=None, dry_run=False)
    with pytest.raises(ProjectError, match="Strict references: .* 3 subjects"):
        gemini.dispatch(args)
    assert not gemini.journal(root)[0].exists()


def captured_journal(root, count):
    path, record = gemini.journal(root)
    for index in range(1, count + 1):
        record["attempts"][f"a{index}"] = {"case": f"c{index}", "status": "captured", "slot": "outbound/illustration"}
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json(path, record)
    return path


def quality(root, attempt, decision, ok=True):
    return run("edition", "gemini-quality", root, attempt, decision, "--reviewer", "Fixture reviewer",
               "--seconds", "3", "--evidence", "Fixture observation", ok=ok)


def test_failures_pause_a_slot_only_at_the_per_slot_cap(delivery, tmp_path):
    _, root, _, _ = delivery
    set_policy(root, tmp_path, max_submissions=5, max_failures_per_slot=2)
    path = captured_journal(root, 2)
    quality(root, "a1", "unusable")
    assert not load(path).get("paused")
    assert "Visual review stopped the pilot" in quality(root, "a2", "unusable", ok=False).stderr
    assert load(path)["paused"]["attempt"] == "a2"


def test_submission_ceiling_pauses_after_a_review_that_does_not_pass(delivery, tmp_path):
    _, root, _, _ = delivery
    set_policy(root, tmp_path, max_submissions=3)
    path = captured_journal(root, 2)
    quality(root, "a1", "localized")
    assert not load(path).get("paused")
    path_record = load(path)
    path_record["attempts"]["a3"] = {"case": "c3", "status": "captured", "slot": "outbound/illustration"}
    write_json(path, path_record)
    assert "ceiling reached before visual acceptance" in quality(root, "a3", "localized", ok=False).stderr
    assert json.loads(run("edition", "next", root).stdout)["action"] == "budget-exhausted"


SLOT = "outbound/illustration"
TARGET = "0.0,0.7,0.2,1.0"


def assigned_art(root):
    manifest = edition.load_edition(root)
    art = edition.page_by_id(manifest, "outbound")["art"]["illustration"]["image"]
    with Image.open(edition.checked_path(root, art)) as image:
        return manifest, image.convert("RGB")


def edit_assigned(root, tmp_path, output, **policy):
    """Dispatch one edit of the assigned art to a provider that returns ``output``; return its journal entry."""
    args, provider = edit_request(root, tmp_path, output, **policy)
    ident = gemini.dispatch(args, provider)["attempt"]
    return ident, gemini.journal(root)[1]["attempts"][ident]


def edit_request(root, tmp_path, output, **policy):
    set_policy(root, tmp_path, max_submissions=5, **policy)
    run("edition", "review", root, SLOT, "--revision", edition.load_edition(root)["revision"], "--role", "director",
        "--reviewer", "Fixture director", "--decision", "approved", "--evidence", "Synthetic signoff")
    content = BytesIO()
    output.save(content, "PNG")
    provider = SimpleNamespace(source=None, model_version=None, present=lambda: True,
                               send=lambda root, packet: (content.getvalue(), "v1_fixture", {}))
    args = SimpleNamespace(project=root, slot=SLOT, parent="assigned", edit="The kite is plain red.",
                           keep=["the bee's stripes"], region=[TARGET], dry_run=False)
    return args, provider


def with_marks(image, *boxes):
    marked = image.copy()
    for box in boxes:
        ImageDraw.Draw(marked).rectangle(box, fill="blue")
    return marked


IN_TARGET, STRAY = (20, 520, 150, 660), (800, 500, 900, 600)


def test_an_edit_asks_for_one_change_without_the_scene_brief(delivery, tmp_path):
    _, root, _, _ = delivery
    set_policy(root, tmp_path, max_submissions=3)
    command = ("edition", "gemini", root, SLOT, "--dry-run", "--parent", "assigned", "--edit", "The kite is plain red.")
    packet = json.loads(run(*command, "--keep", "the bee's stripes", "--keep", "the ticket").stdout)
    assert "Make one change: The kite is plain red.\n" in packet["prompt"]
    assert "the bee's stripes; the ticket." in packet["prompt"]
    assert "Create" not in packet["prompt"] and "visual_brief" not in packet["prompt"]
    assert len(packet["ordered_inputs"]) == 1 and packet["warnings"] == []
    assert any("--keep" in warning for warning in json.loads(run(*command).stdout)["warnings"])
    colouring = gemini.generation_packet(root, edition.load_edition(root), "outbound/colouring",
                                         gemini.journal(root)[1], "assigned", "The wings are larger")
    assert "black outline" in colouring["prompt"]
    assert "require a parent" in run("edition", "gemini", root, SLOT, "--dry-run", "--keep", "the ticket",
                                     ok=False).stderr


def test_a_captured_edit_keeps_the_parent_outside_its_target(delivery, tmp_path):
    _, root, _, _ = delivery
    _, parent = assigned_art(root)
    ident, attempt = edit_assigned(root, tmp_path, with_marks(parent, IN_TARGET, STRAY))
    assert attempt["paste_back"]["applied"]
    quality(root, ident, "pass")
    revise(root, tmp_path / "assign.json", {"op": "assign", "page": "outbound", "kind": "illustration",
                                            "attempt": ident, "reason": "Fixture edit"})
    _, result = assigned_art(root)
    left, top, right, bottom = ImageChops.difference(parent, result).getbbox()
    assert right <= 0.2 * parent.width and top >= 0.7 * parent.height  # the stray mark is gone
    assert result.getpixel((80, 600)) == (0, 0, 255)
    with Image.open(edition.checked_path(root, attempt["provider_image"])) as raw:
        assert raw.convert("RGB").getpixel((850, 550)) == (0, 0, 255)  # what the provider returned is kept


def test_the_drift_gate_still_measures_what_the_provider_returned(delivery, tmp_path):
    _, root, _, _ = delivery
    _, parent = assigned_art(root)
    ident, attempt = edit_assigned(root, tmp_path, with_marks(parent, IN_TARGET, STRAY), drift_max=0.01)
    assert attempt["paste_back"]["applied"]
    assert "Drift gate" in quality(root, ident, "pass", ok=False).stderr


def test_an_edit_that_moved_the_picture_is_not_pasted_back(delivery, tmp_path):
    _, root, _, _ = delivery
    _, parent = assigned_art(root)
    moved = ImageChops.offset(with_marks(parent, IN_TARGET), 4, 4)
    _, attempt = edit_assigned(root, tmp_path, moved)
    assert not attempt["paste_back"]["applied"] and "moved" in attempt["paste_back"]["refused"]
    assert "Not pasted back" in json.loads(run("edition", "next", root).stdout)["detail"]
    with Image.open(edition.checked_path(root, {"file": attempt["file"], "sha256": attempt["image_sha256"]})) as kept:
        assert not ImageChops.difference(kept.convert("RGB"), moved).getbbox()


def test_an_interrupted_paste_back_is_finished_on_the_next_run(delivery, tmp_path, monkeypatch):
    _, root, _, _ = delivery
    _, parent = assigned_art(root)
    args, provider = edit_request(root, tmp_path, with_marks(parent, IN_TARGET, STRAY))

    def interrupt(*args):
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr("storybook_toolkit.consistency.paste_back", interrupt)
        with pytest.raises(KeyboardInterrupt):
            gemini.dispatch(args, provider)
    provider.send = None  # a second call would fail
    gemini.dispatch(args, provider)
    (attempt,) = gemini.journal(root)[1]["attempts"].values()
    assert attempt["status"] == "captured" and attempt["paste_back"]["applied"]


def test_a_new_region_repeats_the_paste_back_without_a_call_unless_drift_is_gated(delivery, tmp_path):
    _, root, _, _ = delivery
    _, parent = assigned_art(root)
    args, provider = edit_request(root, tmp_path, with_marks(parent, (20, 520, 300, 660)))
    ident = gemini.dispatch(args, provider)["attempt"]
    assert "border" in gemini.journal(root)[1]["attempts"][ident]["paste_back"]["refused"]
    provider.send = None
    args.region = ["0.0,0.7,0.35,1.0"]
    gemini.dispatch(args, provider)
    (attempt,) = gemini.journal(root)[1]["attempts"].values()
    assert attempt["paste_back"]["applied"] and attempt["target_regions"] == [[0.0, 0.7, 0.35, 1.0]]
    set_policy(root, tmp_path, max_submissions=5, drift_max=0.01)
    args.region = ["0.0,0.6,0.5,1.0"]
    with pytest.raises(ProjectError, match="declared before the call"):
        gemini.dispatch(args, provider)
    # The gate judges the region declared before the call, not the wider one chosen after seeing the result.
    assert "Drift gate" in quality(root, ident, "pass", ok=False).stderr


def image_payload(*images):
    encoded = []
    for colour in images:
        buffer = BytesIO()
        Image.new("RGB", (8, 8), colour).save(buffer, "JPEG")
        encoded.append({"type": "image", "data": b64encode(buffer.getvalue()).decode()})
    return {"id": "v1_fixture", "steps": [{"type": "model_output", "content": encoded}]}


def send_packet(tmp_path):
    return {"prompt": "Draw", "ordered_inputs": [], "aspect_ratio": "3:2", "image_size": "2K"}


def test_adapter_decodes_exactly_one_image():
    png, provider_id, _ = gemini_http.Gemini().decode(image_payload("red"))
    assert png.startswith(b"\x89PNG") and provider_id == "v1_fixture"
    with pytest.raises(ProjectError, match="Expected one output image"):
        gemini_http.Gemini().decode(image_payload("red", "blue"))


def test_adapter_maps_http_errors_and_interruptions_to_provider_stops(tmp_path, monkeypatch):
    adapter = gemini_http.Gemini()
    stub_http(monkeypatch, [HTTPError("u", 429, "x", {}, BytesIO(b"{}"))])
    with pytest.raises(gemini_http.ProviderStop, match="HTTP 429: quota") as stop:
        adapter.send(tmp_path, send_packet(tmp_path))
    assert not stop.value.ambiguous
    monkeypatch.setattr(gemini_http, "sleep", lambda seconds: None)
    interrupted = IncompleteRead(b'{"id": "v1_AbC-123_xyz", "status"')
    stub_http(monkeypatch, [interrupted] + [TimeoutError()] * len(gemini_http.READBACK_WAITS))
    with pytest.raises(gemini_http.ProviderStop, match="could not be read back") as stop:
        adapter.send(tmp_path, send_packet(tmp_path))
    assert stop.value.ambiguous and stop.value.provider_id == "v1_AbC-123_xyz"
    requests = stub_http(monkeypatch, [interrupted, image_payload("red")])
    png, provider_id, _ = adapter.send(tmp_path, send_packet(tmp_path))
    assert provider_id == "v1_fixture" and requests[1].full_url.endswith("/v1_AbC-123_xyz")
