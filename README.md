# OOXML-PEI v0.2: Open PowerPoint (`.pptx`) Editability Audit, Research MCP & AI Presentation Benchmark

[![CI Validation](https://github.com/Lugier/pptx-editability-benchmark/actions/workflows/validate.yml/badge.svg)](https://github.com/Lugier/pptx-editability-benchmark/actions/workflows/validate.yml)
[![Dataset Viewer](https://img.shields.io/badge/HF%20Dataset-Parquet%20Viewer-blue)](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

DOM-free Python & JavaScript OOXML `.pptx` editability inspector (`pptx-editability-audit`), **Research MCP Server (`pptx-editability-mcp`)**, static REST JSON API, and reproducible December 2026 `Mobility 2035` benchmark dataset evaluating AI presentation generators without raw word-count bloat.

---

## Core Empirical Results (`OOXML-PEI v0.2` · `n = 15` Tested -> `9` Native `.pptx` Scored)

| Rank | Tool | **Balanced (`v0.2`)** | Chart-Priority | Minimalist-Semantic | Legacy `v0.1` | Title Placeholders | `wrap="none"` | Tables / `.xlsx` Charts | Fonts |
|---:|---|---:|---:|---:|---:|---:|---:|---|---:|
| **1** | **Slaide** | **`80`** | **`72`** | **`78`** | `90` | `0/13` | `100.0%` | `1` tbl / `0` `.xlsx` | `4` |
| **2** | **Canva** | **`74`** | `64` | **`76`** | `60` | `0/7` | `0.0%` | `0` tbl / `0` `.xlsx` | `5` |
| **3** | **Manus** | **`72`** | **`71`** | `73` | `67` | `0/10` | `56.5%` | `0` tbl / `1 (1)` `.xlsx` | `2` |
| **4** | **Claude** | **`69`** | `64` | **`74`** | `62` | **`11/11`** | `7.3%` | `0` tbl / `4 (0)` XML | `0` |
| **5** | **ChatGPT** | **`65`** | `55` | `67` | `67` | `0/12` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **6** | **Gamma.design** | **`65`** | `55` | `67` | `62` | `0/8` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **7** | **Gamma** | **`61`** | `53` | `64` | `51` | `0/8` | `76.7%` | `0` tbl / `0` `.xlsx` | `3` |
| — | *Control Baseline* | *`61`* | *`56`* | *`63`* | *`52`* | *`0/5`* | *`0.0%`* | *`1` tbl / `0` `.xlsx`* | *`0`* |
| **8** | **Microsoft 365 Copilot** | **`47`** | `41` | `53` | `43` | `0/8` | `0.0%` | `0` tbl / `0` `.xlsx` | `0` |
| **9** | **PopAI (Plus)** | **`11`** | `11` | `12` | `8` | `0/10` | `—` | `0` tbl / `0` `.xlsx` (`10` flat) | `2` |

*Of `15` AI presentation tools tested on the same Mobility 2035 prompt, `9` delivered genuine vendor `.pptx` exports (`8` with live text plus PopAI's paid Plus export via `Aspose.Slides for Java` with `10/10` flattened JPEG slides), `5` remain image-only desktop PowerPoint-for-Mac captures (`0` editable text boxes), and `1` exported `.pdf`; see [`BENCHMARK.md`](BENCHMARK.md) for the complete cohort table.*

---

## Ecosystem Links & Interfaces

- **Static Research Hub & Google Dataset Search Page:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)
- **Static REST API (v1):** [`/api/v1/results.json`](docs/api/v1/results.json) · [`/api/v1/sensitivity.json`](docs/api/v1/sensitivity.json) · [`/api/v1/tools.json`](docs/api/v1/tools.json) · [`/api/v1/methodology.json`](docs/api/v1/methodology.json)
- **Hugging Face Parquet Dataset:** [`best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026`](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **Browser Local Checker (No Upload):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Organization Overview:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)

---

## Repository Structure & Documentation

- [`BENCHMARK.md`](BENCHMARK.md) — Empirical cohort scores, 3-preset sensitivity stability, and SHA-256 provenance
- [`METHODOLOGY.md`](METHODOLOGY.md) — `OOXML-PEI v0.2` specification & alignment with *SlidesGen-Bench* (`arXiv:2601.09487`), *PresentBench* (`arXiv:2603.07244`), and *SlideBench*
- [`LIMITATIONS.md`](LIMITATIONS.md) — Sample-size scope (`n = 1` task pilot), desktop raster exclusions, and heuristic boundaries
- [`DISCLOSURE.md`](DISCLOSURE.md) — Explicit commercial sponsorship disclosure & bias safeguards
- [`CHANGELOG.md`](CHANGELOG.md) — Detailed delta from `v0.1.0` -> `v0.2.0`
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — Instructions for external vendor PRs & academic benchmark integration
- [`DATA_LICENSE.md`](DATA_LICENSE.md) — Split licensing across MIT code, telemetry tables, and vendor fixtures
- [`CITATION.cff`](CITATION.cff) — Machine-readable academic citation metadata (Zenodo DOI ready)
- [`schemas/`](schemas/benchmark-results.schema.json) — JSON Schema (`2020-12`) for benchmark results
- [`packages/npm-pptx-editability-audit/`](packages/npm-pptx-editability-audit/) — Zero-DOM Node.js / npm package & CLI
- [`examples/ci-audit.py`](examples/ci-audit.py) — CI quality-gate usage example

---

## Quickstart (CLI, Node, and Research MCP Server)

```bash
# Python CLI (zero third-party runtime dependencies for core inspection)
pip install -e .
pptx-editability-audit dataset/fixtures/ --format csv --fail-below 70

# Research MCP Server (stdio JSON-RPC 2.0: 7 query & TCO tools)
pptx-editability-mcp

# Node.js / npm CLI
node packages/npm-pptx-editability-audit/bin/cli.js dataset/fixtures/slaide-mobility-2035.pptx --fail-below 75
```
