# Public repository boundary

The shared repository contains toolkit source, tests, documentation, agent skills and neutral examples. Keep real transcripts, adaptations, art, prompts, reviews and output proofs outside the checkout, in the directory `storybook private-dir` prints. Agent reports, working documents and handoffs go there too. Git still ignores `projects/`, `reports/` and `local-references/` in the checkout as a safety net. Back up private work separately.

Keep credentials in the environment or a supported credential store. Keep project names, story details and local paths out of issues, pull requests and CI artifacts. Reduce reports to a synthetic example when possible. See the [security policy](../SECURITY.md) for private reporting.

Before committing, inspect the staged diff and run:

```sh
uv run --locked pytest tests/test_public_tree.py
```

This check rejects tracked files in the private directories and checks both staged and working-tree text for common personal paths and email addresses. Maintainers can add project-specific terms as regular expressions in the private directory's `reports/private-terms.txt` to check an export against their own private material. Review staged images, binary assets, filenames and history separately; the text scan cannot establish what those contain.

If migrating from a private Git repository, copy a reviewed tree into a separate public checkout. Private Git history can retain deleted material and must stay in the private repository.
