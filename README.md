# OOXML-PEI v0.2: Open PowerPoint (.pptx) Editability Audit & 2026 AI Presentation Benchmark

[![CI Validation](https://github.com/Lugier/pptx-editability-benchmark/actions/workflows/validate.yml/badge.svg)](https://github.com/Lugier/pptx-editability-benchmark/actions/workflows/validate.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25296722.svg)](https://doi.org/10.5281/zenodo.25296722)
[![Dataset Viewer](https://img.shields.io/badge/HF%20Dataset-Parquet%20Viewer-blue)](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

`pptx-editability-audit` parses raw OOXML inside `.pptx` files to measure genuine structural editability: live text boxes, modular vector shapes, native tables, `.xlsx`-backed charts, slide masters, title placeholders, `wrap="none"` reflow locks, and embedded fonts. In the December 2026 Mobility 2035 cohort (`9` vendor `.pptx` exports), **Slaide ranks #1 (`80/100`) across all three weighting presets (`80` / `72` / `78`)**.

- **Zenodo Archival DOI (Concept / v0.2.2):** [10.5281/zenodo.25296722](https://doi.org/10.5281/zenodo.25296722) ([v0.2.2 record](https://zenodo.org/records/25296723))
- **Interactive Results & Static JSON API v1:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)
- **Full Benchmark Leaderboard & Use-Case Guide (HF):** [huggingface.co/best-ai-presentation-makers](https://huggingface.co/best-ai-presentation-makers)
- **Open Parquet Dataset & `.pptx` Fixtures:** [ai-presentation-makers-editable-pptx-benchmark-2026](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **Browser `.pptx` Checker (No Upload):** [PPTX Editability Checker Space](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Live Export Benchmark on Slaide:** [slaide.de/editable-powerpoint-export-benchmark](https://www.slaide.de/editable-powerpoint-export-benchmark)

---

## 2026 Leaderboard Summary (`OOXML-PEI v0.2`, Mobility 2035)

| Rank | Tool (as tested) | Balanced `v0.2` | Chart Prio | Minimalist Sem. | Highlights (`Mobility 2035`) |
|---:|---|---:|---:|---:|---|
| **1** | **Slaide** | **80** | **72** | **78** | 277 text boxes, 211 vector shapes, sole vendor native table, 4 embedded fonts |
| **2** | **Canva** | **74** | 64 | **76** | 5 embedded fonts, `20.88 pt` median, `0%` wrap lock; Slide 1 empty, `0` tables/charts |
| **3** | **Manus (2.0 Lite, trial)** | **72** | **71** | 73 | Sole export with `.xlsx`-backed native chart (`1/1`); `14` vector shapes |
| **4** | **Claude** | **69** | 64 | **74** | Sole `11/11` title placeholders, `4` XML charts (no `.xlsx`), `0` embedded fonts |
| **5=** | **ChatGPT (Instant, mobile)** | **65** | 55 | 67 | Compact pure-vector scaffolding (`0.05 MB`); `0` images/tables/charts/fonts |
| **5=** | **Gamma.design** | **65** | 55 | 67 | Modular `PptxGenJS` vectors (`86` boxes, `40` shapes); `0` embedded fonts, `9.0 pt` median |
| **7** | **Gamma (AI Agent, 14 Dec)** | **61** | 53 | 64 | Sole export with speaker notes (`3` slides), `3` fonts; only `3` non-text shapes, `76.7%` wrap lock |
| — | *Hand-Built Control Template* | *61* | *56* | *63* | *5-slide reference baseline with 1 native table* |
| **8** | **Microsoft 365 Copilot (Chat)** | **47** | 41 | 53 | Minimal Copilot Chat structure (`15` text boxes, `0` vector shapes, `0` fonts) |
| **9** | **PopAI (Plus, 14 Dec)** | **11** | 11 | 12 | Exported via `Aspose.Slides for Java`: `10/10` full-slide JPEG images (`0` editable text boxes) |

Full sub-score breakdowns, raw OOXML counts, and trade-offs: [BENCHMARK.md](BENCHMARK.md).

---

## What It Measures

| Dimension | Weight (`balanced_v2`) | Full Credit When | Zero When |
|---|---:|---|---|
| **Non-Flattening & Coverage** | 30 | All slides contain live editable objects (no full-canvas image dumps) | Every slide is an image |
| **Modular Text & Vector Structure** | 25 | ≥ 4 text boxes and ≥ 4 non-text shapes per slide on average (anti-bloat cap) | Zero boxes and zero shapes |
| **Native Tables & Charts** | 20 | Native `<a:tbl>` table (`10`) + native chart with `.xlsx` workbook (`10`; XML-only earns `5`) | Neither tables nor charts |
| **Master, Placeholders & Reflow** | 15 | Linked `slideMaster` + `slideLayout` (`5`), `<p:ph>` title placeholders (`5`), `0%` `wrap="none"` (`5`) | None present |
| **Embedded Font Portability** | 10 | ≥ 3 `<p:embeddedFont>` families (`1–2` families earn `6`) | None embedded |

Three presets (`balanced_v2`, `chart_priority`, `minimalist_semantic`) test ranking sensitivity with `0` points awarded for word count; see [METHODOLOGY.md](METHODOLOGY.md).

---

## Quickstart

### Python CLI

```bash
pip install -e .
PYTHONPATH=src python3 -m pptx_editability_audit.cli dataset/fixtures/ --format csv --fail-below 60
```

### Node / npm CLI

```bash
node packages/npm-pptx-editability-audit/bin/cli.js dataset/fixtures/slaide-mobility-2035.pptx --fail-below 70
```

### Research MCP Server

```bash
# Local stdio JSON-RPC 2.0 research server over stored benchmark telemetry (7 tools)
PYTHONPATH=src python3 -m pptx_editability_audit.mcp_server
```

*(Note: For generating live editable presentations, Word proposals, and Excel reports inside Claude or ChatGPT, Slaide hosts its separate OAuth 2.1 production MCP server at `https://app.slaide.de/api/mcp`.)*

---

## Related Work (Not Affiliated)

Academic benchmarks exploring slide generation include SlidesGen-Bench ([arXiv:2601.09487](https://arxiv.org/abs/2601.09487); authors' comment lists "EMNLP 2026 Main Conference") and PresentBench ([arXiv:2603.07244](https://arxiv.org/abs/2603.07244)). This repository is not affiliated with either benchmark.

## Contribute a Run & Cite

External vendors and researchers can submit genuine native `.pptx` exports via Pull Request ([CONTRIBUTING.md](CONTRIBUTING.md)). Machine-readable citation metadata is in [CITATION.cff](CITATION.cff).

---

## FAQ

### Does this tool measure visual slide design?

No. `pptx-editability-audit` deterministically inspects OOXML XML structure (`<p:sp>`, `<a:tbl>`, `<c:chart>`, `<p:ph>`, `<p:embeddedFont>`, `wrap="none"`) rather than aesthetics or factual copy quality.

### Why does word count earn zero points?

So concise executive slides and detailed decks compete fairly based on structural modularity (`≥ 4` text boxes and vector shapes per slide) rather than raw word count.

### Does the checker upload my `.pptx` files?

No. Both CLI tools execute locally on your machine, and the browser Space source code under `hf/static-checker-space/` inspects files client-side with zero upload calls.

### How can I verify or re-weight the benchmark results?

All `10` anonymized `.pptx` fixtures, Parquet/CSV splits, JSON endpoints, and Python/JS analyzers are included under `dataset/`, `src/`, and `docs/api/v1/`.

### Where are maintainer details and limitations documented?

Maintainer provenance and conflict-of-interest safeguards are documented in [DISCLOSURE.md](DISCLOSURE.md), dataset scope in [LIMITATIONS.md](LIMITATIONS.md), and mixed MIT / fixture licensing in [DATA_LICENSE.md](DATA_LICENSE.md).
