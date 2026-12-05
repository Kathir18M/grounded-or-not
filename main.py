"""Command-line entry point for Grounded or Not."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.checker import verify_answer


def main() -> None:
    parser = argparse.ArgumentParser(description="Check whether answer claims are supported by a reference document.")
    parser.add_argument("--reference", help="Reference text. If omitted, --reference-file is required.")
    parser.add_argument("--answer", help="AI-generated answer text. If omitted, --answer-file is required.")
    parser.add_argument("--reference-file", type=Path, help="Path to a UTF-8 reference document.")
    parser.add_argument("--answer-file", type=Path, help="Path to a UTF-8 answer document.")
    args = parser.parse_args()
    if bool(args.reference) == bool(args.reference_file) or bool(args.answer) == bool(args.answer_file):
        parser.error("provide exactly one of --reference/--reference-file and exactly one of --answer/--answer-file")
    reference = args.reference if args.reference is not None else args.reference_file.read_text(encoding="utf-8")
    answer = args.answer if args.answer is not None else args.answer_file.read_text(encoding="utf-8")
    print(json.dumps(verify_answer(reference, answer), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
