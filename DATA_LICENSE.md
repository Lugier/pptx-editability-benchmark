# Data, Code & Fixture Licensing

1. **Software Code & Rubric Definitions (`MIT License`):**  
   All source code under `src/`, `packages/`, `scripts/`, `schemas/`, `tests/`, `app.py`, `hf/static-checker-space/`, and benchmark metric definitions (`OOXML-PEI v0.2`) are licensed under the **MIT License** (see [`LICENSE`](LICENSE)).

2. **Tabular Benchmark Telemetry (`MIT`):**  
   Generated tabular files (`dataset/data/*.csv`, `dataset/data/*.parquet`, `docs/api/v1/*.json`, `dataset/raw/results.json`) are released under the MIT License with standard scholarly/attribution expectations (`CITATION.cff`).

3. **Vendor-Generated `.pptx` Sample Fixtures (`Research / Fair-Evaluation Inspection Only`):**  
   The sanitized sample decks under `dataset/fixtures/*.pptx` represent outputs generated from third-party commercial AI tools (`Canva`, `ChatGPT`, `Claude`, `Manus`, `Microsoft 365 Copilot`, and `Slaide`). Only `docProps/core.xml` tester metadata was anonymized; third-party vendor brand assets, embedded font subsets, or generated text inside vendor fixtures remain the intellectual property of their respective providers/rights holders and are hosted strictly for non-commercial OOXML structural reproducibility and audit verification.
