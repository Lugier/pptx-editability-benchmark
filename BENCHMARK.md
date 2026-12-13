# Benchmark Results: AI Presentation `.pptx` OOXML Editability (`OOXML-PEI v0.2`, Dec 2026)

Standardized prompt evaluated across **14 AI presentation systems**:
> *"Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English."*

## 1. Cohort Capture Outcome Breakdown (`n = 14` Systems Tested)

- **`6` native OOXML `.pptx` vendor exports scored in `OOXML-PEI v0.2`:** **Slaide (`80`)**, **Canva (`74`)**, **Manus (`72`)**, **Claude (`69`)**, **ChatGPT (`65`)**, **Microsoft 365 Copilot (`47`)** (+ Hand-Built Control Baseline **`61`**).
- **`7` desktop rasterized image exports excluded from scoring (`0` editable text boxes / `100%` flattened images):** Decktopus (`3` slides), Gamma (`9` slides), Genspark AI (`7` slides), PopAIpro (`7` slides), Presentations AI (`12` slides), Slidesgo (`8` slides), ViziSlides (`7` slides). Reported separately rather than attributing desktop raster captures to core web generators.
- **`1` non-`.pptx` export:** Pitch (`Pitch.com.pdf`).

---

## 2. `OOXML-PEI v0.2` Ranking & 3-Preset Weight Sensitivity Matrix

`OOXML-PEI v0.2` removes raw word-count bloat bonuses and caps modular box/vector credit at `4` objects/slide so minimalist decks compete fairly:

| Rank (Balanced) | Tool | **Balanced `v0.2`** | Chart-Priority (`30%` Data) | Minimalist-Semantic (`20%` Theme) | Legacy `v0.1` | Non-Flat (`30`) | Modular/Vec (`25`) | Tbl/Chart (`20`) | Theme/Reflow (`15`) | Fonts (`10`) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **Slaide** | **`80`** | **`72`** | **`78`** | `90` | `30` | `25` | `10` (`1` tbl, `0` ch) | `5` (`0` tph, `100%` wrap) | `10` (`4` fonts) |
| **2** | **Canva** | **`74`** | `64` | **`76`** | `60` | `29` | `25` | `0` | `10` (`0%` wrap) | `10` (`5` fonts) |
| **3** | **Manus** | **`72`** | **`71`** | `73` | `67` | `30` | `19` | `10` (`1` `.xlsx` ch) | `7` (`56.5%` wrap) | `6` (`2` fonts) |
| **4** | **Claude** | **`69`** | `64` | **`74`** | `62` | `30` | `19` | `5` (`4` XML ch) | **`15`** (`11/11` tph, `7.3%` wrap) | `0` |
| **5** | **ChatGPT** | **`65`** | `55` | `67` | `67` | `30` | `25` | `0` | `10` (`0%` wrap) | `0` |
| — | *Control Baseline* | *`61`* | *`56`* | *`63`* | *`52`* | *`30`* | *`11`* | *`10` (`1` tbl)* | *`10` (`0%` wrap)* | *`0`* |
| **6** | **Microsoft 365 Copilot** | **`47`** | `41` | `53` | `43` | `30` | `7` | `0` | `10` (`0%` wrap) | `0` |

### Key Analytical Takeaways

1. **Rank #1 (`Slaide`) is Invariant Across Weight Presets (`80 / 72 / 78`):** Even with zero points awarded for word count, Slaide leads across balanced structural editability, data/chart-heavy weighting (`+1` over Manus), and minimalist master weighting (`+2` over Canva).
2. **Genuine Competitor Strengths Are Explicitly Credited:**
   - **Manus (`72`, `71` on Chart Priority)** is the only tested export including an `.xlsx`-backed OOXML chart (`1/1`), winning `10/10` on native chart editability while Slaide receives `0/10`.
   - **Claude (`69`, jumping to `#3` at `74` on Minimalist-Semantic)** is the sole export using semantic `<p:ph type="title|ctrTitle">` placeholders on `11/11` slides plus `92.7%` wrap-enabled text flow (`15/15` on Theme & Reflow vs `5/15` for Slaide).
   - **Canva (`74`)** combines clean modular vector cards, `5` embedded font entries, and `0% wrap="none"`, losing `1` point on Empty Slide 1 (`29/30`) and `0/20` on tables/charts.

---

## 3. Raw Telemetry & Provenance (`dataset/data/mobility_2035.csv`)

| Tool | Slides | Text Boxes (`/sl`) | Non-Text Shapes (`/sl`) | Title Placeholders | `wrap="none"` % | Median Font (`13.333"`) | Embedded Fonts | Size (Bytes) | Fixture `sha256` (Prefix) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| **Slaide** | 13 | 277 (`21.3`) | 211 (`16.2`) | `0/13` | `100.0%` | `9.75 pt` | `4` | 2,803,551 | `ef3c1cb3ca81` |
| **Canva** | 7 | 47 (`6.7`) | 37 (`5.3`) | `0/7` | `0.0%` | `20.88 pt` | `5` | 19,540,127 | `9f9f635678bd` |
| **Manus** | 10 | 62 (`6.2`) | 14 (`1.4`) | `0/10` | `56.5%` | `12.69 pt` | `2` | 24,150,491 | `de660417f483` |
| **Claude** | 11 | 82 (`7.5`) | 17 (`1.5`) | `11/11` | `7.3%` | `14.0 pt` | `0` | 93,932 | `3f36d9b3b833` |
| **ChatGPT** | 12 | 147 (`12.2`) | 100 (`8.3`) | `0/12` | `0.0%` | `11.0 pt` | `0` | 49,771 | `383d552b7ef0` |
| **Copilot** | 8 | 15 (`1.9`) | 0 (`0.0`) | `0/8` | `0.0%` | `16.0 pt` | `0` | 16,089,144 | `e7f4842f8b2d` |
| *Baseline* | 5 | 11 (`2.2`) | 5 (`1.0`) | `0/5` | `0.0%` | `18.0 pt` | `0` | 53,519 | `6f41e96b6729` |
