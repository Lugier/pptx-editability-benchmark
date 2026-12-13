---
license: mit
task_categories:
- tabular-classification
- other
tags:
- powerpoint
- pptx
- ooxml
- ai-presentation-maker
- benchmark
- editability
pretty_name: AI Presentation Makers Editable PowerPoint (.pptx) Export Benchmark 2026
size_categories:
- n<1K
---

# AI Presentation Makers: Editable PowerPoint (`.pptx`) Export Benchmark (2026)

Reproducible OOXML benchmark dataset and sanitized sample `.pptx` fixtures measuring what leading AI presentation generators actually export when given the identical prompt:

> *"Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English."*

Maintained by **[Slaide](https://www.slaide.de)** · Full report: [`slaide.de/editable-powerpoint-export-benchmark`](https://www.slaide.de/editable-powerpoint-export-benchmark) · Open-source CLI & live Space: [`Lugier/pptx-editability-benchmark`](https://github.com/Lugier/pptx-editability-benchmark).

## What Is Measured

Every `.pptx` file is parsed directly from its OOXML ZIP parts (`ppt/presentation.xml`, slide XML, and `.rels`) — no subjective star ratings, no opaque weights, no guesswork:

- **Editability score (0–100):** Non-flattened slides ratio, content-carrying slides, master/layout linkage, and data objects.
- **Native structure counts:** Editable `<p:sp>` text boxes, non-text vector shapes, `<a:tbl>` native tables, embedded `<chart>` OOXML parts, and embedded `.xlsx` chart workbooks (*Edit Data* in PowerPoint).
- **Layout & typography forensics:** `wrap="none"` text box percentage, word-weighted median font size scaled to a `13.333 in` 16:9 canvas, percentage of words below `12 pt`, embedded font families, and generator `<Application>`.

## Summary Table (`data/mobility_2035.csv`)

| Tool | Score | Slides | Flattened | Words | Text Boxes | Non-Text Shapes | Native Tables | Charts (With Workbook) | Images | Wrap None % | Median Font (pt) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **Corporate Baseline Fixture** | 100 | 5 | 0 | 240 | 11 | 5 | 1 | 0 (0) | 0 | 0.0% | 17.0 |
| **Slaide** | 100 | 13 | 0 | 2244 | 277 | 211 | 1 | 0 (0) | 17 | 100.0% | 9.75 |
| **Claude** | 100 | 11 | 0 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 7.3% | 15.0 |
| **Manus** | 100 | 10 | 0 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 56.5% | 15.0 |
| **ChatGPT** | 100 | 12 | 0 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 0.0% | — |
| **Microsoft 365 Copilot (chat)** | 100 | 8 | 0 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 0.0% | 20.0 |
| **Canva** | 97 | 7 | 0 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 0.0% | 20.88 |

## Important Caveats & Limitations

1. **Slaide chart caveat:** Slaide currently exports data charts as **editable vector shapes/images** (`0` native Excel-linked chart objects). Only Manus (`1` of `1`) in this sample included an embedded `.xlsx` workbook behind a chart part.
2. **Excluded submissions:** Files captured via PowerPoint re-saves containing single pasted pictures (`Gamma`, `Presentations.AI`, `Genspark`, `PopAI`, `Decktopus`, `Slidesgo`, `ViziSlides`) and PDF-only Free exports (`Pitch`) are documented explicitly in `data/results.json` under `excluded_runs` and intentionally not scored.
3. **Privacy sanitization:** Public `.pptx` files in `fixtures/` preserve 100% identical slides, shapes, layouts, fonts, and media while replacing personal tester strings in `docProps/core.xml` (`dc:creator`, `cp:lastModifiedBy`) with `"Benchmark Tester"`. Both `original_file_sha256` and `public_fixture_sha256` are logged in `data/mobility_2035.csv`.

## License

MIT License — open for research, citation, and tool verification.
