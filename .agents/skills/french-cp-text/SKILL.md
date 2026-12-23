---
name: french-cp-text
description: Use when writing or revising French for CP, a child just starting to read, from an approved English story, when marking written syllables, silent letters or liaisons, or when checking a fr-CP draft.
---

<!-- Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/ -->
# French CP text

Turn an approved English story into French the child can decode, with every mark typed for a person to approve. Read `docs/LANGUAGE-MODULES.md` for the file format and the typed marks, and `docs/FRENCH-REVIEW.md` for French grammar and register. Run the CLI as `uv run --locked storybook`.

## 1. Find where the child is

Ask once, together, and record the answers in the book's `progress.md`:

- Which letter-sounds does the child know? Choose words from those where the story allows.
- How does the school show a silent e? Default: `lu|n(e)`, its own written syllable with a grey e.
- How does the school split doubled consonants? Default: one on each side, `bel|l(e)`.

With no answer, use the defaults and say so at the stop.

## 2. Write

**Words.** Short, everyday, concrete words with regular decodable spellings, and frequent small words such as _le_, _la_, _un_, _est_, _dans_. Repeat words and sentence shapes from page to page. Keep the story's names. You judge each word by hand: the toolkit has no word list, so claim no check against one.

**Sentences.** One idea, subject, verb, object, in the present. Replace a relative clause with a second sentence, the _passé simple_ with the present, stacked negations with one plain statement, and an unclear pronoun with the name.

**Shortening.** Every source event stays, in order. A long event gets more pages; `storybook languages fr-CP` gives the limits per sentence and page. Keep a list of what you simplified or left implicit, for the owner.

## 3. Mark

`|` splits written syllables, `(x)` greys a silent letter and `‿` or `_` joins a pronounced liaison. A word with no `|` is one syllable, and the tool never guesses, so go through every word.

| Case | Rule | Examples |
| --- | --- | --- |
| One consonant between vowels | It starts the next syllable | `a\|mi`, `ba\|na\|n(e)`, `u\|n(e)` |
| Silent e after a consonant | Its own syllable with that consonant | `lu\|n(e)`, `rou\|g(e)` |
| Silent e after a vowel | Stays with the vowel | `a\|mi(e)` |
| Doubled consonant | Split between the two | `bel\|l(e)`, `pom\|m(e)`, `fi\|cel\|l(e)`, `bal\|lon` |
| b, c, d, f, g, k, p, t or v followed by l or r | The pair stays together | `ta\|bl(e)`, `li\|vr(e)`, `a\|prè(s)` |
| Other consonant pairs | Split between them | `par\|ti`, `por\|t(e)`, `par\|l(er)` |
| Letters that make one sound | Never split (_ch_, _ph_, _gn_, _qu_, _ou_, _on_, _an_, _oi_, _eau_) | `va\|ch(e)`, `mou\|ton`, `ba\|teau` |
| Two vowels sounded separately | Split (hiatus) | `po\|è\|t(e)`, `Lé\|o` |
| Elision | The elided letter stays with the syllable it joins | `l’a\|mi`, `l’é\|co\|l(e)`, `jus\|qu’au` |
| Verb ending _-ent_ | Grey all three letters | `ti\|r(ent)`, `jou(ent)` |
| Other silent letters | Grey them inside their syllable | `peti(t)` is `pe\|ti(t)`, `le(s)`, `(h)au(t)` |

These are written syllables. Some schools teach the spoken ones instead, such as _be-lle_ or _lune_ in one piece. The person approving the text can choose the school's way; apply one choice to the whole book.

Grey a letter only when it is silent in this sentence. The last consonant sounds in _sac_ and _mer_. _Tous_ depends on its use: `tou(s) le(s) soirs`, but `ils sont tous là` with the s sounded. The _n_ of a nasal vowel stays in colour. A final _-ent_ that sounds, as in `mo|men(t)`, loses only the t.

Mark a liaison only where it is pronounced: `le(s) chats`, but `Les‿a|mi(s)`.

## 4. Check

Save the two-language text as `BOOK.txt` in the book's `inputs/drafts/`, then:

```sh
uv run --locked storybook book-text BOOK.txt NEW_DIRECTORY --language fr-CP
uv run --locked storybook check-language fr-CP NEW_DIRECTORY/adapted.json
```

Fix every typography error. Read every `review` line and either change the text or keep a reason for the stop. A clean run says nothing about grammar, meaning or pronunciation.

Then have a fresh reviewer compare the French with the English page by page for events, order and natural French, and check every split, grey letter and liaison in `side-by-side.md` against step 3.

## 5. Hand to Stop 2

Give the person `side-by-side.md`, the list of simplifications, the `review` lines you kept and why, the marking choices from step 1, and each word or mark you are unsure of as a question. The approval is theirs, at [create-storybook's Stop 2](../create-storybook/SKILL.md#3-adaptation), and covers every mark.

Until then every mark has `context_reviewed` false. After it, build the adaptation draft from `adapted.json` as `docs/LANGUAGE-MODULES.md` describes. Several pages may cite the same source passage.

## Done when

- Every source event is on a page, in order.
- Every word has been split and its silent letters and liaisons decided.
- `check-language fr-CP` has no typography error, and each `review` line is fixed or explained.
- A fresh reviewer's findings are fixed or listed for the person.
- The person has the Stop 2 material.
