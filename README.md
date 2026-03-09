# AI Outreach Agent

AI system that researches companies and generates personalized outreach emails and technical proposals.

## Features

- Company discovery via web search
- Manual website verification before crawling
- Website crawling and content extraction
- Agency PDF ingestion and context building
- Proposal generation with a provider-based LLM layer

## Project Structure

```text
src/
    pipeline/
    discovery/
    crawler/
    parser/
    context/
    prompts/
    llm/
    utils/

data/
    companies.txt
    agency_docs/

outputs/
    state/
    prompts/
    research/
    proposals/
    agency_extracts/
```

## Setup

1. Install dependencies:
   ```powershell
   uv sync --dev
   ```
2. Create `.env` from `.env.example`.
3. Set at least:
   ```env
   USER_AGENT=SignalReach/0.1 (+https://your-domain.com)
   MISTRAL_API_KEY=your_key_here
   ```
4. Add company names to `data/companies.txt`.
5. Put agency PDFs and CVs into `data/agency_docs/`.

## Validate the Environment

Run smoke tests:

```powershell
uv run -m pytest
```

Run the bootstrap step:

```powershell
uv run -m src.pipeline.cli --step bootstrap
```

## Run the Pipeline Step by Step

Use one company first:

```powershell
uv run -m src.pipeline.cli --step discover --company "OpenAI"
uv run -m src.pipeline.cli --step verify-site --company "OpenAI"
uv run -m src.pipeline.cli --step extract-company --company "OpenAI"
uv run -m src.pipeline.cli --step extract-agency
uv run -m src.pipeline.cli --step build-context --company "OpenAI"
uv run -m src.pipeline.cli --step build-prompt --company "OpenAI"
uv run -m src.pipeline.cli --step generate --company "OpenAI"
uv run -m src.pipeline.cli --step save-output --company "OpenAI"
```

`verify-site` is interactive. Enter:
- `1`, `2`, etc. to accept a detected website
- a full URL to correct it
- `skip` to skip the company

## Run the Entire Pipeline for One Company

```powershell
uv run -m src.pipeline.cli --step run-company --company "OpenAI"
```

## Run the Entire Pipeline for Multiple Companies

This processes each company in `data/companies.txt` one at a time and pauses for manual website confirmation.

```powershell
Get-Content data\companies.txt | ForEach-Object {
    $name = $_.Trim()
    if ($name) {
        uv run -m src.pipeline.cli --step run-company --company $name
    }
}
```

## Outputs

- `outputs/state/`: per-company saved state used for resuming runs
- `outputs/research/`: cleaned company research
- `outputs/agency_extracts/`: extracted PDF text
- `outputs/prompts/`: generated prompt previews
- `outputs/proposals/`: final markdown proposals

If a run is interrupted, rerun the same command for the same company. The pipeline reuses the saved state file in `outputs/state/`.
