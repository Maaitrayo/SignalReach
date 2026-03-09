from __future__ import annotations

from pathlib import Path

from pdfminer.high_level import extract_text

from src.utils.models import AgencyDocument


class PdfReader:
    def read_folder(self, folder: Path) -> list[AgencyDocument]:
        documents: list[AgencyDocument] = []
        for path in sorted(folder.glob("*.pdf")):
            documents.append(AgencyDocument(path=path, text=extract_text(str(path)).strip()))
        return documents
