# Choosing and setting up the image provider

The toolkit draws pictures through one image provider per project, chosen by the owner. It never switches provider on its own.

Start with:

```sh
storybook provider status PROJECT
```

It says which provider the project uses, whether a Gemini API key can be found, and what to do next.

## Option 1: Google Gemini API (pay per image)

1. Open Google AI Studio (aistudio.google.com), sign in, choose **Get API key** and create a key in a project with billing enabled. Each image costs a few cents (about USD 0.03-0.05 per output image, plus input and thinking tokens); the journal records an upper-bound estimate for every call, and Google AI Studio billing is authoritative.
2. Store the key on a Mac with `storybook provider set-key` and paste it into the system prompt. It goes into the login Keychain, never into the project or your shell history. On Linux or Windows, set `GEMINI_API_KEY` in your shell profile instead. The Keychain item is named `Storybook Toolkit Gemini API`; set `STORYBOOK_KEYCHAIN_SERVICE` to use a key stored under another name.
3. Record the choice: `storybook provider choose PROJECT gemini-api --owner "Your name"`.
4. Check without spending: `storybook edition gemini-probe PROJECT SLOT`, then dry-run any call with `storybook edition gemini PROJECT SLOT --dry-run`.

## Option 2: a subscription tool you already pay for (Codex, ChatGPT)

Some subscriptions include image generation in the tool itself (for example Codex or ChatGPT). There is no API key: your agent operates the tool in its own interface and saves each image.

1. Record the choice: `storybook provider choose PROJECT subscription --tool codex --owner "Your name"` (or `--tool chatgpt`, `--tool other`).
2. Every image still goes through the journal: `storybook edition art-round` freezes a small round, `art-start` records the exact prompt and inputs before each request, `art-capture` saves the returned file, and `art-review` records the frozen checks. Assign a passing image with an `assign` revision that names the round and attempt.
3. The subscription covers the cost, so the journal counts calls and retries but no dollars.

## Cost order

Start at the cheapest rung the owner accepts, and move up only when a picture has failed its review there.

1. **A tool the owner already pays for** (option 2). It adds no cost per image. Google's price list had no free tier for image output when checked on 22 December 2026. If a provider the toolkit supports adds one, start there.
2. **The cheapest supported model on a paid Gemini key.** Billing enabled puts a project on Tier 1, the first paid tier. Tiers change rate limits and spending caps; the model and the image size set the price. The toolkit supports `gemini-nano-banana-2.1`, which has the lowest standard price at 1K and 2K. Use 1K for reference drawings; the adapter already uses it for colouring pictures.
3. **One targeted edit** of a picture with a local defect, before any fresh attempt. Restage the scene before trying a new composition.
4. **A dearer model**, with the owner's yes to its price. The toolkit has no adapter for one yet, so this rung needs a toolkit change first.

| Model | 1K image | 2K image | In the toolkit |
| --- | --- | --- | --- |
| `gemini-nano-banana-2.1` | USD 0.0336 | USD 0.0504 | yes |
| `gemini-nano-banana-3` | USD 0.0336 | USD 0.0504 | no |
| `gemini-3.1-flash-image` | USD 0.067 | USD 0.101 | no |

These are standard output prices from [Google pricing](https://ai.google.dev/gemini-api/docs/pricing), checked 22 December 2026. Google's Batch API halves the first two and is not implemented. Keep one model for a whole book where you can, since a change of model can change the style.

**Voice recordings are different.** Send a personal recording only through a paid key. Google may use free-tier content to improve its products.

## Switching

To switch provider, the owner runs `provider choose` again. A failed or paused provider call never falls back to another provider automatically.
