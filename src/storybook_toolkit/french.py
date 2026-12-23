# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Mechanical checks for French story text: typography a reader cannot see, and words to look at in context."""

import re

NBSP = "\u00a0"

# Errors. Marelle 2 has no glyph for the narrow no-break space (U+202F), so every space is U+00A0.
TYPOGRAPHY = [
    (re.compile("\u202f"), "use U+00A0; the book font has no narrow no-break space"),
    (re.compile(f"(?<![{NBSP}\u202f!?])[;!?]"), "use U+00A0 before {found}"),
    (re.compile(f"(?<![{NBSP}\u202f\\d]):|(?<=\\d):(?!\\d)"), "use U+00A0 before {found}"),
    (re.compile(f"«(?![{NBSP}\u202f])"), "use U+00A0 after {found}"),
    (re.compile(f"(?<![{NBSP}\u202f])»"), "use U+00A0 before {found}"),
    (re.compile("'"), "use the typographic apostrophe U+2019 for {found}"),
    (re.compile('["\u201c\u201d\u2018]'), "use « » with U+00A0 inside instead of {found}"),
]

# Advice. Each needs a person to read the sentence: the word may be right there.
WORDS = [
    (r"soixante(?:-|\s)(?:et(?:-|\s))?(?:dix|onze|douze|treize|quatorze|quinze|seize)\w*", "Belgian French: septante"),
    (r"quatre-vingt-(?:dix|onze|douze|treize|quatorze|quinze|seize)\w*", "Belgian French: nonante"),
    (r"d[iî]ner\w*", "in Belgium this is the midday meal; the evening meal is souper"),
    (r"d[eé]jeuner\w*", "in Belgium this is breakfast"),
    (r"trousse", "Belgian school word: plumier"),
    (r"règle", "for the ruler, the Belgian word is latte"),
    (r"cantine", "Belgian school word: temps de midi"),
    (r"\w*aît\w*|chaîn\w*|entraîn\w*|traîn\w*|fraîch\w*", "1990 school spelling has no circumflex on this i"),
    (r"dîn\w*|boît\w*|îles?|huîtr\w*", "1990 school spelling has no circumflex on this i"),
    (r"goût\w*|coût\w*|croût\w*|brûl\w*|bûch\w*|août|voût\w*", "1990 school spelling has no circumflex on this u"),
    (r"oignons?", "1990 school spelling: ognon"),
    (r"événements?", "1990 school spelling: évènement"),
]
ADVICE = [(re.compile(rf"\b(?:{pattern})\b", re.IGNORECASE), message) for pattern, message in WORDS]


def findings(text):
    """Yield (is_error, column, message) for one passage of French text."""
    for rules, error in ((TYPOGRAPHY, True), (ADVICE, False)):
        for pattern, message in rules:
            for match in pattern.finditer(text):
                yield error, match.start() + 1, message.format(found=match.group()) if error else f"{match.group()}: {message}"


def fix_spacing(text):
    """Set the apostrophe and the no-break spaces a typist leaves out. It adds none where no space was typed."""
    text = re.sub(r" (?=[;:!?»])", NBSP, text.replace("'", "\u2019"))
    return text.replace("« ", f"«{NBSP}")
