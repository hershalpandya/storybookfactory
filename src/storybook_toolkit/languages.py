# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Built-in language module descriptions; no automatic pronunciation engine."""

MODULES = {
    "fr-CE1": {
        "name": "French CE1", "status": "supported with human review",
        "annotation_kinds": ["silent", "liaison"],
        "reading_level": "CE1: short, clear sentences and age-appropriate vocabulary; review meaning and natural French.",
        "adaptation": "Preserve story events, voice, names and unresolved source uncertainties; review grammar and register with a French reader.",
        "typography": "Marelle 2 is the v10 reference; shape accented text and verify font coverage and legibility.",
        "annotations": "Optional story-specific silent-letter spans and liaison links, reviewed in context; no automatic rules or certification.",
        "guidance": "Keep complete spelling. Grey silent letters in the chosen ordinary reading; keep sounded consonants dark and connect a pronounced liaison to the following word with an arc. Sound groups remain dark. Do not impose optional liaisons. Pronunciation varies; review every occurrence, including context-dependent words and silent e. Cover and back use uniform colour. Check a print proof.",
    },
    "fr-CP": {
        "name": "French CP", "status": "supported with human review",
        "annotation_kinds": ["silent", "liaison", "syllable"],
        "typesetting": {"text_size": 22, "line_pt": 40, "keep_french_punctuation": True},
        "reading_level": "CP, for a child who is just starting to read: one idea in a sentence, at most 8 words a sentence, 3 sentences and 20 words a page, in the present tense, with short everyday words.",
        "adaptation": "Preserve story events, order, voice, names and unresolved source uncertainties while shortening; spread a long event over more pages. Review with a French reader.",
        "typography": "Marelle 2 at 22 pt with 40 pt lines. Print in colour: blue and red syllables can look alike in greyscale. Check a print proof.",
        "annotations": "A syllable span for every written syllable, silent-letter spans and liaison links, reviewed in context; no automatic syllable splitting or certification.",
        "guidance": "Split written syllables: lune is lu-ne with a grey final e. Syllables alternate blue and red through the page text, and silent letters are grey. Keep an elided letter with the syllable it joins (l’a-mi). Connect a pronounced liaison to the following word with an arc. Do not impose optional liaisons. Cover and back use uniform colour.",
    },
    "test-xx": {
        "name": "Non-French test fixture", "status": "test fixture only; not linguistic support",
        "annotation_kinds": [],
        "reading_level": "Synthetic fixture; no reading-level guidance is implemented.",
        "adaptation": "Synthetic fixture only; a real language module and review are required.",
        "typography": "No font or shaping requirements have been established.",
        "annotations": "No pronunciation system is implemented.", "guidance": "Do not use this fixture for a real book.",
    },
}


def get_module(identifier):
    if not isinstance(identifier, str):
        raise ValueError("Language module ID must be a string")
    try:
        return MODULES[identifier]
    except KeyError as exc:
        raise ValueError(f"Unknown language module {identifier!r}; support is not implemented") from exc


def typesetting(language):
    """The type settings a language sets for its readers; empty when it uses the book's defaults."""
    return dict(MODULES.get(language, {}).get("typesetting", {}))


def mark_error(text, marks, kinds, *, spaced=True):
    """Return why reading marks do not fit the text, or None. Offsets are code points and ``end`` is exclusive.

    ``spaced`` requires whitespace between a liaison and its target; without it, _vas-y_ is also allowed.
    """
    syllables = []
    for mark in marks:
        if not isinstance(mark, dict) or mark.get("kind") not in kinds:
            return "Annotation kind is not supported by the selected language module"
        start, end = mark.get("start"), mark.get("end")
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text) \
                or mark.get("text") != text[start:end]:
            return "Annotation span and text must match the passage"
        if mark["kind"] == "liaison":
            target = mark.get("target")
            if type(target) is not int or not end <= target < len(text) or not text[target].isalpha() \
                    or spaced and not text[end:target].isspace():
                return "Liaison target must point to the next word" + (" after whitespace" if spaced else "")
        elif mark["kind"] == "syllable":
            if not all(c.isalpha() or c == "’" for c in text[start:end]) or text[start:end] == "’":
                return f"Syllable {text[start:end]!r} must be letters of one word"
            syllables.append((start, end))
    syllables.sort()
    if any(right[0] < left[1] for left, right in zip(syllables, syllables[1:])):
        return "Syllables must not overlap"
    return None
