---
language:
- en
license: mit
task_categories:
- tabular-classification
- other
tags:
- benchmark
- powerpoint
- pptx
- ooxml
- document-editability
- presentation-generation
- evaluation
- ai-presentation-maker
pretty_name: Empirical OOXML PowerPoint (.pptx) Editability Benchmark 2026 (OOXML-PEI v0.2)
size_categories:
- n<1K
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

# Empirical OOXML PowerPoint (`.pptx`) Editability Benchmark (`OOXML-PEI v0.2` · 2026)

Structured, machine-readable OOXML forensics dataset evaluating native AI PowerPoint exports on **structural editability without word-count bloat** (`ooxml-pei-v0.2`), alongside explicit sensitivity presets, non-evaluable raster/PDF capture outcomes, and anonymized `.pptx` fixtures.

- **Organization Overview & Research Lab:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Interactive `.pptx` Checker (`Static Space`):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Open-Source CLI, MCP & Sensitivity Methodology (MIT):** [`Lugier/pptx-editability-benchmark`](https://github.com/Lugier/pptx-editability-benchmark)
- **Static JSON API & Pages Research Hub:** [`lugier.github.io/pptx-editability-benchmark`](https://lugier.github.io/pptx-editability-benchmark/)

---

## Dataset Configs & Splits

| Config | File | Rows | Description |
|---|---|---:|---|
| `default` | `data/mobility_2035.parquet` / `.csv` | `10` | Deck-level OOXML telemetry, `OOXML-PEI v0.2` (`balanced_v2`), `chart_priority`, `minimalist_semantic`, `v0.1` legacy score, typography metrics, and SHA-256 provenance (`9` AI tools + `1` control baseline). |
| `slides` | `data/slides.parquet` / `.csv` | `92` | Slide-by-slide OOXML breakdown (`words`, `text_boxes`, `non_text_shapes`, `native_tables`, `native_charts`, `images`, `layout`, `master`, `likely_flattened`). |
| *raw* | `raw/results.json` | — | Nested slide & package JSON plus full cohort capture breakdown (`n = 15` attempted AI tools). |

---

## Cohort Capture Outcomes (`n = 15` AI Tools + Baseline)

Of **15 AI presentation systems** tested on the standardized *City of the Future: Mobility in 2035* prompt:
- **`9` genuine native vendor `.pptx` exports scored:** **Slaide (`80/100`)**, **Canva (`74/100`)**, **Manus (`72/100`)**, **Claude (`69/100`)**, **ChatGPT (`65/100`)**, **Gamma.design (`65/100`)**, **Gamma (`61/100`)**, **Microsoft 365 Copilot (`47/100`)**, and **PopAI (`11/100` — Plus-plan server export with `10/10` flattened JPEG slides)** (+ Calibration Baseline **`61/100`**).
- **`5` desktop rasterized image captures excluded from rank scoring:** Decktopus (`3` image slides), Genspark AI (`7` image slides), Presentations AI (`12` image slides), Slidesgo (`8` image slides), and ViziSlides (`7` image slides) all had `0` editable text boxes (`100%` flattened images via PowerPoint-for-Mac captures).
- **`1` non-`.pptx` export:** Pitch (`Pitch.com.pdf`).

---

## Empirical Leaderboard & Weight Sensitivity (`v0.2` vs `v0.1`)

`OOXML-PEI v0.2` removes `v0.1`'s raw word-count reward (`0` points from word density) and caps modular box/vector saturation at `4/slide`, ensuring minimalist executive decks are evaluated fairly alongside structured decks:

| Tool | **Balanced (`v0.2`)** | Chart-Priority (`30%` Data) | Minimalist-Semantic | Legacy `v0.1` | Title Placeholders | `wrap="none"` % | Tables / `.xlsx` Charts | Embedded Fonts |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| **Slaide** | **80** | **72** | **78** | 90 | `0/13` | `100.0%` | `1` tbl / `0` `.xlsx` | `4` |
| **Canva** | **74** | `64` | **76** | 60 | `0/7` | `0.0%` | `0` tbl / `0` `.xlsx` | `5` |
| **Manus** | **72** | **71** | `73` | 67 | `0/10` | `56.5%` | `0` tbl / `1 (1) .xlsx` | `2` |
| **Claude** | **69** | `64` | **74** | 62 | **`11/11`** | `7.3%` | `0` tbl / `4 (0)` XML | `0` |
| **ChatGPT** | **65** | `55` | `67` | 67 | `0/12` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **Gamma.design** | **65** | `55` | `67` | 62 | `0/8` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **Gamma** | **61** | `53` | `64` | 51 | `0/8` | `76.7%` | `0` tbl / `0` `.xlsx` | `3` |
| *Control Baseline* | *`61`* | *`56`* | *`63`* | *52* | *`0/5`* | *`0.0%`* | *`1` tbl / `0` `.xlsx`* | *`0`* |
| **Microsoft 365 Copilot** | **47** | `41` | `53` | 43 | `0/8` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **PopAI (Plus)** | **11** | `11` | `12` | `8` | `0/10` | `—` | `0` tbl / `0` `.xlsx` | `2` |

> **Academic Alignment:** Builds on and explicitly differentiates from visual Presentation Editability Intelligence in **SlidesGen-Bench** (`arXiv:2601.09487`, EMNLP 2026) and multi-criteria rubrics in **PresentBench** (`arXiv:2603.07244`) and **SlideBench**.
