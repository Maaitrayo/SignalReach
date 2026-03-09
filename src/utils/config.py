from __future__ import annotations

import os
import platform
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field


class AppConfig(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    mistral_api_key: str | None = Field(alias="MISTRAL_API_KEY")
    user_agent: str = Field(alias="USER_AGENT")
    companies_file: Path = Field(alias="COMPANIES_FILE")
    agency_docs_dir: Path = Field(alias="AGENCY_DOCS_DIR")
    output_dir: Path = Field(alias="OUTPUT_DIR")
    mistral_model: str = Field(alias="MISTRAL_MODEL")
    crawl_max_pages: int = Field(alias="CRAWL_MAX_PAGES")
    crawl_max_depth: int = Field(alias="CRAWL_MAX_DEPTH")
    agency_context_mode: str = Field(alias="AGENCY_CONTEXT_MODE")
    agency_context_char_limit: int = Field(alias="AGENCY_CONTEXT_CHAR_LIMIT")
    python_version: str = platform.python_version()

    def ensure_directories(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        for name in ("state", "prompts", "proposals", "research", "agency_extracts"):
            (self.output_dir / name).mkdir(parents=True, exist_ok=True)
        self.agency_docs_dir.mkdir(parents=True, exist_ok=True)
        self.companies_file.parent.mkdir(parents=True, exist_ok=True)
        if not self.companies_file.exists():
            self.companies_file.write_text("", encoding="utf-8")


def load_config() -> AppConfig:
    load_dotenv()
    return AppConfig.model_validate(
        {
            "MISTRAL_API_KEY": os.getenv("MISTRAL_API_KEY"),
            "USER_AGENT": _require_env("USER_AGENT"),
            "COMPANIES_FILE": Path(os.getenv("COMPANIES_FILE", "data/companies.txt")),
            "AGENCY_DOCS_DIR": Path(os.getenv("AGENCY_DOCS_DIR", "data/agency_docs")),
            "OUTPUT_DIR": Path(os.getenv("OUTPUT_DIR", "outputs")),
            "MISTRAL_MODEL": os.getenv("MISTRAL_MODEL", "mistral-small-latest"),
            "CRAWL_MAX_PAGES": int(os.getenv("CRAWL_MAX_PAGES", "12")),
            "CRAWL_MAX_DEPTH": int(os.getenv("CRAWL_MAX_DEPTH", "1")),
            "AGENCY_CONTEXT_MODE": os.getenv("AGENCY_CONTEXT_MODE", "excerpt"),
            "AGENCY_CONTEXT_CHAR_LIMIT": int(os.getenv("AGENCY_CONTEXT_CHAR_LIMIT", "1500")),
        }
    )


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value
