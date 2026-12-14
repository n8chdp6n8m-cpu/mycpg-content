# MaHTAS CPG monitoring

This repository contains an opt-in GitHub Actions workflow that checks the official MOH CPG listing and MaHTAS publications catalogue weekly. When it finds a CPG that is not summarized here, a CPG with no summary, or a newer edition, it tries to resolve an official PDF and creates a **draft-only** summary in `.drafts/mahtas/`.

The workflow opens or updates a pull request. It never edits the app's live `cpgs.json`, never changes Android/iOS code, and never merges its own pull request. A reviewer must verify the source, every page citation, each clinical statement, and any overlap with an existing CPG before manually applying approved text to the content scripts.

## Enable summary generation

The catalogue check can run without an API key, but it cannot draft summaries. To enable drafting, add a repository Actions secret:

1. Open **Settings → Secrets and variables → Actions**.
2. Create repository secret `OPENAI_API_KEY`.
3. Run **Actions → MaHTAS CPG monitor → Run workflow** to try it immediately.

The workflow calls the OpenAI Responses API with model `gpt-6-luna` by default. Current listed standard rates are $0.10 per million input tokens and $0.50 per million output tokens; check the live pricing before use. API usage is billed separately from ChatGPT Plus. Do not paste an API key into chat, source files, workflow logs, or pull requests. Set a spending limit on the API account before enabling scheduled generation. The repository must also allow GitHub Actions to create pull requests under **Settings → Actions → General → Workflow permissions**.

## Guardrails and current limits

- The source PDF is fetched into the runner's temporary memory for hashing, then passed to the API by its official URL; PDFs are not committed to Git.
- The summary is constrained to JSON fields for title, edition, year, sections, page references, uncertainty, and reviewer notes. It is displayed in a review-only Markdown file.
- Only three draft summaries are generated per scheduled run by default to limit spend. PDF fingerprints are checked in rotating batches of up to 20 per run. The workflow can be run manually after reviewing its output.
- If no direct PDF is found, or the catalogue cannot be fetched, the report says so instead of inventing a summary.
- The official MOH page presents status icons whose meanings may require site-specific parsing. Review status (current, updating, needs update, withdrawn) before using any candidate.
- MaHTAS catalogue markup and download links can change. A failed or ambiguous extraction should be treated as a monitoring failure and fixed before relying on the workflow.
- The state file stores PDF fingerprints for baseline and pending records. A pending summary remains eligible for drafting when the API secret is added later.

## Source pages

- MOH official CPG list: https://www.moh.gov.my/en/publications-and-reports/policies-act-policies-guide-lines/penerbitan-klinikal/senarai-penerbitan-klinikal/panduan-amalan-klinikal-cpg
- MaHTAS publications catalogue: https://mymahtas.moh.gov.my/index.php/docman-list/publications/cpg-list
