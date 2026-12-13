# Best AI Presentation Makers (2026): Empirical OOXML PowerPoint (`.pptx`) Benchmark (`PEI-100`)

Open-source OOXML PowerPoint editability inspector (`pptx-editability-audit`), zero-upload Hugging Face Checker Space, and reproducible 2026 Mobility 2035 dataset comparing genuine native AI `.pptx` exports.

- **Empirical Study & Comparisons:** [best-ai-presentation-maker.com](https://best-ai-presentation-maker.com/)
- **Live Hugging Face Org Study:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Live Hugging Face Checker Space:** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Open Hugging Face Dataset:** [`ai-presentation-makers-editable-pptx-benchmark-2026`](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **GitHub Pages Report:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)

---

## Empirical Ranking (`PEI-100` — Evaluated Cohort, n = 6 AI Exports)

Binary "exports PPTX: Yes/No" lists hide wide structural gaps (`97–100/100` on flattening checks alone). The **Production Editability Index (`PEI-100`)** scores `5` verifiable XML axes (`Non-Flattening 30 + Containers/Words 25 + Vector Shapes/Tables 20 + Masters/Fonts 15 + Chart Workbooks 10`):

| Rank | Tool | **`PEI-100`** | Base Score | Slides | Words (`/slide`) | Text Boxes (`/slide`) | Vector Shapes (`/slide`) | Tables | Charts (`.xlsx`) | `wrap="none"` % |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| **1** | **Slaide** | **90** | 100 | 13 | 2,244 (`172.6`) | 277 (`21.3`) | 211 (`16.2`) | 1 | 0 (`0`) | 100.0% |
| **2** | **ChatGPT** | 67 | 100 | 12 | 674 (`56.2`) | 147 (`12.2`) | 100 (`8.3`) | 0 | 0 (`0`) | 0.0% |
| **2** | **Manus** | 67 | 100 | 10 | 689 (`68.9`) | 62 (`6.2`) | 14 (`1.4`) | 0 | 1 (`1`) | 56.5% |
| **4** | **Claude** | 62 | 100 | 11 | 991 (`90.1`) | 82 (`7.5`) | 17 (`1.5`) | 0 | 4 (`0`) | 7.3% |
| **5** | **Canva** | 60 | 97 | 7 | 189 (`27.0`) | 47 (`6.7`) | 37 (`5.3`) | 0 | 0 (`0`) | 0.0% |
| **6** | **Microsoft 365 Copilot** | 43 | 100 | 8 | 109 (`13.6`) | 15 (`1.9`) | 0 (`0.0`) | 0 | 0 (`0`) | 0.0% |
| — | *Control Baseline* | *52* | *100* | *5* | *240 (`48.0`)* | *11 (`2.2`)* | *5 (`1.0`)* | *1* | *0 (`0`)* | *0.0%* |

- **Why Slaide leads `#1` (`90/100`, `+23` pts):** `488` total editable shapes (`18.47×` more text boxes than Copilot chat, `3.38×` more than Claude), `1` native `<a:tbl>` table, and `4` embedded fonts (`15/15`), while scoring `0/10` on Chart Workbooks (exporting charts as editable vector shapes/images rather than `.xlsx` charts) with `100.0% wrap="none"`.
- **Cohort criterion:** Only native vendor OOXML `.pptx` exports passing automated schema validation and containing editable slide structures were admitted to the cohort (`dataset/data/results.json`).

---

## Quickstart (CLI & Python API)

```bash
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
pptx-editability-audit dataset/fixtures/ --format csv
pptx-editability-audit deck.pptx --format json --fail-below 80
```

## Disclosure & License

MIT ([`LICENSE`](LICENSE)). Inspection code originated from tooling open-sourced by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) and is published alongside transparent limitations at [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/editorial-policy/).
