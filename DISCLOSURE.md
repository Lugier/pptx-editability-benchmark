# Governance, Authorship & Conflict-of-Interest Disclosure

## Maintainer & Commercial Relationship

The open-source package `pptx-editability-audit` (Python PyPI / CLI / Research MCP), `pptx-editability-audit` (npm), and the initial `Mobility 2035` benchmark dataset were authored and open-sourced under the MIT license by **[Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark)** (`slaide.de`) alongside public benchmark publication on `best-ai-presentation-maker.com`, GitHub (`Lugier/pptx-editability-benchmark`), and the Hugging Face organization `best-ai-presentation-makers`.

**This is NOT an independent non-profit laboratory.** Where platform metadata fields historically displayed `Non-Profit` or generic neutrality wording, we explicitly clarify here and across all repository cards that the project originates from a commercial participant (`Slaide`).

## Structural Safeguards Against Bias (`v0.2` Redesign)

Because first-party benchmarks carry inherent incentive bias, `v0.2.0` enforces five structural audit guarantees:

1. **Zero Raw Word-Count Bias:** `OOXML-PEI v0.2` removed `v0.1`'s raw words-per-slide component (`0` points awarded for text volume) and capped modular text-box and vector-shape rewards at `4` objects per slide so minimalist executive decks are scored fairly.
2. **Explicit Penalties Where Slaide Lacks Native OOXML Features:** Under `v0.2`, Slaide receives **`0 / 10`** on `.xlsx`-backed native PowerPoint charts (where Manus scores `10 / 10` and Claude scores `5 / 10`), **`0 / 5`** on semantic `<p:ph type="title|ctrTitle">` slide placeholders (where Claude scores `5 / 5`), and **`0 / 5`** on `wrap="none"` reflow lock (`100%` locked on Slaide vs `0%` on Canva/ChatGPT/Copilot and `7.3%` on Claude).
3. **3-Preset Sensitivity Analysis:** Every release reports rankings under three explicit weighting rubrics (`balanced_v2`, `chart_priority` with `30%` tables/charts, and `minimalist_semantic` with `20%` master/placeholder/reflow weighting).
4. **Full Cohort Capture Outcome Accounting:** All `14` attempted AI tools (`6` directly parseable native `.pptx` exports, `7` desktop rasterized screenshot captures, `1` `.pdf`-only export) are documented explicitly rather than silently dropped.
5. **Reproducible Raw `.pptx` Artifacts:** Every evaluated fixture in `dataset/fixtures/*.pptx` (except creator name anonymization in `docProps/core.xml`) is public with SHA-256 verification and parity-tested Python + Node analyzers so any third party can rerun or rescore with custom weights.
