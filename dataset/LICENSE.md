# Data, Code & Fixture Licensing

1. **Tabular Benchmark Telemetry (`MIT License`):**
   Generated tabular files (`data/*.csv`, `data/*.parquet`, `raw/results.json`) and benchmark definitions (`OOXML-PEI v0.2`) are released under the **MIT License** (attribution via `CITATION.cff` in the GitHub repository).

2. **Vendor-Generated `.pptx` Sample Fixtures (`Non-Commercial Reproducibility Only`):**
   The sanitized sample decks under `fixtures/*.pptx` represent third-party outputs from the evaluated tools (`Canva`, `ChatGPT`, `Claude`, `Gamma`, `Gamma.design`, `Manus`, `Microsoft 365 Copilot`, `PopAI`, and `Slaide`, plus the hand-built `Corporate Baseline Template`). Only `docProps/core.xml` tester metadata was anonymized; embedded fonts, images, styles, and generated text remain the property of their respective rights holders and are included strictly for non-commercial OOXML structural reproducibility and audit verification.
