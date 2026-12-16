# Data, Code & Fixture Licensing

1. **Software Code & Rubric Definitions (`MIT License`):**
   All source code under `src/`, `packages/`, `scripts/`, `schemas/`, `tests/`, `app.py`, `hf/static-checker-space/`, and benchmark metric definitions (`OOXML-PEI v0.2`) are licensed under the **MIT License** (see `LICENSE`).

2. **Tabular Benchmark Telemetry (`MIT License`):**
   Generated tabular files (`dataset/data/*.csv`, `dataset/data/*.parquet`, `docs/api/v1/*.json`, `dataset/raw/results.json`) are released under the **MIT License** with attribution requested via `CITATION.cff`.

3. **Vendor-Generated `.pptx` Sample Fixtures (`Non-Commercial Reproducibility Only`):**
   The sanitized sample decks under `dataset/fixtures/*.pptx` represent third-party outputs from the evaluated tools (`Canva`, `ChatGPT`, `Claude`, `Gamma`, `Gamma.design`, `Manus`, `Microsoft 365 Copilot`, `PopAI`, and `Slaide`, plus the hand-built `Corporate Baseline Template`). Only `docProps/core.xml` tester metadata was anonymized; embedded fonts, images, styles, and generated text remain the property of their respective rights holders and are included strictly for non-commercial OOXML structural reproducibility and audit verification.
