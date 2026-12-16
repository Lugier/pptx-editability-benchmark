# `OOXML-PEI v0.2` Benchmark Methodology

## 1. Related Work (Not Affiliated)

This project is not affiliated with any external academic benchmark listed below:

- **SlidesGen-Bench ([arXiv:2601.09487](https://arxiv.org/abs/2601.09487)):** Authors' comment lists "EMNLP 2026 Main Conference"; evaluates presentation editability and visual quality across hierarchical tiers. **Our scope (`OOXML-PEI v0.2`):** deterministically audits binary/XML OOXML `.pptx` archives (`ppt/slides/*.xml`, `ppt/slideLayouts/`, `ppt/charts/`, `docProps/`, embedded fonts) without LLM-as-a-judge variance.
- **PresentBench ([arXiv:2603.07244](https://arxiv.org/abs/2603.07244)):** Evaluates content fidelity across `238` multi-document slide instances with fine-grained checklist items. `OOXML-PEI` focuses solely on downstream OOXML structural editability in PowerPoint.

---

## 2. Deterministic Scoring Formula (`ooxml-pei-v0.2`)

To avoid any unintended reward for high word density, `OOXML-PEI v0.2` assigns **`0` points to word count**, saturates modular container decomposition at `>= 4` objects/slide, and scores five orthogonal normalized dimensions summing to `100`:

1. **Non-Flattening & Content Coverage (`30 pts`):**
   - `20 * ((N - likely_flattened_slides) / N)`
   - `10 * (slides_with_editable_content / N)`
2. **Modular Text & Vector Decomposition (`25 pts`):**
   - `15 * min(1.0, (total_text_boxes / N) / 4.0)` — full credit once a deck separates titles/cards cleanly into `>= 4` text frames per slide on average; concise `40`-word executive slides score identically to dense decks.
   - `10 * min(1.0, (non_text_shapes / N) / 4.0)` — distinguishes vector-native cards/dividers/icons (`>= 4`/slide) from pure text-only dumps (`0/10`).
3. **Structured Tabular & Native Chart Data (`20 pts`):**
   - `10` pts if native `<a:tbl>` tables `> 0`, else `0`.
   - `10` pts if `.xlsx`-backed `<c:chart>` workbook exists; `5` pts if XML `<c:chart>` part exists without workbook; `0` pts otherwise.
4. **Master Hierarchy, Semantic Placeholders & Reflow (`15 pts`):**
   - `5` pts for linked `slideMaster` + `slideLayout` hierarchy (`3` pts if layout only).
   - `5 * (title_placeholder_slides / N)` — credits semantic `<p:ph type="title|ctrTitle">` usage.
   - `5 * (1 - wrap_none_pct / 100)` — rewards clean text reflow (penalizes `wrap="none"` overflow lock).
5. **Embedded Font Portability (`10 pts`):**
   - `10` pts for `>= 3` `<p:embeddedFont>` families, `6` pts for `1–2`, `0` pts for none.

---

## 3. Canvas-Aware Flattened Slide Detection (`_is_slide_flattened`)

Naive rules such as `images >= 1 and words <= 5` false-flag minimalist photo title slides containing real editable `<p:sp>` headings. `v0.2` inspects `<p:pic>` `<a:ext cx=".." cy=".."/>` geometry against canvas `<p:sldSz>`:

```text
if images >= 1 and native_tables == 0 and native_charts == 0:
    likely_flattened = (text_boxes == 0) OR (
        max_image_canvas_coverage >= 0.65 and words <= 2 and text_boxes <= 1 and shapes <= 1
    )
```

- Clean `4`-word hero-photo title slides with an editable `<p:sp>` box evaluate as **`Editable`**.
- Zero-text-box image dumps and full-canvas (`>= 65%`) screenshots containing only a `<= 2`-word page-number watermark evaluate as **`Likely flattened`**.

---

## 4. Sensitivity Weight Presets (`compute_sensitivity`)

All rankings are published under three explicit weight allocations (`balanced_v2` `[30/25/20/15/10]`, `chart_priority` `[25/20/30/15/10]`, and `minimalist_semantic` `[35/20/15/20/10]`) defined identically in Python (`src/pptx_editability_audit/analyzer.py`) and JavaScript (`hf/static-checker-space/ooxml-analyzer.js`).
