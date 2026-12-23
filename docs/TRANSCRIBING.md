# Transcribing a recording

`storybook transcribe` turns a recording of someone telling a story into two English-workflow transcripts, using the Gemini API. The rules are written for one long private recording.

```sh
storybook transcribe recording.m4a PROJECT/inputs/transcripts --max-budget-usd 0.50
storybook register PROJECT/source-review PROJECT/inputs/transcripts/FIRST.txt
storybook register PROJECT/source-review PROJECT/inputs/transcripts/SECOND.txt
storybook compare PROJECT/source-review
```

The key is read as described in [Providers](PROVIDERS.md).

## Rules

1. **Paid key only.** Google may use free-tier content to improve its products. A family recording can hold children's voices and names, so use a key from a project with billing enabled. The command cannot tell the two kinds of key apart; check this yourself. Get the owner's agreement before sending the recording.
2. **State a budget.** The command refuses a paid call without `--max-budget-usd`, and refuses to start when its upper-bound estimate exceeds that budget.
3. **Cheapest route first.** Each hearing asks for Flex (half price) and moves to Standard only when Flex answers HTTP 503. No other failure is retried automatically.
4. **Word for word.** The model must not correct, shorten, translate or complete anything. It keeps false starts and asides, writes words in the language spoken, marks doubtful speech `[UNCLEAR]` and describes noise as `[PROBLEM: ...]`. Turning speech into clean sentences is a separate, reviewed step.
5. **Never trust one hearing.** `gemini-3.5-flash-lite` and `gemini-3.8-flash` each hear the whole recording. Ask the narrator about differences that change the story. Two models can also agree on a wrong word, particularly a name.
6. **An empty, cut-off or unreadable answer is no verdict.** The command saves what arrived as `unusable-*-N.json` (or `.raw` when the body was not valid JSON or was cut off), numbered so nothing is overwritten, and stops.
7. **Never pay to hear a recording twice.** Answers are kept in `hearings.json` under the recording's SHA-256. A repeat run rewrites the text files from it without a call.
8. **A lost call is not repeated by accident.** Before each call the command writes a record to `attempts.json` in the same directory. It clears the record when the answer is stored, or when Google refuses the request with an HTTP error status (nothing was bought). HTTP 504 is a timeout, so its record stays. After a timeout, a dropped connection, an unusable answer or an interrupted process, the record stays and later runs refuse that model. Check your Google billing, then pass `--retry` to pay for it again. The first model's saved hearing is kept if the second fails.
9. **One run at a time.** The command holds the directory's write lock for the whole run.
10. **Costs.** `estimated_usd` is halved when Flex served the call. It is `null` when Google's token counts cannot be read. The budget check reserves the Standard price.

Then write the clean English story as described in [Project format](PROJECT-FORMAT.md): full sentences in the narrator's voice, without the asides, with every uncertainty recorded. Keep recordings, transcripts, `hearings.json` and `attempts.json` in the book's private directory.
