# Documentation translations

English is the authoritative source language for CCRH. Machine-generated translations are published under `translations/`:

- `translations/ru/` — Russian;
- `translations/uz/` — Uzbek (Latin script).

## Workflow

GitHub Actions regenerates translated Markdown files when source documentation changes. It can also be started manually from the Actions tab.

The workflow uses local open-source translation models in the GitHub Actions runner; it does not send repository text to a hosted translation API and does not require API keys. Model weights are downloaded from Hugging Face during the run and cached by GitHub Actions where possible.

Current models:
- Russian: `Helsinki-NLP/opus-mt-en-ru` (Apache-2.0).
- Uzbek: `booba-uz/english-uzbek-translation_v3` (Apache-2.0).

Model repositories and revisions may change. The workflow logs the resolved model revision. Model licenses are separate from the CCRH repository's documentation and code licenses.

## Editorial and scientific safeguards

1. English source documents remain authoritative.
2. Generated translations are drafts, not peer-reviewed or professionally certified translations.
3. Scientific claims, mathematical notation, variable names, code blocks, inline code, URLs and link destinations must not be silently altered.
4. Scientific terminology and translations require human review before being cited as authoritative.
5. Correct the English source first; then rerun the workflow. Do not manually edit generated files because the next run will overwrite them.
6. If a translation appears to change a scientific claim, use the English original and report the discrepancy in a GitHub Issue.

## Scope

The first implementation translates Markdown documentation while preserving fenced code blocks, inline code, URLs, HTML tags, Markdown link destinations, headings, list markers and table separators. Markdown layout preservation is tested automatically, but semantic translation quality is not guaranteed by software tests.
