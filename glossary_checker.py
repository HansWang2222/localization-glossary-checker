#!/usr/bin/env python3
"""Check a translation against a project glossary.

Inputs
------
Glossary CSV with columns:
    source_term, approved_translation, forbidden_translations
    Both translation columns are ';'-separated lists, so inflected forms
    (common in Polish) can be listed, e.g. ``gildia;gildii;gildię``.
    forbidden_translations may be empty.

Translation CSV with columns:
    source_text, target_text

Checks
------
1. If the source text contains a glossary term, the target text should
   contain the approved translation.
2. The target text must not contain any forbidden translation.

The tool writes a CSV report of every issue and exits with status 1 when
issues are found, so it can be used in a simple QA pipeline. Matching is
case-insensitive substring matching, which also works for Chinese source
text where word boundaries do not exist.
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class GlossaryEntry:
    source_term: str
    approved: list[str]
    forbidden: list[str]

    def __post_init__(self):
        if isinstance(self.approved, str):
            self.approved = [self.approved]


@dataclass
class Issue:
    row: int
    issue_type: str
    source_term: str
    expected: str
    found: str
    source_text: str
    target_text: str


def load_glossary(path: Path) -> list[GlossaryEntry]:
    entries = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            source = (row.get("source_term") or "").strip()
            approved_raw = row.get("approved_translation") or ""
            approved = [item.strip() for item in approved_raw.split(";") if item.strip()]
            forbidden_raw = row.get("forbidden_translations") or ""
            forbidden = [item.strip() for item in forbidden_raw.split(";") if item.strip()]
            if source and approved:
                entries.append(GlossaryEntry(source, approved, forbidden))
    return entries


def load_translation(path: Path) -> list[tuple[str, str]]:
    pairs = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            pairs.append(
                (
                    (row.get("source_text") or "").strip(),
                    (row.get("target_text") or "").strip(),
                )
            )
    return pairs


def check(pairs: list[tuple[str, str]], glossary: list[GlossaryEntry]) -> list[Issue]:
    issues: list[Issue] = []
    for index, (source_text, target_text) in enumerate(pairs, start=2):  # row 1 = header
        source_lower = source_text.lower()
        target_lower = target_text.lower()
        for entry in glossary:
            if entry.source_term.lower() in source_lower:
                if not any(form.lower() in target_lower for form in entry.approved):
                    issues.append(
                        Issue(
                            row=index,
                            issue_type="approved_translation_missing",
                            source_term=entry.source_term,
                            expected="; ".join(entry.approved),
                            found="",
                            source_text=source_text,
                            target_text=target_text,
                        )
                    )
            for bad in entry.forbidden:
                if bad.lower() in target_lower:
                    issues.append(
                        Issue(
                            row=index,
                            issue_type="forbidden_translation_used",
                            source_term=entry.source_term,
                            expected="; ".join(entry.approved),
                            found=bad,
                            source_text=source_text,
                            target_text=target_text,
                        )
                    )
    return issues


def write_report(issues: list[Issue], path: Path) -> None:
    fields = [
        "row",
        "issue_type",
        "source_term",
        "expected",
        "found",
        "source_text",
        "target_text",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for issue in issues:
            writer.writerow({field: getattr(issue, field) for field in fields})


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a translation against a glossary.")
    parser.add_argument("glossary", type=Path, help="glossary CSV")
    parser.add_argument("translation", type=Path, help="translation CSV (source_text,target_text)")
    parser.add_argument("--report", type=Path, default=Path("glossary_report.csv"))
    args = parser.parse_args(argv)

    for path in (args.glossary, args.translation):
        if not path.exists():
            print(f"File not found: {path}", file=sys.stderr)
            return 2

    glossary = load_glossary(args.glossary)
    pairs = load_translation(args.translation)
    issues = check(pairs, glossary)
    write_report(issues, args.report)

    print(f"Checked {len(pairs)} segments against {len(glossary)} glossary terms.")
    print(f"Issues found: {len(issues)} (report: {args.report})")
    for issue in issues:
        print(f"  row {issue.row}: {issue.issue_type} — {issue.source_term!r}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
