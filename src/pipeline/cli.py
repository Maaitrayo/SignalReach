from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from src.pipeline.orchestrator import OutreachOrchestrator
from src.utils.config import load_config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Custom outreach pipeline")
    parser.add_argument(
        "--step",
        required=True,
        choices=[
            "bootstrap",
            "discover",
            "verify-site",
            "crawl",
            "extract-company",
            "extract-agency",
            "build-context",
            "build-prompt",
            "generate",
            "save-output",
            "run-company",
        ],
    )
    parser.add_argument("--company", help="Single company name override.")
    parser.add_argument("--state-file", help="Optional state file path.")
    return parser


def _print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2, default=str))


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    orchestrator = OutreachOrchestrator(load_config())
    state_file = Path(args.state_file) if args.state_file else None

    if args.step == "bootstrap":
        _print_json(orchestrator.bootstrap())
        return 0

    if not args.company:
        parser.error("--company is required for this step")

    if args.step == "discover":
        _print_json(orchestrator.discover(args.company, state_file))
    elif args.step == "verify-site":
        _print_json(orchestrator.verify_site(args.company, state_file))
    elif args.step == "crawl":
        _print_json(orchestrator.crawl(args.company, state_file))
    elif args.step == "extract-company":
        _print_json(orchestrator.extract_company(args.company, state_file))
    elif args.step == "extract-agency":
        _print_json(orchestrator.extract_agency())
    elif args.step == "build-context":
        _print_json(orchestrator.build_context(args.company, state_file))
    elif args.step == "build-prompt":
        _print_json(orchestrator.build_prompt(args.company, state_file))
    elif args.step == "generate":
        _print_json(orchestrator.generate(args.company, state_file))
    elif args.step == "save-output":
        _print_json(orchestrator.save_output(args.company, state_file))
    elif args.step == "run-company":
        _print_json(orchestrator.run_company(args.company, state_file))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
