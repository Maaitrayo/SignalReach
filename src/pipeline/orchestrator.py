from __future__ import annotations

import json
from pathlib import Path

import requests

from src.context.context_builder import ContextBuilder
from src.crawler.site_crawler import SiteCrawler
from src.crawler.sitemap_fetcher import SitemapFetcher
from src.discovery.company_search import CompanySearcher
from src.llm.contact_extractor import CompanyContactExtractor
from src.discovery.verification import prompt_for_website_confirmation
from src.llm.mistral_client import MistralClient
from src.parser.pdf_reader import PdfReader
from src.prompts.proposal_prompt import PromptBuilder
from src.utils.config import AppConfig
from src.utils.models import CompanyResearch, PipelineState, VerificationResult
from src.utils.output_manager import OutputManager


class OutreachOrchestrator:
    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": config.user_agent})
        self._searcher = CompanySearcher()
        self._sitemap_fetcher = SitemapFetcher(self._session)
        self._crawler = SiteCrawler(self._session, config.crawl_max_pages, config.crawl_max_depth)
        self._pdf_reader = PdfReader()
        self._context_builder = ContextBuilder()
        self._prompt_builder = PromptBuilder()
        self._output_manager = OutputManager(config.output_dir)

    def bootstrap(self) -> dict[str, object]:
        self._config.ensure_directories()
        return {
            "python": self._config.python_version,
            "companies_file": str(self._config.companies_file),
            "agency_docs_dir": str(self._config.agency_docs_dir),
            "output_dir": str(self._config.output_dir),
            "mistral_model": self._config.mistral_model,
        }

    def discover(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        state.search_candidates = self._searcher.search(company_name)
        self._save_state(state, state_file)
        return state.to_dict()

    def verify_site(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if not state.search_candidates:
            state.search_candidates = self._searcher.search(company_name)
        state.verification = prompt_for_website_confirmation(company_name, state.search_candidates)
        self._save_state(state, state_file)
        return state.to_dict()

    def crawl(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        verified_url = self._require_verified_url(state.verification)
        seed_urls = self._sitemap_fetcher.fetch(verified_url)[: self._config.crawl_max_pages]
        state.crawled_pages = self._crawler.crawl(verified_url, seed_urls=seed_urls)
        self._save_state(state, state_file)
        return state.to_dict()

    def extract_company(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if not state.crawled_pages:
            self.crawl(company_name, state_file)
            state = self._load_state(company_name, state_file)
        if not self._config.mistral_api_key:
            raise ValueError("MISTRAL_API_KEY is required for the extract-company step.")

        sections: list[str] = []
        for page in state.crawled_pages:
            sections.append(f"# {page.title or page.url}\nURL: {page.url}\n{page.cleaned_text}")

        contact_profile = CompanyContactExtractor(
            MistralClient(self._config.mistral_api_key, self._config.mistral_model)
        ).extract(
            company_name=company_name,
            verified_url=self._require_verified_url(state.verification),
            cleaned_site_text="\n\n".join(sections).strip(),
        )
        state.company_research = CompanyResearch(
            company_name=company_name,
            verified_url=self._require_verified_url(state.verification),
            page_count=len(state.crawled_pages),
            cleaned_text="\n\n".join(sections).strip(),
            contact_profile=contact_profile,
        )
        self._output_manager.save_research(state.company_research)
        self._save_state(state, state_file)
        return state.to_dict()

    def extract_agency(self) -> dict[str, object]:
        documents = self._pdf_reader.read_folder(self._config.agency_docs_dir)
        self._output_manager.save_agency_extracts(documents)
        return {"documents": [document.to_dict() for document in documents]}

    def build_context(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if state.company_research is None:
            self.extract_company(company_name, state_file)
            state = self._load_state(company_name, state_file)
        agency_documents = self._pdf_reader.read_folder(self._config.agency_docs_dir)
        state.combined_context = self._context_builder.build(
            state.company_research,
            agency_documents,
            self._config.agency_context_mode,
            self._config.agency_context_char_limit,
        )
        self._save_state(state, state_file)
        return state.to_dict()

    def build_prompt(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if state.combined_context is None:
            self.build_context(company_name, state_file)
            state = self._load_state(company_name, state_file)
        state.prompt = self._prompt_builder.build(state.combined_context)
        self._output_manager.save_prompt(company_name, state.prompt)
        self._save_state(state, state_file)
        return state.to_dict()

    def generate(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if state.prompt is None:
            self.build_prompt(company_name, state_file)
            state = self._load_state(company_name, state_file)
        if not self._config.mistral_api_key:
            raise ValueError("MISTRAL_API_KEY is required for the generate step.")
        client = MistralClient(self._config.mistral_api_key, self._config.mistral_model)
        state.proposal_bundle = client.generate(state.prompt)
        self._save_state(state, state_file)
        return state.to_dict()

    def save_output(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        state = self._load_state(company_name, state_file)
        if state.proposal_bundle is None:
            self.generate(company_name, state_file)
            state = self._load_state(company_name, state_file)
        output_path = self._output_manager.save_bundle(
            company_name,
            self._require_verified_url(state.verification),
            state.proposal_bundle,
        )
        return {"output_path": str(output_path)}

    def run_company(self, company_name: str, state_file: Path | None = None) -> dict[str, object]:
        self.discover(company_name, state_file)
        self.verify_site(company_name, state_file)
        self.extract_company(company_name, state_file)
        self.build_prompt(company_name, state_file)
        self.generate(company_name, state_file)
        return self.save_output(company_name, state_file)

    def _load_state(self, company_name: str, state_file: Path | None) -> PipelineState:
        path = self._resolve_state_file(company_name, state_file)
        if path.exists():
            return PipelineState.from_dict(json.loads(path.read_text(encoding="utf-8")))
        return PipelineState(company_name=company_name)

    def _save_state(self, state: PipelineState, state_file: Path | None) -> None:
        path = self._resolve_state_file(state.company_name, state_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(state.to_dict(), indent=2), encoding="utf-8")

    def _resolve_state_file(self, company_name: str, state_file: Path | None) -> Path:
        if state_file is not None:
            return state_file
        slug = self._output_manager.slugify(company_name)
        return self._config.output_dir / "state" / f"{slug}.json"

    @staticmethod
    def _require_verified_url(verification: VerificationResult | None) -> str:
        if verification is None or not verification.verified_url:
            raise ValueError("Verified website URL is required before continuing.")
        return verification.verified_url
