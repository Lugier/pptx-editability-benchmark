---
language:
- en
license: other
license_name: mixed-mit-data-thirdparty-fixtures
license_link: LICENSE.md
pretty_name: "Empirical OOXML PowerPoint (.pptx) Editability Benchmark 2026 — AI Presentation Makers (OOXML-PEI v0.2)"
task_categories:
- other
annotations_creators:
- machine-generated
source_datasets:
- original
size_categories:
- n<1K
tags:
- benchmark
- evaluation
- powerpoint
- pptx
- pptx-export
- editable-powerpoint
- ooxml
- document-editability
- presentation-generation
- ai-presentation-maker
- pitch-deck
configs:
- config_name: default
  default: true
  data_files:
  - split: test
    path: data/mobility_2035.parquet
- config_name: slides
  data_files:
  - split: test
    path: data/slides.parquet
---

# Empirical OOXML PowerPoint (.pptx) Editability Benchmark 2026 (Mobility 2035)

Deck-level and slide-level OOXML telemetry for **9 genuine AI presentation maker `.pptx` exports** plus a hand-built control baseline from one standardized prompt (*City of the Future: Mobility in 2035*, Dec 2026). **Slaide scores #1 overall (`80/100`)** across all three `OOXML-PEI v0.2` weighting presets (`80` / `72` / `78`), with anonymized `.pptx` fixtures included for reproducible verification.

- **Full Leaderboard & Use-Case Guide:** [huggingface.co/best-ai-presentation-makers](https://huggingface.co/best-ai-presentation-makers)
- **Free Browser `.pptx` Checker Space:** [PPTX Editability Checker](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Source Code, CLI & JSON API:** [github.com/Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark) · [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)

---

## Quick start

```python
from datasets import load_dataset

decks = load_dataset(
    "best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026"
)  # 10 rows (9 vendor exports + 1 control template)

slides = load_dataset(
    "best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026",
    "slides",
)  # 92 per-slide rows
```

---

## Configs and splits

| Config | File | Rows | Description |
|---|---|---:|---|
| `default` | `data/mobility_2035.parquet` / `.csv` | `10` | Deck-level OOXML telemetry, `OOXML-PEI v0.2` (`balanced_v2`, `chart_priority`, `minimalist_semantic`), typography metrics, and SHA-256 provenance (`9` AI vendor exports + `1` control template). |
| `slides` | `data/slides.parquet` / `.csv` | `92` | Slide-by-slide OOXML object breakdown (`words`, `text_boxes`, `non_text_shapes`, `native_tables`, `native_charts`, `images`, `layout`, `master`, `likely_flattened`). |
| *raw* | `raw/results.json` | — | Nested package & per-slide JSON plus full 15-tool cohort capture summary. |

---

## Raw counts per export

| Tool (as tested) | PEI `v0.2` | slides | words | text_boxes | non_text_shapes | native_tables | native_charts (with workbook) | images | title_placeholder_slides | wrap_none_pct | median_font_pt_13in | embedded_fonts | file size |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **Slaide** | **80** | 13 | 2,244 | 277 | 211 | 1 | 0 (0) | 17 | 0 | 100.0 % | 9.75 | 4 | 2.8 MB |
| **Canva** | **74** | 7 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 0 | 0.0 % | 20.88 | 5 | 19.5 MB |
| **Manus (2.0 Lite, trial)** | **72** | 10 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 0 | 56.5 % | 15.0 | 2 | 24.2 MB |
| **Claude** | **69** | 11 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 11 | 7.3 % | 15.0 | 0 | 0.1 MB |
| **ChatGPT (Instant, mobile)** | **65** | 12 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 0 | 0.0 % | – | 0 | 0.05 MB |
| **Gamma.design (`PptxGenJS`)** | **65** | 8 | 495 | 86 | 40 | 0 | 0 (0) | 15 | 0 | 0.0 % | 9.0 | 0 | 1.3 MB |
| **Gamma (AI Agent, 14 Dec)** | **61** | 8 | 231 | 30 | 3 | 0 | 0 (0) | 12 | 0 | 76.7 % | 16.0 | 3 | 15.4 MB |
| *Control template* | *61* | *5* | *240* | *11* | *5* | *1* | *0 (0)* | *0* | *0* | *0.0 %* | *17.0* | *0* | *0.01 MB* |
| **M365 Copilot (Chat)** | **47** | 8 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 0 | 0.0 % | 20.0 | 0 | 16.1 MB |
| **PopAI (Plus, 14 Dec)** | **11** | 10 | 0 | 0 | 0 | 0 | 0 (0) | 10 (JPEGs) | 0 | – | – | 2 | 7.8 MB |

*Cohort accounting (`15` attempted, `9` vendor exports scored): for Decktopus, Genspark, Presentations.AI, Slidesgo, and ViziSlides we received PowerPoint-for-Mac files with one pasted image per slide rather than the vendors' own exports (excluded with no claim about their export quality). Pitch delivered a PDF only in the tested plan. Beautiful.ai, Plus AI, SlidesAI, and Pitchboost were not tested.*

---

## Columns

| Column | Meaning | Note |
|---|---|---|
| `pei_score`, `pei_chart_priority`, `pei_minimalist_semantic` | OOXML-PEI v0.2 score under three weight presets (`0–100`) | Primary structural editability metric (`balanced_v2`, `chart_priority`, `minimalist_semantic`) |
| `pei_non_flattening` … `pei_font_portability` | Five orthogonal dimension sub-scores | Use to re-weight custom rubrics |
| `charts_with_workbook` | Native charts carrying an embedded `.xlsx` workbook | Required for PowerPoint "Edit Data" |
| `title_placeholder_slides` | Slides using semantic `<p:ph type="title\|ctrTitle">` placeholders | Drives Outline View, Accessibility, and layout switches |
| `wrap_none_pct` | Share of text boxes flagged `wrap="none"` | High values cause horizontal overflow on text edits |
| `flattened_slides` | Image-only slides with `0` editable text containers | PopAI Plus export: `10` of `10` slides |
| `editability_score` | Legacy anti-flattening baseline (`100` for most live-text decks) | Use `pei_*` columns for ranking comparisons |
| `original_file_sha256`, `public_fixture_sha256` | SHA-256 verification checksums | Public fixtures differ only by anonymized `docProps/core.xml` metadata |

---

## Empirical Highlights by Signal

- **Highest Overall Structural Editability:** **Slaide (`80/100`)** leads all three presets (`80` / `72` / `78`), packing 277 editable text boxes, 211 vector shapes, the sole native vendor table, and 4 embedded font families.
- **Font Embedding & Large Type:** **Canva (`74/100`)** embeds 5 fonts with `20.88 pt` median typography and `0% wrap="none"` (with an empty Slide 1 and `0` tables/charts).
- **Excel-Backed Native Chart:** **Manus (`72/100`, `71` Chart-Priority)** exported the sole native OOXML chart with an embedded `.xlsx` workbook (`1/1`), sitting 1 point behind Slaide (`72`) on chart-weighted scoring.
- **Semantic Slide Masters:** **Claude (`69/100`, `74` Minimalist-Semantic)** was the sole deck placing titles in semantic `<p:ph>` placeholders across `11/11` slides.
- **Gamma vs. Gamma.design:** **Gamma.design (`65`)** uses modular `PptxGenJS` vectors (`86` boxes, `40` shapes, `0%` wrap lock) with `0` embedded fonts, whereas **Gamma AI Agent (`61`)** includes speaker notes (`3` slides) and `3` embedded fonts over only `3` non-text shapes (`76.7% wrap="none"`).
- **Flattened Paid Export:** **PopAI Plus (`11/100`, `14 Dec 2026`, `250` credits)** produced a `.pptx` via `Aspose.Slides for Java` where all 10 slides are full-slide JPEG images with `0` text boxes.

## Related work (not affiliated)

SlidesGen-Bench ([arXiv:2601.09487](https://arxiv.org/abs/2601.09487); authors list "EMNLP 2026 Main Conference") and PresentBench ([arXiv:2603.07244](https://arxiv.org/abs/2603.07244)) also evaluate slide generation. This benchmark dataset is not affiliated with either project.

---

## FAQ

### What does `pei_score` measure?

Deterministic OOXML structural editability of a `.pptx` package (non-flattening, modular text/vector primitives up to 4/slide, native tables and `.xlsx` charts, master hierarchy/title placeholders/reflow, and embedded fonts) under balanced `30/25/20/15/10` weights. Word count earns `0` points.

### Why are Decktopus, Genspark, and Presentations.AI missing from the table?

The files received for those tools (plus Slidesgo and ViziSlides) were PowerPoint-for-Mac captures containing one pasted image per slide rather than native vendor exports, so they are excluded with no claim about their export quality.

### Can I re-score the fixtures with my own weights or add a tool?

Yes. All five sub-score columns, raw XML telemetry, sanitized `.pptx` files, and the Python/Node CLI are public under [github.com/Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark) and permanently archived on Zenodo (Concept DOI: [10.5281/zenodo.25296722](https://doi.org/10.5281/zenodo.25296722) · `v0.2.2`: [10.5281/zenodo.25296723](https://doi.org/10.5281/zenodo.25296723)). External vendor PRs are welcome via `CONTRIBUTING.md`.

### What license applies?

Tabular data and audit code are **MIT Licensed**; third-party `.pptx` fixtures under `fixtures/` are hosted strictly for non-commercial OOXML structural reproducibility (see `LICENSE.md`). Provenance and maintainer disclosure: [DISCLOSURE.md](https://github.com/Lugier/pptx-editability-benchmark/blob/main/DISCLOSURE.md) · [LIMITATIONS.md](https://github.com/Lugier/pptx-editability-benchmark/blob/main/LIMITATIONS.md).
