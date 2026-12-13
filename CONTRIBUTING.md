# Contributing & Submitting Benchmark Runs

External AI presentation vendors, corporate template engineers, and academic benchmark authors (*SlidesGen-Bench*, *PresentBench*, *SlideBench*) are invited to inspect, reproduce, or extend this repository.

## 1. Local Reproduction

```bash
git clone https://github.com/Lugier/pptx-editability-benchmark.git
cd pptx-editability-benchmark
python3 -m venv .venv && .venv/bin/pip install -e ".[dev,app]" pyarrow
.venv/bin/pytest -v
node packages/npm-pptx-editability-audit/bin/cli.js dataset/fixtures/slaide-mobility-2035.pptx
```

## 2. Submitting a Native Vendor `.pptx` Run

To add a new tool or updated version to future benchmark releases:

1. **Unmodified Native Export:** Run the standardized prompt verbatim (`dataset/raw/results.json -> cohort_capture_summary.prompt_en`):
   > *Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English.*
2. **Download Directly as Native `.pptx`:** Do NOT open and re-save through PowerPoint/Keynote as flattened slide screenshots.
3. **Strip Personal Metadata Only:** Use `scripts/export_dataset.py:sanitize_pptx` or manually replace tester name strings in `docProps/core.xml` without altering slides, shapes, layouts, fonts, or chart workbooks.
4. **Open a Pull Request:** Include the `.pptx` fixture (or public SHA-256 + reproducibility log if proprietary assets prohibit redistribution), exact product surface/tier/date, and run `.venv/bin/pytest -v`.

## 3. Integrating `OOXML-PEI` into Academic Suites

Both Python (`pptx-editability-audit`) and Node (`pptx-editability-audit` npm) expose programmatic JSON outputs matching `schemas/ooxml-report.schema.json`. Visual evaluation pipelines such as **SlidesGen-Bench** (`arXiv:2601.09487`) and rubric suites like **PresentBench** (`arXiv:2603.07244`) can import `analyze_pptx()` alongside `compute_sensitivity()` as a deterministic OOXML structural signal.
