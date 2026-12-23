# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Transcribe a private recording with Gemini, following the rules in docs/TRANSCRIBING.md.

Two models hear the recording separately and each writes its own timestamped text file. Register both files
and use `storybook compare` to find the passages they heard differently. Every answer is saved under the
recording's SHA-256, so a repeat run costs nothing. A call that may have been paid but left no usable answer
is recorded and is not made again without --retry.
"""

from base64 import b64encode
from datetime import datetime, timezone
from http.client import HTTPException, IncompleteRead
import json
import math
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from .private import outside_git
from .providers.gemini_http import NoRedirect, credential, error_detail
from .store import ProjectError, emit, load, require, serialized, sha256, write_json

ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
# Cheapest first; the second hearing checks the first. Paid Standard USD per 1M tokens (input, output),
# checked 14 December 2026; `gemini-3.8-flash` doubles on 1 January 2027, so its 2027 price is used here.
PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.8-flash": (1.50, 7.50)}
THINKING = {"gemini-3.5-flash-lite": {"thinkingLevel": "minimal"}, "gemini-3.8-flash": {"thinkingBudget": 0}}
AUDIO_TYPES = {".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".aac": "audio/aac",
               ".flac": "audio/flac", ".ogg": "audio/ogg"}
MAX_AUDIO_BYTES = 14_000_000     # base64 adds a third; the inline request limit is 20 MB
MAX_OUTPUT_TOKENS = 32_768
AUDIO_TOKENS_PER_SECOND = 32
SLOWEST_BYTES_PER_SECOND = 2_000  # 16 kbit/s: overestimates the duration, so the reserve is an upper bound
MAX_RESPONSE_BYTES = 20_000_000
HEARINGS = "hearings.json"
ATTEMPTS = "attempts.json"     # calls sent and not yet settled, kept apart from the saved hearings

PROMPT = (
    "Transcribe this private family recording of a parent telling a story to children. Write word for word what "
    "is actually spoken, from the first second to the last, without summarising, correcting, translating or "
    "completing anything. Keep false starts, repetitions, asides and the children's interruptions. Write words "
    "in the language they are spoken in, and small numbers in words. Start a new segment at each change of "
    "speaker and at least every 20 seconds. Label speakers 'Narrator', 'Child' or 'Other'; never guess a real "
    "name for a label. Spell a name the same way each time. Where speech is unclear, write your best hearing "
    "followed by [UNCLEAR]; where it cannot be heard at all, write only [UNCLEAR]. If a segment has noise, music "
    "or cut-off speech, add [PROBLEM: ...] at its end. 'start' is the segment's start time as MM:SS and "
    "'language' its BCP-47 primary language code."
)
SEGMENT = {"type": "OBJECT",
           "properties": {key: {"type": "STRING"} for key in ("start", "speaker", "language", "text")},
           "required": ["start", "speaker", "language", "text"]}


def request_body(audio, mime, model, service_tier):
    body = {
        "contents": [{"parts": [{"text": PROMPT},
                                {"inline_data": {"mime_type": mime, "data": b64encode(audio).decode()}}]}],
        "generationConfig": {"thinkingConfig": THINKING[model], "maxOutputTokens": MAX_OUTPUT_TOKENS,
                             "responseMimeType": "application/json",
                             "responseSchema": {"type": "ARRAY", "items": SEGMENT}},
    }
    if service_tier == "flex":
        body["serviceTier"] = "flex"
    return body


def cost(model, input_tokens, output_tokens):
    price_in, price_out = PRICES[model]
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def spent(model, usage, service_tier):
    """USD for one answer, or None when Google's token counts cannot be read."""
    counts = [usage.get(key, 0) for key in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount")
              ] if isinstance(usage, dict) and usage else [None]
    if not all(type(count) is int and count >= 0 for count in counts):
        return None
    return round(cost(model, counts[0], counts[1] + counts[2]) / (2 if service_tier == "flex" else 1), 5)


class Unreadable(ProjectError):
    """An answer arrived cut off or not as JSON; `raw` holds what was received."""

    def __init__(self, reason, raw=b""):
        super().__init__(reason)
        self.raw = raw


def post(model, body, key):
    request = Request(ENDPOINT.format(model=model), data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with build_opener(NoRedirect()).open(request, timeout=900) as response:
        try:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        except IncompleteRead as exc:
            raise Unreadable("the answer was cut off", exc.partial) from None
    if len(raw) > MAX_RESPONSE_BYTES:
        raise Unreadable("the answer exceeded the intake limit", raw[:MAX_RESPONSE_BYTES])
    try:
        payload = json.loads(raw)
    except ValueError:
        raise Unreadable("the answer was not valid JSON", raw) from None
    if not isinstance(payload, dict):
        raise Unreadable("the answer was not a JSON object", raw)
    return payload


def parse(payload):
    """The segments of a complete answer. An empty, cut-off or refused answer is no verdict."""
    candidate = next(iter(payload.get("candidates") or []), {})
    reason = candidate.get("finishReason", "no candidates")
    require(reason == "STOP", f"No complete transcript ({reason})")
    text = "".join(p.get("text", "") for p in candidate.get("content", {}).get("parts", []) if not p.get("thought"))
    segments = json.loads(text) if text else []
    require(isinstance(segments, list) and segments and
            all(isinstance(s, dict) and all(isinstance(s.get(k), str) for k in SEGMENT["required"]) for s in segments),
            "No usable transcript in the answer")
    return segments


def keep(directory, digest, model, data, suffix):
    """Save an unusable answer under a new name; earlier ones are never overwritten."""
    number = 1
    while (path := directory / f"unusable-{digest[:12]}-{model}-{number}{suffix}").exists():
        number += 1
    with path.open("xb") as handle:
        handle.write(data)
    return path


def mark(directory, digest, model, service_tier=None):
    """Record a call before it is made, or clear the record. A record left behind means the call may have been paid."""
    path = directory / ATTEMPTS
    attempts = load(path) if path.exists() else {}
    if service_tier:
        attempts.setdefault(digest, {})[model] = {
            "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "service_tier": service_tier}
    else:
        attempts.get(digest, {}).pop(model, None)
        if not attempts.get(digest, True):
            del attempts[digest]
    write_json(path, attempts)


def hear(audio, mime, model, key, directory, digest):
    """One hearing at the half-price Flex tier, moving to Standard when Flex has no capacity (HTTP 503)."""
    for service_tier in ("flex", "standard"):
        mark(directory, digest, model, service_tier)
        try:
            payload = post(model, request_body(audio, mime, model, service_tier), key)
        except HTTPError as exc:
            if exc.code == 504:  # the work may have been done and charged before the gateway gave up
                raise ProjectError(f"{model}: HTTP 504; check billing before using --retry") from exc
            mark(directory, digest, model)  # Google refused the request: nothing was bought
            if exc.code == 503 and service_tier == "flex":
                continue
            raise ProjectError(f"{model}: HTTP {exc.code} {error_detail(exc)}".strip()) from exc
        except Unreadable as exc:
            where = keep(directory, digest, model, exc.raw, ".raw") if exc.raw else None
            raise ProjectError(f"{model}: {exc}; check billing before using --retry"
                               + (f"; the received part is saved as {where.name}" if where else "")) from None
        except (OSError, HTTPException) as exc:  # URLError, timeouts and dropped connections
            raise ProjectError(f"{model}: {type(exc).__name__}; check billing before using --retry") from None
        return payload, service_tier
    raise ProjectError(f"{model}: no capacity")


def text_lines(segments):
    return "".join(f"[{s['start']}] {s['speaker']}: {' '.join(s['text'].split())}\n" for s in segments)


def check_budget(size, todo, limit):
    """Refuse before any file is made or call is paid; the reserve is priced at Standard."""
    require(limit is None or (math.isfinite(limit) and limit > 0), "--max-budget-usd must be an amount above 0")
    reserve_in = size / SLOWEST_BYTES_PER_SECOND * AUDIO_TOKENS_PER_SECOND + 1_000
    reserve = sum(cost(m, reserve_in, MAX_OUTPUT_TOKENS) for m in todo)
    if todo:
        require(limit is not None, f"Refusing a paid call without --max-budget-usd; this run reserves at most ${reserve:.2f}")
        require(reserve <= limit, f"This run could cost ${reserve:.2f}, above the ${limit:.2f} budget")


def recording(args):
    """Audio type and size, checked before the file is read."""
    mime = AUDIO_TYPES.get(args.audio.suffix.lower())
    require(mime, f"Unsupported audio type; use one of {sorted(AUDIO_TYPES)}")
    size = args.audio.stat().st_size
    require(0 < size <= MAX_AUDIO_BYTES, "The recording must hold 1 byte to 14 MB; split a longer one")
    return mime, size


@serialized
def run(args):
    mime, size = recording(args)
    audio = args.audio.read_bytes()
    require(len(audio) == size, "The recording changed while it was read; run again")
    digest = sha256(audio)
    saved_path = args.project / HEARINGS
    saved = load(saved_path) if saved_path.exists() else {}
    hearings = saved.setdefault(digest, {})
    todo = [m for m in PRICES if m not in hearings]
    attempts = load(args.project / ATTEMPTS).get(digest, {}) if (args.project / ATTEMPTS).exists() else {}
    for model in todo:
        require(model not in attempts or args.retry,
                f"{model}: an earlier call for this recording was sent and its answer was lost or unusable, so it may "
                f"have been charged. Check billing, then run again with --retry to pay for another hearing")
    check_budget(size, todo, args.max_budget_usd)
    if todo:
        key = credential()
        require(key, "No Gemini key found; see docs/PROVIDERS.md")
    for model in todo:
        payload, service_tier = hear(audio, mime, model, key, args.project, digest)
        record = {"heard_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "service_tier": service_tier,
                  "estimated_usd": spent(model, payload.get("usageMetadata"), service_tier)}
        # Keep an unusable answer too: it was paid for, and it shows why there is no transcript.
        try:
            record["segments"] = parse(payload)
        except Exception as exc:  # whatever its shape, an answer that was paid for is saved before the run stops
            reason = exc if isinstance(exc, ProjectError) else "No usable transcript in the answer"
            where = keep(args.project, digest, model, json.dumps({**record, "payload": payload}).encode(), ".json")
            raise ProjectError(f"{model}: {reason}; the answer is saved as {where.name}; "
                               "check billing before using --retry") from exc
        hearings[model] = record
        write_json(saved_path, saved)
        mark(args.project, digest, model)
    files = []
    for model in PRICES:
        target = args.project / f"{digest[:12]}-{model}.txt"
        target.write_text(text_lines(hearings[model]["segments"]), encoding="utf-8")
        files.append(str(target))
    emit({"recording_sha256": digest, "new_hearings": todo, "transcripts": files,
          "estimated_usd": {m: hearings[m]["estimated_usd"] for m in PRICES},
          "next": "Register both files, run `storybook compare`, and settle every difference with the narrator."})


def transcribe(args):
    _, size = recording(args)
    outside_git(args.project)
    require(not args.project.exists() or args.project.is_dir(), f"{args.project} is not a directory")
    if not args.project.exists():
        check_budget(size, list(PRICES), args.max_budget_usd)
        args.project.mkdir(parents=True)
    run(args)


def register(subparsers):
    p = subparsers.add_parser("transcribe", help="Hear a private recording twice with Gemini (paid) and save both texts")
    p.add_argument("audio", type=Path)
    p.add_argument("project", type=Path, metavar="directory",
                   help="Private directory for the transcripts, saved answers and call records")
    p.add_argument("--max-budget-usd", type=float, help="Most this run may spend; required for a new recording")
    p.add_argument("--retry", action="store_true",
                   help="Pay for a model again after an earlier call was lost or unusable")
    p.set_defaults(func=transcribe)
