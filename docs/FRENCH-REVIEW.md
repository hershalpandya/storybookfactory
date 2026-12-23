# French review

Use this for every French draft before the human language review. An agent can apply it; it does not replace a competent reader. Report each finding as **fixed** or **uncertain, for the person** and name the page. Say "no findings" only after applying every rule to every passage.

## Run the checker

```sh
uv run --locked storybook check-language fr-CE1 draft.json
```

For a CP book, run it with `fr-CP`: it also [lists reading limits and mark problems](LANGUAGE-MODULES.md#french-cp). The reading level and tense advice below is for CE1; for CP, follow the french-cp-text skill.

It exits 1 on a typography error. Lines marked `review` are words that may be right: read the sentence and decide.

The book uses U+00A0 (no-break space) before `; : ! ?` and inside « », the apostrophe ’ (U+2019), and « » instead of straight or curly quotes. A colon between digits takes no space. Marelle 2 has no glyph for the narrow no-break space U+202F, so do not use it.

## Spelling and grammar

- Accents, including on capitals (À, É), the cedilla and œ.
- One spelling system throughout. French-speaking Belgian schools teach the 1990 spelling (_diner_, _boite_, _connaitre_, _s’il te plait_); use it for a family there. Traditional spelling is also correct.
- Agreement of determiners, adjectives, verbs and past participles, including with _avoir_ when the object comes first. Check each pronoun against the person it stands for.
- The right person and tense, with one narrative tense for the book. The present is the easiest for CE1; _imparfait_, future and _passé composé_ are still being learnt.
- Elision (_l’_, _d’_, _qu’_, _j’_, _s’il_), but none before an aspirated _h_ (_le hibou_). Complete negation (_ne… pas_).

## Natural French at the reader's level

- Read each sentence aloud without looking at the English. Rewrite calques and English word order.
- A CE1 reader manages a text of about 15 lines alone. Keep one idea in a sentence, and make clear who each pronoun means and who is speaking.
- Explain or replace a rare word. Keep repetition that belongs to the narrator's voice.
- Compare again with the reviewed source: same events, speakers, numbers and names on each page.

## Belgian French

Ask where the family lives. In Belgium, _déjeuner_ is breakfast, _diner_ is the midday meal and _souper_ the evening meal. Use _septante_ and _nonante_, _plumier_ for a pencil case and _latte_ for a ruler. A word used by the narrator stays, with the alternative offered.

## Liaison and silent letters

Apply this when proposing reading marks. Every mark still needs a person's review in its sentence.

- Liaison is mandatory between a determiner and its noun (_les‿enfants_, _un‿arbre_) and between a subject pronoun and its verb (_ils‿ont_). It separates _ils ont_ (/z/) from _ils sont_ (/s/).
- There is none before an aspirated _h_, nor after _et_.
- A CP book also marks every written syllable: check each split.
- Final _-s_, _-t_, _-d_, _-x_, _-e_ and the verb ending _-ent_ are usually silent unless a liaison sounds the consonant. Check exceptions word by word, such as _tous_ and _plus_.
- _an_, _en_, _on_, _in_, _ain_ and _un_ are usually one nasal vowel; do not grey their _n_.
