# Localization Glossary Checker

A small QA tool for translators and localization testers: it checks a translated
file against a project glossary and reports terminology mistakes.
Built as a learning/portfolio project with AI assistance, drawing on real
game-localization QA experience. Python standard library only.

## What it checks

1. **Missing approved term** — the source contains a glossary term, but the
   target does not contain the approved translation.
2. **Forbidden term used** — the target contains a translation the glossary
   explicitly forbids.

Matching is case-insensitive, so it also works for Chinese source text.

## Input formats

Glossary (`sample_glossary.csv`):

```csv
source_term,approved_translation,forbidden_translations
guild,gildia;gildii;gildię,cech;cechu
quest,zadanie;zadania,misja;misję;misji
```

Both translation columns accept `;`-separated variants, so inflected Polish
forms (gildia / gildii / gildię) are all recognised as correct.

Translation (`sample_translation.csv`):

```csv
source_text,target_text
Join the guild.,Dołącz do gildia.
```

## Usage

```bash
python3 glossary_checker.py sample_glossary.csv sample_translation.csv --report report.csv
```

The sample intentionally contains two mistranslated segments, so the tool reports them and
exits with status `1` (useful in scripts and CI). A clean file exits with `0`.

## Tests

```bash
python3 -m unittest -v
```

## 中文说明

本地化术语检查小工具：把译文和项目术语表对照，自动标出「未使用规定译法」
和「使用了禁用译法」两种常见 QA 问题，并生成 CSV 报告。示例是英→波游戏文本。
