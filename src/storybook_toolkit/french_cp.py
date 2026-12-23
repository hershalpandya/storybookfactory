# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""French for a child who is just starting to read: hand-typed reading marks and advice on reading level."""

import re
import unicodedata

from . import french
from .languages import get_module, mark_error
from .store import require

MAX_SENTENCE_WORDS = 8
MAX_PAGE_SENTENCES = 3
MAX_PAGE_WORDS = 20
LONG_WORD_SYLLABLES = 4
VOWELS = "aàâeéèêëiîïoôöuùûüyÿœæ"
SPELLINGS = [(re.compile(pattern), message) for pattern, message in (
    ("tion", "tion often sounds like sion"),
    ("ph", "ph sounds like f"),
    ("gn", "gn is usually one sound"),
    ("ill", "ill has more than one sound"),
    ("ail|eil|euil", "ail, eil and euil are read as one group"),
    ("œ", "œ is two letters joined"),
    ("[ïë]", "the two dots make this vowel sound on its own"),
    (f"(?<=[{VOWELS}])y(?=[{VOWELS}])", "y between vowels works like two i"),
)]
LIAISONS = "‿_"
# A sentence ends here only if a capital, a line break or the end of the text follows.
END = re.compile(r"[.!?…]([\s«»—–]*)")
NOTES = {"syllable": "Syllable marked by hand; check the split of this word.",
         "silent": "Letters marked silent by hand; check them in this sentence.",
         "liaison": "Liaison marked by hand; check that it is pronounced here."}


def parse(text):
    """Turn ``a|mi(s)`` and ``les‿amis`` into clean text and annotations. It never guesses a split."""
    text = unicodedata.normalize("NFC", text)
    clean, silent, splits, links, opened = [], [], set(), [], None

    def near(i):
        return repr(text[max(0, i - 8):i + 9])

    def beside_letter(i, step):
        i += step
        while 0 <= i < len(text) and text[i] in "()":
            i += step
        return 0 <= i < len(text) and text[i].isalpha()

    for i, char in enumerate(text):
        if char == "(":
            require(opened is None, f"Nested parentheses near {near(i)}")
            opened = len(clean)
        elif char == ")":
            require(opened is not None, f"')' without '(' near {near(i)}")
            require(len(clean) > opened, f"Empty parentheses near {near(i)}")
            silent.append((opened, len(clean)))
            opened = None
        elif opened is not None:
            require(char.isalpha(), f"Parentheses may hold only letters, near {near(i)}")
            clean.append(char)
        elif char == "|" or char in LIAISONS:
            require(beside_letter(i, -1) and beside_letter(i, 1),
                    f"'{char}' must stand between two letters, near {near(i)}")
            if char == "|":
                splits.add(len(clean))
            else:
                links.append(len(clean))
                clean.append(" ")
        else:
            clean.append(char)
    require(opened is None, f"'(' is never closed near {near(len(text))}")
    clean = "".join(clean)

    def mark(kind, start, end, **extra):
        return {"kind": kind, "start": start, "end": end, "text": clean[start:end], **extra,
                "context_reviewed": False, "note": NOTES[kind]}

    def in_word(i):
        return clean[i].isalpha() or (clean[i] == "’" and 0 < i < len(clean) - 1
                                      and clean[i - 1].isalpha() and clean[i + 1].isalpha())

    marks = [mark("silent", start, end) for start, end in silent]
    marks += [mark("liaison", space - 1, space, target=space + 1) for space in links]
    start = None
    for i in range(len(clean) + 1):
        inside = i < len(clean) and in_word(i)
        if start is not None and (not inside or i in splits):
            marks.append(mark("syllable", start, i))
            start = None
        if inside and start is None:
            start = i
    return clean, sorted(marks, key=lambda m: (m["start"], m["end"]))


def words(text):
    """Return the words of a text as matches; a lone punctuation mark or dash is not a word."""
    return [m for m in re.finditer(r"\S+", text) if any(c.isalnum() for c in m.group())]


def sentences(text):
    """Yield (offset, sentence) for each sentence that holds a word."""
    start = 0
    ends = [m.end() for m in END.finditer(text)
            if m.end() == len(text) or text[m.end()].isupper() or "\n" in m.group(1)]
    for end in [*ends, len(text)]:
        found = words(text[start:end])
        if found:
            yield start + found[0].start(), text[start:end]
        start = end


def level_advice(text, marks):
    """Yield (column, message) for what may be too hard for a new reader. ``marks`` must fit ``text``."""
    every_word, every_sentence = words(text), list(sentences(text))
    if len(every_sentence) > MAX_PAGE_SENTENCES:
        yield 1, f"{len(every_sentence)} sentences on the page; aim for at most {MAX_PAGE_SENTENCES}"
    if len(every_word) > MAX_PAGE_WORDS:
        yield 1, f"{len(every_word)} words on the page; aim for at most {MAX_PAGE_WORDS}"
    for offset, sentence in every_sentence:
        if len(words(sentence)) > MAX_SENTENCE_WORDS:
            yield offset + 1, f"{len(words(sentence))} words in one sentence; aim for at most {MAX_SENTENCE_WORDS}"

    syllables = [(m["start"], m["end"]) for m in marks if m["kind"] == "syllable"]
    silent = {i for m in marks if m["kind"] == "silent" for i in range(m["start"], m["end"])}

    def sounded_groups(start, end):
        letters = "".join(text[i] for i in range(start, end) if i not in silent and text[i] != "’").lower()
        return len(re.findall(f"[{VOWELS}]+", letters))

    for token in every_word:
        letters = [i for i in range(*token.span()) if text[i].isalpha()]
        if not letters:
            continue
        first, last = letters[0], letters[-1] + 1
        word, column = text[first:last], first + 1
        inside = [(start, end) for start, end in syllables if first <= start < last]
        if len(inside) >= LONG_WORD_SYLLABLES:
            yield column, f"{word}: {len(inside)} syllables is a long word"
        for pattern, message in SPELLINGS:
            if pattern.search(word.lower()):
                yield column, f"{word}: {message}"
        if any(not any(start <= i < end for start, end in inside) for i in letters):
            yield column, f"{word}: some letters have no syllable mark"
        for start, end in inside:
            if sounded_groups(start, end) > 1:
                yield start + 1, f"{text[start:end]}: looks like more than one syllable; split it with |"
            # lune is written lu|n(e): a consonant and its silent e make their own syllable.
            elif sounded_groups(start, end) and any(
                    i in silent and text[i - 1].isalpha() and text[i - 1].lower() not in VOWELS
                    and text[i:last].lower() in ("e", "es", "ent") for i in range(max(start, first + 1), end)):
                yield start + 1, f"{text[start:end]}: split before the consonant of the silent ending"


def findings(passage):
    """Yield (is_error, column, message): French typography and words, then reading-level advice."""
    text, marks = passage["text"], passage.get("annotations", [])
    require(isinstance(marks, list), "annotations must be an array")
    problem = mark_error(text, marks, get_module("fr-CP")["annotation_kinds"])
    require(not problem, problem)
    yield from french.findings(text)
    for column, message in level_advice(text, marks):
        yield False, column, message
