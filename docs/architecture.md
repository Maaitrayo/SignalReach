# System Architecture

## Pipeline

Company Name
    ↓
Company Search
    ↓
Website Verification
    ↓
Site Crawling
    ↓
Content Extraction
    ↓
Context Builder
    ↓
LLM Proposal Generator

## Modules

discovery/
    company_search.py

crawler/
    sitemap_fetcher.py
    site_crawler.py

parser/
    html_parser.py
    pdf_reader.py

context/
    context_builder.py

llm/
    base_llm.py
    mistral_client.py

prompts/
    proposal_prompt.py