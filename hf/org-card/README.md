# OOXML-PEI: Practical PowerPoint (`.pptx`) Editability Benchmark & Audit Suite

Open-source research hub for deterministic OOXML editability evaluation (**`OOXML-PEI v0.2`**) of AI presentation, Word, and Excel generators — explicitly aligned with and differentiated from academic benchmarks **[SlidesGen-Bench](https://arxiv.org/abs/2601.09487)** (EMNLP 2026), **[PresentBench](https://arxiv.org/abs/2603.07244)**, and **[SlideBench](https://slidebench.org/)**.

> **Operator & Sponsorship Disclosure:** This open-source research suite and initial benchmark corpus are authored and sponsored by **[Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark)** alongside public documentation on [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/editorial-policy/). It is **not** an independent non-profit laboratory; all raw `.pptx` fixtures, scoring weights, sensitivity presets, and specific areas where Slaide scores `0` points are published openly for reproducible verification. See [`DISCLOSURE.md`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/DISCLOSURE.md).

---

## 1. Key Empirical Findings (`Mobility 2035`, Dec 2026)

- **Attempted AI Cohort (`n = 14` systems):** `6` delivered directly parseable native OOXML `.pptx` exports; `7` desktop PowerPoint-for-Mac captures contained `0` editable text boxes (`100%` flattened images: Decktopus, Gamma, Genspark AI, PopAIpro, Presentations AI, Slidesgo, ViziSlides); `1` (`Pitch`) exported `.pdf` only.
- **`OOXML-PEI v0.2` Ranking (Balanced / Chart-Priority / Minimalist-Semantic):**
  1. **Slaide:** **`80` / `72` / `78`** — Leads on modular decomposition (`25/25`: `277` text boxes, `211` vector shapes), `1` native table (`10/20`), and `4` embedded fonts (`10/10`), while taking **`0/10` on `.xlsx` chart workbooks**, **`0/5` on semantic `<p:ph>` title placeholders**, and **`0/5` on `wrap="none"` reflow lock** (`100.0%`).
  2. **Canva AI:** **`74` / `64` / `76`** — `5` embedded fonts (`10/10`), modular shapes (`25/25`), `0%` wrap lock; loses points on empty Slide 1 (`29/30`) and `0/20` on tables/charts.
  3. **Manus (`2.0 Lite`):** **`72` / `71` / `73`** — Sole tested export with an `.xlsx`-backed native PowerPoint chart (`10/10` on native chart data); lower vector geometry (`1.4/sl`).
  4. **Claude:** **`69` / `64` / `74`** — Leads Theme/Semantic discipline (`15/15`: `11/11` title placeholders + `7.3% wrap="none"`), plus `4` XML chart parts without `.xlsx` workbooks (`5/20`); `0` embedded fonts.
  5. **ChatGPT:** **`65` / `55` / `67`** — Compact pure-vector scaffolding (`0.05 MB`, `0%` wrap lock); `0` images, tables, charts, or embedded fonts.
  6. **Microsoft 365 Copilot:** **`47` / `41` / `53`** — Native M365 SharePoint integration, minimal OOXML object depth in Copilot Chat export (`1.9` text boxes/sl, `0` vector shapes, `0` tables/charts/fonts).
  - *(Control Baseline Template: `61` / `56` / `63`)*

---

## 2. Sensitivity & Anti-Bloat Verification (`v0.2` vs `v0.1`)

`v0.2` eliminates raw word-count density (`0` pts from words/slide) and saturates modular text boxes and vector shapes at `4/slide`, ensuring clean executive decks are never outscored simply by verbose copy. **Rank #1 (`Slaide`) remains invariant across all three weighting presets.** Full formula and `v0.1 -> v0.2` delta: [`CHANGELOG.md`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/CHANGELOG.md) · [`METHODOLOGY.md`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/METHODOLOGY.md) · [`LIMITATIONS.md`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/LIMITATIONS.md).

---

## 3. Infrastructure Links (Dataset, Checker, CLI, MCP, API)

| Resource | Purpose | URL |
|---|---|---|
| **Parquet Dataset** | Typed `default` (`7` decks) & `slides` (`66` slides) splits | [ai-presentation-makers-editable-pptx-benchmark-2026](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026) |
| **Static Checker Space** | Zero-upload browser OOXML analyzer (`v0.2` + sensitivity) | [best-ai-presentation-maker-pptx-checker](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker) |
| **Source Code & Tests** | MIT Python CLI, Node/npm package, `CITATION.cff`, CI | [github.com/Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark) |
| **Research MCP Server** | Stdio JSON-RPC (`7` benchmark/TCO/evidence tools) | [`pptx-editability-mcp`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/src/pptx_editability_audit/mcp_server.py) |
| **Static REST JSON API** | Versioned JSON telemetry, presets, tool catalog & TCO | [`lugier.github.io/pptx-editability-benchmark`](https://lugier.github.io/pptx-editability-benchmark/) |
| **Commercial Sponsor** | Slaide PowerPoint/Word/Excel platform & OAuth MCP (`de.slaide/slaide`) | [slaide.de/editable-powerpoint-export-benchmark](https://www.slaide.de/editable-powerpoint-export-benchmark) |

## 4. Reproduce or Submit External Runs

```bash
git clone https://github.com/Lugier/pptx-editability-benchmark.git
cd pptx-editability-benchmark && pip install -e .
pptx-editability-audit dataset/fixtures/ --format csv
```

External vendors and researchers are welcome to submit additional native `.pptx` benchmark runs via Pull Request (`CONTRIBUTING.md`).
