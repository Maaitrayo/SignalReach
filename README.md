# SignalReach

SignalReach is a Python 3.12 outreach pipeline that researches a company, extracts signals from its website, combines that with agency documents, and generates a personalized outreach email plus proposal content.

## Current Capabilities

- Company discovery with search candidate scoring
- Manual website verification before crawling
- Sitemap-assisted crawling with page and depth limits
- HTML cleaning plus LLM-based extraction of structured contact information
- PDF ingestion for agency docs
- Context assembly and prompt generation
- Mistral-backed contact extraction and proposal generation
- Persistent per-company state for resumable runs

## Project Layout

```text
src/
    context/
    crawler/
    discovery/
    llm/
    parser/
    pipeline/
    prompts/
    utils/
    main.py

tests/
    test_company_input.py
    test_context_builder.py
    test_html_parser.py
    test_html_signals.py
    test_output_manager.py

docs/
    architecture.md
    code_guidelines.md
    prompt_strategy.md
    roadmap.md

data/
    companies.txt
    agency_docs/

outputs/
    agency_extracts/
    prompts/
    proposals/
    research/
    state/
```

## Setup

1. Install dependencies:
   ```powershell
   uv sync --dev
   ```
2. Copy `.env.example` to `.env`.
3. Set the required values:
   ```env
   USER_AGENT=SignalReach/0.1 (+https://your-domain.com)
   MISTRAL_API_KEY=your_key_here
   ```
4. Add target companies to `data/companies.txt`.
5. Place agency PDFs in `data/agency_docs/`.

## Configuration

The pipeline reads configuration from `.env`.

```env
MISTRAL_API_KEY=
USER_AGENT=custom-outreach/0.1 (+https://example.com)
COMPANIES_FILE=data/companies.txt
AGENCY_DOCS_DIR=data/agency_docs
OUTPUT_DIR=outputs
MISTRAL_MODEL=mistral-small-latest
CRAWL_MAX_PAGES=12
CRAWL_MAX_DEPTH=1
AGENCY_CONTEXT_MODE=excerpt
AGENCY_CONTEXT_CHAR_LIMIT=1500
```

## Available Modes

`AGENCY_CONTEXT_MODE` controls how agency documents are included in the combined context. The available modes are:

- `excerpt`: include up to `AGENCY_CONTEXT_CHAR_LIMIT` characters from each document
- `summary`: include a shorter truncated version, capped at the lower of `AGENCY_CONTEXT_CHAR_LIMIT` and 600 characters
- `full`: include the full extracted text of each document

If `AGENCY_CONTEXT_MODE` is omitted, the default is `excerpt`.

## Validate the Project

Run tests:

```powershell
uv run pytest
```

Run the bootstrap step to create expected directories and confirm config loading:

```powershell
uv run -m src.pipeline.cli --step bootstrap
```

## CLI Steps

The pipeline currently exposes these steps:

- `bootstrap`
- `discover`
- `verify-site`
- `crawl`
- `extract-company`
- `extract-agency`
- `build-context`
- `build-prompt`
- `generate`
- `save-output`
- `run-company`

Use `--company` for every step except `bootstrap`.

## Step-by-Step Run

```powershell
uv run -m src.pipeline.cli --step discover --company "OpenAI"
uv run -m src.pipeline.cli --step verify-site --company "OpenAI"
uv run -m src.pipeline.cli --step crawl --company "OpenAI"
uv run -m src.pipeline.cli --step extract-company --company "OpenAI"
uv run -m src.pipeline.cli --step extract-agency --company "OpenAI"
uv run -m src.pipeline.cli --step build-context --company "OpenAI"
uv run -m src.pipeline.cli --step build-prompt --company "OpenAI"
uv run -m src.pipeline.cli --step generate --company "OpenAI"
uv run -m src.pipeline.cli --step save-output --company "OpenAI"
```

`verify-site` is interactive. Enter:

- `1`, `2`, and so on to accept a suggested website
- a full URL to override the detected result
- `skip` to skip the company

## Run One Company End to End

```powershell
uv run -m src.pipeline.cli --step run-company --company "OpenAI"
```

## Run Multiple Companies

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

- `outputs/state/`: serialized pipeline state for resumable runs
- `outputs/research/`: extracted company research with structured contact data and cleaned site content
- `outputs/agency_extracts/`: extracted agency document text
- `outputs/prompts/`: prompt payload previews
- `outputs/proposals/`: generated markdown output with email, proposal outline, proposal, and suggestions

If a run is interrupted, rerun the same command for the same company. The pipeline will reuse the saved state from `outputs/state/` unless you override it with `--state-file`.
