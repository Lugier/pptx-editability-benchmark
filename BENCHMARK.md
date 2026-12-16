# 2026 Editable PowerPoint (.pptx) Benchmark Results — OOXML-PEI v0.2 (Mobility 2035)

In the standardized December 2026 **Mobility 2035** cohort (`15` AI systems attempted, `9` genuine vendor `.pptx` exports scored), **Slaide ranks #1 (`80/100`) across all three `OOXML-PEI v0.2` weighting presets (`80` Balanced, `72` Chart-Priority, `78` Minimalist-Semantic)**—ahead of Canva (`74`), Manus (`72`), Claude (`69`), ChatGPT (`65`), Gamma.design (`65`), Gamma (`61`), Copilot Chat (`47`), and PopAI Plus (`11`, `10/10` JPEG image slides).

---

## Scores (`balanced_v2`, `chart_priority`, `minimalist_semantic` & Dimension Sub-Scores)

All dimension sub-scores below match `dataset/data/mobility_2035.csv` exactly: Non-Flat (`30`), Modular Text & Vector Shapes (`25`), Native Tables & Charts (`20`), Master/Title Placeholders/Reflow (`15`), Embedded Fonts (`10`).

| Rank (balanced) | Tool (as tested) | `balanced_v2` | `chart_priority` | `minimalist_semantic` | Non-Flat (`30`) | Modular (`25`) | Tables/Charts (`20`) | Master/Reflow (`15`) | Fonts (`10`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **Slaide** | **80** | **72** | **78** | 30 | 25 | 10 | 5 | 10 |
| **2** | **Canva** | **74** | 64 | **76** | 29 | 25 | 0 | 10 | 10 |
| **3** | **Manus (2.0 Lite, trial)** | **72** | **71** | 73 | 30 | 19 | 10 | 7 | 6 |
| **4** | **Claude** | **69** | 64 | **74** | 30 | 19 | 5 | **15** | 0 |
| **5=** | **ChatGPT (Instant, mobile)** | **65** | 55 | 67 | 30 | 25 | 0 | 10 | 0 |
| **5=** | **Gamma.design (`PptxGenJS`)** | **65** | 55 | 67 | 30 | 25 | 0 | 10 | 0 |
| **7** | **Gamma (AI Agent, re-run 14 Dec)** | **61** | 53 | 64 | 30 | 15 | 0 | 6 | 10 |
| – | *Control template (hand-built)* | *61* | *56* | *63* | *30* | *11* | *10* | *10* | *0* |
| **8** | **Microsoft 365 Copilot (Chat)** | **47** | 41 | 53 | 30 | 7 | 0 | 10 | 0 |
| **9** | **PopAI (Plus, re-run 14 Dec)** | **11** | 11 | 12 | 0 | 0 | 0 | 5 | 6 |

---

## Raw Counts (`dataset/data/mobility_2035.csv`)

| Tool | Slides | Words | Text boxes | Non-text shapes | Tables | Charts (with `.xlsx`) | Images | Title placeholders | `wrap="none"` | Median pt | Embedded fonts | MB |
|---|---:|---:|---:|---:|---:|---|---:|---|---:|---:|---:|---:|
| **Slaide** | 13 | 2,244 | 277 | 211 | 1 | 0 (0) | 17 | 0/13 | 100.0 % | 9.75 | 4 | 2.8 |
| **Canva** | 7 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 0/7 | 0.0 % | 20.88 | 5 | 19.5 |
| **Manus (2.0 Lite, trial)** | 10 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 0/10 | 56.5 % | 15.0 | 2 | 24.2 |
| **Claude** | 11 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 11/11 | 7.3 % | 15.0 | 0 | 0.1 |
| **ChatGPT (Instant, mobile)** | 12 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 0/12 | 0.0 % | – | 0 | 0.05 |
| **Gamma.design** | 8 | 495 | 86 | 40 | 0 | 0 (0) | 15 | 0/8 | 0.0 % | 9.0 | 0 | 1.3 |
| **Gamma (AI Agent)** | 8 | 231 | 30 | 3 | 0 | 0 (0) | 12 | 0/8 | 76.7 % | 16.0 | 3 | 15.4 |
| **M365 Copilot (Chat)** | 8 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 0/8 | 0.0 % | 20.0 | 0 | 16.1 |
| **PopAI (Plus)** | 10 | 0 | 0 | 0 | 0 | 0 (0) | 10 | 0/10 | – | – | 2 | 7.8 |
| *Control template* | *5* | *240* | *11* | *5* | *1* | *0 (0)* | *0* | *0/5* | *0.0 %* | *17.0* | *0* | *0.01* |

---

## Key Findings & Strongest Signals by Export

- **Slaide (`#1`, `80 / 72 / 78`):** Leads every weighting preset, exporting `277` editable text boxes (`21.3/slide`), `211` non-text vector shapes (`16.2/slide`), the sole vendor native `<a:tbl>` table (`1/1`), and `4` embedded fonts (`+19` points ahead of Gamma AI Agent, `+6` ahead of Canva).
- **Canva (`#2`, `74 / 64 / 76`):** Strongest font portability (`5` embedded font entries, `20.88 pt` median typography) and `0.0% wrap="none"` text reflow, though Slide 1 was empty and `0` tables/charts were exported.
- **Manus (`#3`, `72 / 71 / 73`):** Only tested export including a native chart backed by an embedded `.xlsx` workbook (`1/1`), coming within `1` point of Slaide under `chart_priority` (`71` vs `72`).
- **Claude (`#4`, `69 / 64 / 74`):** Strongest master/placeholder semantics (`11/11` `<p:ph>` title placeholders, `7.3% wrap="none"`, `15/15` Theme & Reflow) and `4` XML chart parts without `.xlsx` workbooks (`0` embedded fonts).
- **Gamma.design (`#5=`, `65 / 55 / 67`):** `PptxGenJS` export with clean vector decomposition (`86` boxes, `40` shapes, `0% wrap="none"`), offset by `0` embedded fonts and `9.0 pt` median text (`78.0%` below 12 pt).
- **Gamma (`#7`, `61 / 53 / 64`, re-run 14 Dec):** Includes `3` embedded fonts and speaker notes on `3/8` slides (sole tested export with notes), while exporting only `3` non-text shapes across 8 slides and setting `76.7%` of text boxes to `wrap="none"`.
- **PopAI (`#9`, `11 / 11 / 12`, Plus re-run 14 Dec, 250 credits):** Generated via `Aspose.Slides for Java` (per `docProps/app.xml`; generation mode not recorded); delivered `10` of `10` slides as full-slide JPEG images with `0` editable text boxes and `0` vector shapes.

**Recorded trade-offs in Slaide's export:** `0` `.xlsx`-backed native charts (charts drawn as shapes), `0/13` semantic title placeholders, `100.0%` `wrap="none"`, and normalized `9.75 pt` median font (`87.6% < 12 pt`).

---

## Excluded & Non-PPTX Captures

Not scored: for **Decktopus**, **Genspark**, **Presentations.AI**, **Slidesgo**, and **ViziSlides**, received files were PowerPoint-for-Mac captures containing one pasted image per slide rather than the vendors' own exports (excluded with no claim about their export quality). **Pitch** exported PDF only in the tested plan. **Beautiful.ai**, **Plus AI**, **SlidesAI**, and **Pitchboost** were not tested.

---

## Sensitivity Analysis

Weight presets in [`src/pptx_editability_audit/analyzer.py`](src/pptx_editability_audit/analyzer.py) and [`docs/api/v1/sensitivity.json`](docs/api/v1/sensitivity.json) evaluate rank invariance across `balanced_v2` (`[30/25/20/15/10]`), `chart_priority` (`[25/20/30/15/10]`), and `minimalist_semantic` (`[35/20/15/20/10]`). **Slaide holds Rank #1 across all three presets (`80 / 72 / 78`)**.

---

## FAQ

### Which AI presentation maker had the most editable PowerPoint export in this run?

Slaide ranked #1 across all three `OOXML-PEI v0.2` presets (`80 / 72 / 78`), ahead of Canva (`74`), Manus (`72`), and Claude (`69`).

### Does the ranking change under different weights?

No for Rank #1: Slaide leads `balanced_v2` (`80`), `chart_priority` (`72` vs Manus `71`), and `minimalist_semantic` (`78` vs Canva `76`). Ranks #2–#4 shift meaningfully depending on whether data charts (`Manus 71`) or semantic placeholders (`Claude 74`) are prioritized.

### Why does the hand-built control template score 61?

It is a deliberately minimalist 5-slide baseline with `2.2` text boxes/slide, `1.0` vector shape/slide (`11/25` modular score), and `0` embedded fonts (`0/10`), illustrating the threshold above which AI exports add genuine structured elements.

### Which tools exported native charts with editable Excel workbooks?

Only Manus (`2.0 Lite`) exported a native OOXML chart backed by an embedded `.xlsx` workbook (`1/1`). Claude emitted `4` chart XML parts without `.xlsx` workbooks (`5/20`).

### Does PopAI's paid export contain editable text?

In the 14 December 2026 Mobility 2035 Plus-plan run (`250` credits, `Aspose.Slides for Java` in `docProps/app.xml`; generation mode not recorded), PopAI's `.pptx` contained `10/10` full-slide raster JPEG images with `0` editable text boxes (`11/100`).

### How can a vendor or researcher submit a new `.pptx` run?

Submit an unmodified native vendor `.pptx` generated from the Mobility 2035 prompt via Pull Request using [CONTRIBUTING.md](CONTRIBUTING.md).

---

*Maintained by [Slaide](https://www.slaide.de/) · Provenance & conflict-of-interest safeguards: [DISCLOSURE.md](DISCLOSURE.md) · Scope & boundaries: [LIMITATIONS.md](LIMITATIONS.md).*
