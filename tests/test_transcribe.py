"""Recordings: budget refusal, two saved hearings, and no second charge for the same recording."""

from http.client import IncompleteRead
from io import BytesIO
import json
from urllib.error import HTTPError

import pytest

from storybook_toolkit import transcribe
from storybook_toolkit.cli import main


def answer(text, reason="STOP"):
    segments = [{"start": "00:00", "speaker": "Narrator", "language": "en", "text": text}]
    return {"candidates": [{"finishReason": reason, "content": {"parts": [{"text": json.dumps(segments)}]}}],
            "usageMetadata": {"promptTokenCount": 1000, "candidatesTokenCount": 100}}


@pytest.fixture
def recording(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-value")
    path = tmp_path / "pip.m4a"
    path.write_bytes(b"synthetic audio")
    return path


@pytest.fixture
def calls(monkeypatch):
    made = []

    def post(model, body, key):
        made.append((model, body.get("serviceTier", "standard")))
        return answer("Pip had a kite." if "lite" in model else "Pip had a kit.")

    monkeypatch.setattr(transcribe, "post", post)
    return made


def test_refuses_without_enough_budget(recording, calls, tmp_path):
    assert main(["transcribe", str(recording), str(tmp_path / "out")]) == 1
    assert main(["transcribe", str(recording), str(tmp_path / "out"), "--max-budget-usd", "0.01"]) == 1
    assert calls == [] and not (tmp_path / "out").exists()


def test_two_hearings_are_saved_and_never_bought_again(recording, calls, tmp_path, capsys):
    out = tmp_path / "out"
    assert main(["transcribe", str(recording), str(out), "--max-budget-usd", "1"]) == 0
    texts = [(path, open(path, encoding="utf-8").read()) for path in json.loads(capsys.readouterr().out)["transcripts"]]
    assert [text for _, text in texts] == ["[00:00] Narrator: Pip had a kite.\n", "[00:00] Narrator: Pip had a kit.\n"]
    assert len(calls) == 2
    assert main(["transcribe", str(recording), str(out)]) == 0
    assert len(calls) == 2


def test_cut_off_answer_is_kept_but_gives_no_transcript(recording, monkeypatch, tmp_path):
    monkeypatch.setattr(transcribe, "post", lambda *_: answer("Pip had", "MAX_TOKENS"))
    out = tmp_path / "out"
    assert main(["transcribe", str(recording), str(out), "--max-budget-usd", "1"]) == 1
    assert len(list(out.glob("unusable-*.json"))) == 1
    assert json.loads((out / "attempts.json").read_text())  # a paid answer without a transcript blocks a blind rerun
    assert not list(out.glob("*.txt"))


def test_full_flex_capacity_moves_to_standard(recording, monkeypatch, tmp_path):
    tiers = []

    def post(model, body, key):
        tiers.append(body.get("serviceTier", "standard"))
        if tiers[-1] == "flex":
            raise HTTPError("https://example.test", 503, "busy", {}, BytesIO(b"{}"))
        return answer("Pip had a kite.")

    monkeypatch.setattr(transcribe, "post", post)
    assert main(["transcribe", str(recording), str(tmp_path / "out"), "--max-budget-usd", "1"]) == 0
    assert tiers == ["flex", "standard"] * 2


def run(recording, out, *extra):
    return main(["transcribe", str(recording), str(out), "--max-budget-usd", "1", *extra])


def test_cut_off_body_is_saved_and_not_bought_again_without_retry(recording, monkeypatch, tmp_path, capsys):
    made = []

    def post(model, body, key):
        made.append(model)
        raise transcribe.Unreadable("the answer was cut off", b'{"candidates": [')

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    assert run(recording, out) == 1
    assert [p.read_bytes() for p in out.glob("unusable-*.raw")] == [b'{"candidates": [']
    assert "Traceback" not in capsys.readouterr().err
    assert run(recording, out) == 1 and len(made) == 1
    assert "--retry" in capsys.readouterr().err
    assert run(recording, out, "--retry") == 1 and len(made) == 2
    assert len(list(out.glob("unusable-*.raw"))) == 2  # the first one is never overwritten


def test_dropped_connection_and_http_incomplete_read_block_a_rerun(recording, monkeypatch, tmp_path):
    made = []

    def post(model, body, key):
        made.append(model)
        raise IncompleteRead(b"x")

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    assert run(recording, out) == 1 and run(recording, out) == 1
    assert len(made) == 1


def test_invalid_json_body_over_the_wire_is_saved(recording, monkeypatch, tmp_path):
    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    class Opener:
        def open(self, request, timeout):
            return Response(b"not json")

    monkeypatch.setattr(transcribe, "build_opener", lambda *_: Opener())
    out = tmp_path / "out"
    assert run(recording, out) == 1
    assert [p.read_bytes() for p in out.glob("unusable-*.raw")] == [b"not json"]
    assert run(recording, out) == 1 and len(list(out.glob("unusable-*.raw"))) == 1


def test_http_error_does_not_fall_back_or_block_the_next_run(recording, monkeypatch, tmp_path):
    tiers = []

    def post(model, body, key):
        tiers.append(body.get("serviceTier", "standard"))
        raise HTTPError("https://example.test", 429, "limit", {}, BytesIO(b"{}"))

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    assert run(recording, out) == 1 and run(recording, out) == 1
    assert tiers == ["flex", "flex"]


def test_second_hearing_failing_keeps_the_first(recording, monkeypatch, tmp_path):
    def post(model, body, key):
        if "lite" not in model:
            raise TimeoutError
        return answer("Pip had a kite.")

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    assert run(recording, out) == 1
    saved = json.loads((out / "hearings.json").read_text())
    assert [list(models) for models in saved.values()] == [["gemini-3.5-flash-lite"]]
    attempts = json.loads((out / "attempts.json").read_text())
    assert [list(models) for models in attempts.values()] == [["gemini-3.8-flash"]]
    calls = []
    monkeypatch.setattr(transcribe, "post", lambda *a: calls.append(a[0]) or answer("Pip had a kit."))
    assert run(recording, out) == 1 and calls == []
    assert run(recording, out, "--retry") == 0 and len(calls) == 1


def test_an_interrupted_call_leaves_its_record(recording, monkeypatch, tmp_path):
    def post(model, body, key):
        raise KeyboardInterrupt

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    with pytest.raises(KeyboardInterrupt):
        run(recording, out)
    assert "gemini-3.5-flash-lite" in next(iter(json.loads((out / "attempts.json").read_text()).values()))


def test_flex_costs_half_and_the_key_stays_out_of_the_output(recording, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-key-value")
    def post(model, body, key):
        tier = body.get("serviceTier", "standard")
        if tier == "flex" and "lite" not in model:
            raise HTTPError("https://example.test", 503, "busy", {}, BytesIO(b"{}"))
        return answer("Pip had a kite.")

    monkeypatch.setattr(transcribe, "post", post)
    assert run(recording, tmp_path / "out") == 0
    out = capsys.readouterr()
    report = json.loads(out.out)
    full = {m: transcribe.cost(m, 1000, 100) for m in transcribe.PRICES}
    assert report["estimated_usd"]["gemini-3.5-flash-lite"] == round(full["gemini-3.5-flash-lite"] / 2, 5)
    assert report["estimated_usd"]["gemini-3.8-flash"] == round(full["gemini-3.8-flash"], 5)
    assert "synthetic-key-value" not in out.out + out.err


def test_existing_hearings_file_is_reused(recording, calls, tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    digest = transcribe.sha256(recording.read_bytes())
    old = {"heard_at": "2026-12-14T10:00:00+00:00", "service_tier": "flex", "estimated_usd": 0.01,
           "segments": [{"start": "00:00", "speaker": "Narrator", "language": "en", "text": "Pip had a kite."}]}
    (out / "hearings.json").write_text(json.dumps({digest: {m: old for m in transcribe.PRICES}}))
    assert run(recording, out) == 0 and calls == []


@pytest.mark.parametrize("payload", [
    {"candidates": ["x"]},
    {"candidates": [{"finishReason": "STOP", "content": None}]},
    {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": 5}]}}]},
    {"candidates": 5, "usageMetadata": None},
])
def test_an_answer_of_unexpected_shape_is_saved(recording, monkeypatch, tmp_path, payload):
    monkeypatch.setattr(transcribe, "post", lambda *_: payload)
    out = tmp_path / "out"
    assert run(recording, out) == 1
    saved, = out.glob("unusable-*.json")
    assert json.loads(saved.read_text())["payload"] == payload
    assert json.loads((out / "attempts.json").read_text())


@pytest.mark.parametrize("usage", [None, {"promptTokenCount": "1000"}])
def test_a_good_transcript_survives_unreadable_usage(recording, monkeypatch, tmp_path, usage):
    monkeypatch.setattr(transcribe, "post", lambda *_: {**answer("Pip had a kite."), "usageMetadata": usage})
    out = tmp_path / "out"
    assert run(recording, out) == 0
    hearings = next(iter(json.loads((out / "hearings.json").read_text()).values()))
    assert all(h["segments"] and h["estimated_usd"] is None for h in hearings.values())


@pytest.mark.parametrize("budget", ["inf", "nan", "0"])
def test_a_budget_must_be_a_real_amount(recording, calls, tmp_path, budget):
    assert main(["transcribe", str(recording), str(tmp_path / "out"), "--max-budget-usd", budget]) == 1
    assert calls == [] and not (tmp_path / "out").exists()


def test_transcripts_stay_outside_git(recording, calls, tmp_path, capsys):
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    assert run(recording, tmp_path / "repo" / "out") == 1
    assert "inside the Git repository" in capsys.readouterr().err
    assert calls == [] and not (tmp_path / "repo" / "out").exists()


def test_a_gateway_timeout_may_have_been_paid(recording, monkeypatch, tmp_path):
    def post(*_):
        raise HTTPError("https://example.test", 504, "timeout", {}, BytesIO(b"{}"))

    monkeypatch.setattr(transcribe, "post", post)
    out = tmp_path / "out"
    assert run(recording, out) == 1
    assert json.loads((out / "attempts.json").read_text())
