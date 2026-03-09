from __future__ import annotations

from pathlib import Path


def load_company_names(companies_file: Path) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for raw_line in companies_file.read_text(encoding="utf-8").splitlines():
        name = raw_line.strip()
        if not name:
            continue
        key = name.casefold()
        if key in seen:
            continue
        seen.add(key)
        names.append(name)
    return names
