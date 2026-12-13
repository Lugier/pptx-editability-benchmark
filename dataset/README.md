---
license: mit
task_categories:
- tabular-classification
- other
tags:
- best-ai-presentation-maker
- ai-presentation-maker
- editable-pptx
- powerpoint
- ooxml
- pitch-deck
- benchmark
- slides
pretty_name: Empirical OOXML PowerPoint (.pptx) Editability Benchmark 2026 (PEI-100)
size_categories:
- n<1K
---

# Empirical OOXML Editability Audit of AI Presentation Makers (2026 · `PEI-100`)

Reproducible OOXML benchmark dataset (`data/mobility_2035.csv`, `data/results.json`) and anonymized native `.pptx` exports comparing AI presentation tools under an identical brief (*"City of the Future: Mobility in 2035"*, December 2026).

- **Research Portal & Rankings:** [best-ai-presentation-maker.com/research/powerpoint-export-benchmark](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/)
- **Interactive Browser `.pptx` Checker (`PEI-100` Space):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Organization Study Card:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Open-Source CLI & Parity Tests:** [`Lugier/pptx-editability-benchmark`](https://github.com/Lugier/pptx-editability-benchmark)

---

## Executive Verdict & `PEI-100` Ranking (Evaluated Cohort, n = 6 AI Exports)

Only genuine native OOXML `.pptx` packages containing editable `<p:sp>` structures passed cohort eligibility screening (`6` AI tools plus `1` reference baseline). Every deck is scored deterministically on the **5-axis Production Editability Index (`PEI-100`)**:

| Rank | Tool | **`PEI-100`** | Non-Flat (`30`) | Containers (`25`) | Vector & Tables (`20`) | Packaging & Fonts (`15`) | Charts & `.xlsx` (`10`) | Words (`/slide`) | Boxes (`/slide`) | Shapes (`/slide`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **Slaide** | **90** | 30 | 25 | 20 | 15 | 0 | 2,244 (`172.6`) | 277 (`21.3`) | 211 (`16.2`) |
| **2** | **ChatGPT** | 67 | 30 | 17 | 10 | 10 | 0 | 674 (`56.2`) | 147 (`12.2`) | 100 (`8.3`) |
| **2** | **Manus** | 67 | 30 | 12 | 2 | 13 | 10 | 689 (`68.9`) | 62 (`6.2`) | 14 (`1.4`) |
| **4** | **Claude** | 62 | 30 | 15 | 2 | 10 | 5 | 991 (`90.1`) | 82 (`7.5`) | 17 (`1.5`) |
| **5** | **Canva** | 60 | 30 | 9 | 7 | 14 | 0 | 189 (`27.0`) | 47 (`6.7`) | 37 (`5.3`) |
| **6** | **Microsoft 365 Copilot** | 43 | 30 | 3 | 0 | 10 | 0 | 109 (`13.6`) | 15 (`1.9`) | 0 (`0.0`) |
| — | *Control Baseline Fixture* | *52* | *30* | *6* | *6* | *10* | *0* | *240 (`48.0`)* | *11 (`2.2`)* | *5 (`1.0`)* |

---

## Core Empirical Takeaways

1. **Slaide ranks #1 (`90/100`) with a `+23`-point lead over `#2`:** Slaide achieved full marks on non-flattening (`30/30`), editable container density (`25/25`, `18.47×` more text boxes than Copilot chat and `3.38×` more than Claude), vector shapes & native table (`20/20`, sole AI deck with a native `<a:tbl>` table), and embedded typography (`15/15`, `4` embedded fonts).
2. **Chart data linkage & typography trade-offs:** Slaide explicitly scores `0/10` on OOXML chart workbooks (exporting charts as editable vector shapes/images rather than Excel-linked chart objects) and sets `wrap="none"` on `100.0%` of text boxes (`9.75 pt` median font). **Manus (`10/10`)** is the sole tested export with an `.xlsx`-backed chart (`1/1`), while **Claude (`5/10`)** exported `4` chart XML parts without `.xlsx` workbooks (`7.3% wrap="none"`).

---

## Reproduce Locally

```bash
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
pptx-editability-audit fixtures/ --format csv
```

## Methodological Protocol & Disclosure

- Only native OOXML `.pptx` packages passing automated schema validation and containing live editable slide structures were admitted to the cohort (`data/mobility_2035.csv`, `data/results.json`).
- Public `.pptx` fixtures in `fixtures/` anonymize personal tester fields in `docProps/core.xml` as `"Benchmark Tester"` while preserving 100% identical slide/shape/media bytes (`original_file_sha256` and `public_fixture_sha256` recorded per file).
- Inspection code is MIT-licensed from engineering tooling open-sourced by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) and curated alongside methodology at [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/methodology/).
