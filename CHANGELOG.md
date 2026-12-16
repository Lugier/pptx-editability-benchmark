# Changelog

## `v0.2.1` — 2026-12-16 (Gamma, Gamma.design & PopAI Native `.pptx` Ingestion)

- **Expanded Scored Cohort (`6` -> `9` Vendor Exports + Baseline, `92` Slides):** Replaced the Dec 7 desktop captures for **Gamma** (`gamma-mobility-2035.pptx`, `PEI-v0.2 = 61`, `8` slides, `3` embedded fonts, `3` speaker-note slides, `76.7% wrap="none"`) and **PopAI Plus** (`popai-mobility-2035.pptx`, `PEI-v0.2 = 11`, `Aspose.Slides for Java` server export containing `10/10` full-slide flattened JPEG images and `0` editable text boxes), and added **Gamma.design** (`gamma-design-mobility-2035.pptx`, `PEI-v0.2 = 65`, `PptxGenJS`, `8` slides, `0% wrap="none"`, `0` embedded fonts).
- **Updated Cohort Accounting (`n = 15` Systems):** `9` genuine vendor `.pptx` exports scored (`Slaide 80` remains `#1` across all 3 presets), `5` remaining desktop image-only captures (`Decktopus`, `Genspark AI`, `Presentations AI`, `Slidesgo`, `ViziSlides`), and `1` PDF-only (`Pitch`).

## `v0.2.0` — 2026-12-13 (Methodological Overhaul & Ecosystem Release)

### Fixed Methodological Weaknesses (`v0.1.0` -> `v0.2.0`)
- **Eliminated Word-Count Bloat Bias:** Removed raw words-per-slide scoring from `compute_pei()`. `v0.1` rewarded up to `120 words/slide` and `15 text boxes/slide`, which penalized concise executive decks. `OOXML-PEI v0.2` uses `0` raw word-count points and saturates modular text-box (`15 pts`) and vector-shape (`10 pts`) axes at `>= 4` objects/slide.
- **Added Objective Placeholder, Reflow & Data Penalties:** Semantic `<p:ph type="title|ctrTitle">` placeholder usage (`5 pts`) and text-reflow discipline (`5 pts`, penalizing `wrap="none"`) now score explicitly alongside Master/Layout (`5 pts`) and embedded fonts (`10 pts`), while native `.a:tbl` (`10 pts`) and `.xlsx`/XML charts (`10 pts`) carry `20 pts`.
- **Smart Canvas-Aware `likely_flattened`:** Replaced `images >= 1 and words <= 5` with `<p:pic>` bounding-box area coverage relative to `<p:sldSz>` (`>= 65%` area + `<= 2` words + `<= 1` box/shape, or `0` text boxes), preventing false positives on clean photo/hero title slides with editable `<p:sp>` text.
- **3-Preset Weight Sensitivity Analysis:** Added `compute_sensitivity()` across `balanced_v2` (`30/25/20/15/10`), `chart_priority` (`25/20/30/15/10`), and `minimalist_semantic` (`35/20/15/20/10`). Slaide remains `#1` across all 3 (`80`, `72`, `78`), while Canva (`74`/`64`/`76`), Manus (`72`/`71`/`73`), Claude (`69`/`64`/`74`), ChatGPT (`65`/`55`/`67`), and Copilot (`47`/`41`/`53`) shift meaningfully based on chart `.xlsx` workbooks (`Manus`), title placeholders & reflow (`Claude`), and modular shapes (`Canva`).
- **Transparent Cohort Error Reporting:** Explicitly documented all `14` attempted AI tools (`6` native `.pptx` scored, `7` desktop image-only captures excluded from OOXML ranking, `1` PDF-only Pitch capture).

### Infrastructure & Ecosystem
- Fixed Hugging Face Dataset Viewer (`SplitsNotFoundError`) by publishing typed Apache Parquet splits (`default` -> `data/mobility_2035.parquet`, `slides` -> `data/slides.parquet`) with explicit YAML `configs:` in `dataset/README.md` and moving nested JSON to `dataset/raw/results.json`.
- Added zero-dependency **Research MCP Server** (`pptx-editability-mcp`, 7 tools for tool comparison, benchmark data, export forensics, TCO modeling, methodology, and evidence).
- Added **npm package** (`packages/npm-pptx-editability-audit`) sharing the bit-identical JS analyzer.
- Added static REST JSON API v1 (`docs/api/v1/{results,sensitivity,tools,methodology}.json`), JSON schemas (`schemas/`), `CITATION.cff`, standard governance markdown docs, and GitHub Actions CI.

## `v0.1.0` — 2026-12-13
- Initial release (`PEI-100`: `Slaide 90`, `ChatGPT 67`, `Manus 67`, `Claude 62`, `Canva 60`, `Copilot 43`), Hugging Face Space, Python CLI, and JS parity analyzer.
