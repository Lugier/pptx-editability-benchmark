# Changelog

## `v0.2.2` — 2026-12-16 (Zenodo Archival Release, Schema-Valid Citation & Pages JSON-LD)

- **Zenodo Archival Snapshot:** Triggered first Zenodo GitHub-integrated release after publishing Schema.org `@graph` JSON-LD on GitHub Pages, schema-valid `CITATION.cff`, and explicit `dataset/LICENSE.md` for all 9 scored vendor `.pptx` exports plus the control baseline.

## `v0.2.1` — 2026-12-16 (Gamma, Gamma.design & PopAI Native `.pptx` Ingestion)

- **Expanded Scored Cohort (`6` -> `9` Vendor Exports + Baseline, `92` Slides):** Replaced the Dec 7 desktop captures for **Gamma** (`gamma-mobility-2035.pptx`, `PEI-v0.2 = 61`, `8` slides, `3` embedded fonts, `3` speaker-note slides, `76.7% wrap="none"`) and **PopAI Plus** (`popai-mobility-2035.pptx`, `PEI-v0.2 = 11`, `Aspose.Slides for Java` `.pptx` export containing `10/10` full-slide flattened JPEG images and `0` editable text boxes), and added **Gamma.design** (`gamma-design-mobility-2035.pptx`, `PEI-v0.2 = 65`, `PptxGenJS`, `8` slides, `0% wrap="none"`, `0` embedded fonts).
- **Updated Cohort Accounting (`n = 15` Systems):** `9` genuine vendor `.pptx` exports scored (`Slaide 80` remains `#1` across all 3 presets), `5` remaining desktop image-only captures (`Decktopus`, `Genspark AI`, `Presentations AI`, `Slidesgo`, `ViziSlides`), and `1` PDF-only (`Pitch`).
- **Schema Cleanup:** Removed deprecated draft fields so datasets, API v1 endpoints, Space UI, and docs publish strictly under the unified `ooxml-pei-v0.2` rubric.

## `v0.2.0` — 2026-12-13 (OOXML-PEI Ecosystem Release)

### Methodology & Audit Engine
- **Zero Word-Count Bloat Bias:** `compute_pei()` assigns `0` points to raw words-per-slide and saturates modular text-box (`15 pts`) and vector-shape (`10 pts`) axes at `>= 4` objects/slide.
- **Objective Placeholder, Reflow & Data Scoring:** Semantic `<p:ph type="title|ctrTitle">` placeholder usage (`5 pts`) and text-reflow discipline (`5 pts`, penalizing `wrap="none"`) score alongside Master/Layout (`5 pts`) and embedded fonts (`10 pts`), while native `.a:tbl` (`10 pts`) and `.xlsx`/XML charts (`10 pts`) carry `20 pts`.
- **Canvas-Aware `likely_flattened`:** Uses `<p:pic>` bounding-box area coverage relative to `<p:sldSz>` (`>= 65%` area + `<= 2` words + `<= 1` box/shape, or `0` text boxes), preventing false positives on clean photo/hero title slides with editable `<p:sp>` text.
- **3-Preset Weight Sensitivity Analysis:** `compute_sensitivity()` evaluates rankings across `balanced_v2` (`30/25/20/15/10`), `chart_priority` (`25/20/30/15/10`), and `minimalist_semantic` (`35/20/15/20/10`).

### Infrastructure & Ecosystem
- Published typed Apache Parquet splits (`default` -> `data/mobility_2035.parquet`, `slides` -> `data/slides.parquet`) with explicit YAML `configs:` in `dataset/README.md` for Hugging Face Dataset Viewer support.
- Added zero-dependency **Research MCP Server** (`pptx-editability-mcp`, 7 tools for tool comparison, benchmark data, export forensics, TCO modeling, methodology, and evidence).
- Added **npm package** (`packages/npm-pptx-editability-audit`) sharing the bit-identical JS analyzer.
- Added static REST JSON API v1 (`docs/api/v1/{results,sensitivity,tools,methodology}.json`), JSON schemas (`schemas/`), `CITATION.cff`, governance docs, and GitHub Actions CI.
