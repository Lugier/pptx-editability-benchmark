---
title: Best AI Presentation Maker PPTX Checker (2026)
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
short_description: Empirical PEI-100 OOXML .pptx editability checker & benchmark
---

# Empirical OOXML PowerPoint (`.pptx`) Checker & `PEI-100` Benchmark

Browser-local OOXML editability inspector (`PEI-100` Production Editability Index) comparing genuine native `.pptx` exports (`Slaide 90/100`, `ChatGPT 67/100`, `Manus 67/100`, `Claude 62/100`, `Canva 60/100`, `Microsoft 365 Copilot 43/100`):

- **5 Deterministic XML Axes (`100` pts):** Non-Flattening (`30`) + Container & Word Density (`25`) + Vector Shapes & Native Tables (`20`) + Slide Masters & Embedded Fonts (`15`) + Native Charts & `.xlsx` Workbooks (`10`)
- **Zero Server Upload:** Runs 100% locally in-browser via JavaScript + `JSZip`
- **Transparent Trade-Offs:** Explicitly tracks Excel-backed chart workbooks (`Manus` `10/10`, `Claude` `5/10`, `Slaide` `0/10`) and `wrap="none"` reflow risk alongside object density

Links:
- **Organization Study (`PEI-100` Paper):** https://huggingface.co/best-ai-presentation-makers
- **Open Benchmark Dataset:** https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026
- **Research Portal & Comparisons:** https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/
- **Open-Source CLI (MIT):** https://github.com/Lugier/pptx-editability-benchmark
