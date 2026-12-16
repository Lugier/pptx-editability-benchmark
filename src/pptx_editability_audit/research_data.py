"""Verified qualitative ecosystem metadata, TCO model, cohort outcomes, and snapshot loader."""

from __future__ import annotations

from importlib import resources
import json
from pathlib import Path
from typing import Any

COHORT_CAPTURE_SUMMARY: dict[str, Any] = {
    "task": "mobility-2035",
    "prompt_en": "Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English.",
    "prompt_de": "Erstelle eine Präsentation zum Thema „Stadt der Zukunft: Mobilität in 2035“ für ein allgemeines, interessiertes Publikum auf englisch",
    "attempted_ai_tools": 15,
    "native_ooxml_evaluable": 9,
    "rasterized_desktop_capture": 5,
    "pdf_only_export": 1,
    "control_baseline": 1,
    "outcomes": {
        "native_ooxml_pptx": [
            "slaide",
            "canva",
            "manus-ai",
            "claude",
            "chatgpt",
            "gamma-design",
            "gamma",
            "microsoft-365-copilot",
            "popai-pro",
        ],
        "rasterized_image_pptx": [
            "Decktopus (3 image-only slides)",
            "Genspark AI (7 image-only slides)",
            "Presentations AI (12 image-only slides)",
            "Slidesgo (8 image-only slides)",
            "ViziSlides (7 image-only slides)",
        ],
        "non_pptx_export": ["Pitch (Pitch.com.pdf — .pptx excluded in capture)"],
    },
    "note": (
        "5 PowerPoint-for-Mac captures were desktop rasterized captures and remain excluded from primary scoring. "
        "Dec 14 re-runs replaced earlier Gamma and PopAI captures with genuine vendor exports and added Gamma.design: "
        "Gamma and Gamma.design exported editable text boxes, while PopAI's paid Plus export via Aspose.Slides for Java "
        "produced 10/10 full-slide flattened JPEG images (0 text boxes, PEI 11/100)."
    ),
}

ACADEMIC_REFERENCES: list[dict[str, str]] = [
    {
        "name": "SlidesGen-Bench",
        "title": "SlidesGen-Bench: Evaluating Slides Generation via Computational and Quantitative Metrics",
        "venue": "EMNLP 2026 / arXiv:2601.09487",
        "url": "https://arxiv.org/abs/2601.09487",
        "relationship": "Coined PEI (Presentation Editability Intelligence) alongside Content & Aesthetics; OOXML-PEI complements visual PEI with deterministic OOXML XML package inspection.",
    },
    {
        "name": "PresentBench",
        "title": "PresentBench: A Fine-Grained Rubric-Based Benchmark for Slide Generation",
        "venue": "Tsinghua University / arXiv:2603.07244",
        "url": "https://arxiv.org/abs/2603.07244",
        "relationship": "238 fine-grained checklist instances evaluating slide generation quality; OOXML-PEI supplies automated structural editability metrics for generated .pptx outputs.",
    },
    {
        "name": "SlideBench",
        "title": "SlideBench: Multi-Track Evaluation for Automated Presentation Generation",
        "venue": "Benchmark Portal",
        "url": "https://slidebench.org/",
        "relationship": "Category-scoped presentation evaluation complementing OOXML package forensics.",
    },
    {
        "name": "GEO (KDD '24)",
        "title": "GEO: Generative Engine Optimization",
        "venue": "ACM SIGKDD 2024 / arXiv:2311.09735",
        "url": "https://arxiv.org/abs/2311.09735",
        "relationship": "Motivates publishing verifiable statistics, primary sources, schemas, and machine-readable datasets.",
    },
]

TOOL_CATALOG: dict[str, dict[str, Any]] = {
    "slaide": {
        "tool": "Slaide",
        "slug": "slaide",
        "tested_native_pptx": True,
        "outputs": [".pptx", ".docx", ".xlsx", ".pdf", ".png"],
        "own_pptx_master": "Yes — bring your own .pptx template + single-slide versioned edits",
        "mcp_server": {
            "available": True,
            "endpoint": "https://app.slaide.de/api/mcp",
            "registry_id": "de.slaide/slaide",
            "free_account_eligible": True,
            "auth": "OAuth 2.1 + PKCE (Streamable-HTTP)",
        },
        "pricing_verified": {
            "free_tier": "1 free starter document (3 pages, no card required)",
            "pay_per_doc_eur": 0.99,
            "plus_monthly_eur": 7.99,
            "plus_annual_per_month_eur": 5.99,
            "plus_annual_total_eur": 71.88,
            "pro_monthly_eur": 17.99,
            "pro_annual_per_month_eur": 14.99,
            "pro_annual_total_eur": 179.88,
        },
        "hosting_and_compliance": "Germany / EU hosting with public GDPR (Datenschutz) documentation",
        "caveats": [
            "0 native .xlsx-linked Excel chart workbooks in Mobility 2035 test export (charts exported as vector shapes/images)",
            "100.0% wrap='none' text-container attribute and 0 <p:ph> semantic title placeholders in tested deck",
            "9.75 pt normalized median font size across 13.333 in canvas",
        ],
        "disclosure": "Slaide is the sponsor and original open-source publisher of pptx-editability-audit.",
        "official_url": "https://www.slaide.de/editable-powerpoint-export-benchmark",
    },
    "canva": {
        "tool": "Canva",
        "slug": "canva",
        "tested_native_pptx": True,
        "outputs": ["Design suite", ".pptx export", ".pdf", "video"],
        "own_pptx_master": "House templates & Brand Kit (Pro tiers)",
        "mcp_server": {"available": False, "details": "No public OOXML presentation generation MCP verified"},
        "pricing_verified": {"free_tier": "Limited free tier (advanced AI behind Canva Pro)", "note": "Seat/regional Pro pricing varies"},
        "caveats": ["Slide 1 blank in tested Mobility 2035 export", "0 native tables or native charts in test export"],
        "official_url": "https://www.canva.com/",
    },
    "manus-ai": {
        "tool": "Manus",
        "slug": "manus-ai",
        "tested_native_pptx": True,
        "outputs": [".pptx", "general agent workspace files"],
        "own_pptx_master": "Prompt-driven workflow",
        "mcp_server": {"available": False, "details": "General autonomous agent environment rather than exposed presentation MCP endpoint"},
        "pricing_verified": {"note": "Credit-based usage tiers; verify current plans on vendor site"},
        "caveats": ["Lower non-text shape density (1.4/slide)", "23.03 MB package size in tested deck"],
        "strengths": ["Sole tested export containing a native OOXML chart backed by an embedded .xlsx workbook (1/1)"],
        "official_url": "https://manus.im/",
    },
    "claude": {
        "tool": "Claude",
        "slug": "claude",
        "tested_native_pptx": True,
        "outputs": ["Chat", "generated .pptx via skill/sandbox"],
        "own_pptx_master": "Attachment workflow in chat",
        "mcp_server": {"available": False, "details": "MCP client/host (connects to external MCP servers like de.slaide/slaide)"},
        "pricing_verified": {"note": "Included in Claude Free / Pro / Team plans"},
        "caveats": ["4 OOXML chart XML parts emitted without embedded .xlsx workbooks", "0 embedded fonts"],
        "strengths": ["11/11 semantic <p:ph type='title|ctrTitle'> placeholders and 92.7% wrap-enabled text boxes (7.3% wrap='none')"],
        "official_url": "https://claude.ai/",
    },
    "chatgpt": {
        "tool": "ChatGPT",
        "slug": "chatgpt",
        "tested_native_pptx": True,
        "outputs": ["Chat", "generated .pptx via code interpreter"],
        "own_pptx_master": "Attachment workflow in chat",
        "mcp_server": {"available": False, "details": "Supports developer connectors; not an external slide SaaS MCP server"},
        "pricing_verified": {"note": "Included in ChatGPT Free / Plus / Team plans"},
        "caveats": ["0 images, 0 native tables, 0 native charts, 0 embedded fonts in Mobility 2035 export (0.05 MB)"],
        "official_url": "https://chatgpt.com/",
    },
    "microsoft-365-copilot": {
        "tool": "Microsoft 365 Copilot",
        "slug": "microsoft-365-copilot",
        "tested_native_pptx": True,
        "outputs": ["M365 PowerPoint", "Word", "Excel"],
        "own_pptx_master": "Native inside PowerPoint & M365 SharePoint",
        "mcp_server": {"available": False, "details": "M365 Graph enterprise ecosystem"},
        "pricing_verified": {"annual_usd_range": "216-360+ USD/user/yr plus qualifying M365 license", "free_tier": "None standalone"},
        "caveats": ["Minimal OOXML structure in Copilot Chat export (1.9 boxes/slide, 0 vector shapes, 0 tables, 0 charts, 0 fonts)"],
        "official_url": "https://www.microsoft.com/microsoft-365/copilot",
    },
    "gamma": {
        "tool": "Gamma",
        "slug": "gamma",
        "tested_native_pptx": True,
        "cohort_outcome": "scored_native_pptx (Dec 14 AI Agent re-run: 8 slides, PEI-v0.2 61/100)",
        "outputs": ["Web cards", "docs", "sites", ".pptx export"],
        "own_pptx_master": "Applies house theme styling; vendor docs note font/gradient shifts on .pptx export",
        "mcp_server": {"available": True, "details": "Pro API/automation gated to paid Pro tier (€18/mo)"},
        "pricing_verified": {"free_tier": "400 one-time credits with Gamma watermark", "plus_annual_per_month_eur": 8.0, "plus_annual_total_eur": 96.0, "pro_monthly_eur": 18.0},
        "strengths": ["3 embedded fonts (Commissioner, Mona Sans Light/Medium) and speaker notes on 3/8 slides"],
        "caveats": ["Low vector decomposition (3 non-text shapes / 0.38/slide)", "76.7% wrap='none' text-reflow lock", "0 native tables or native charts"],
        "official_url": "https://gamma.app/",
    },
    "gamma-design": {
        "tool": "Gamma.design",
        "slug": "gamma-design",
        "tested_native_pptx": True,
        "cohort_outcome": "scored_native_pptx (Dec 14 PptxGenJS export: 8 slides, PEI-v0.2 65/100)",
        "outputs": [".pptx export", "web slides"],
        "own_pptx_master": "Template-driven web export via PptxGenJS",
        "mcp_server": {"available": False, "details": "No public OOXML presentation MCP verified"},
        "pricing_verified": {"note": "Credit-based web app (987 balance shown in test UI)"},
        "strengths": ["Modular vector shapes (40/8 slides) and 0% wrap='none' reflow lock"],
        "caveats": ["0 embedded fonts", "9.0 pt normalized median font size (78.0% < 12 pt)", "0 native tables or native charts"],
        "official_url": "https://gamma.design/",
    },
    "popai-pro": {
        "tool": "PopAI",
        "slug": "popai-pro",
        "tested_native_pptx": True,
        "cohort_outcome": "scored_native_pptx (Dec 14 Plus-plan re-run via Aspose.Slides for Java: 10/10 flattened image slides, PEI-v0.2 11/100)",
        "outputs": ["Web slides", ".pptx export (Plus/paid)"],
        "own_pptx_master": "No native master/text preservation in tested export",
        "mcp_server": {"available": False, "details": "No public OOXML presentation MCP verified"},
        "pricing_verified": {"note": "Plus plan tested (250 credits consumed for 10-slide export)"},
        "caveats": ["10/10 flattened JPEG image-only slides via Aspose.Slides for Java", "0 editable text boxes, 0 vector shapes, 0 tables, 0 charts"],
        "official_url": "https://www.popai.pro/",
    },
    "plus-ai": {
        "tool": "Plus AI",
        "slug": "plus-ai",
        "tested_native_pptx": False,
        "outputs": ["Presentations only (Google Slides & PowerPoint add-in)"],
        "own_pptx_master": "Operates natively inside PowerPoint & Google Slides (up to 30-slide generation limits documented)",
        "mcp_server": {"available": True, "details": "Gated to Team tier ($30/user/mo)"},
        "pricing_verified": {"free_tier": "No permanent free plan (card-required 7-day trial)", "basic_annual_total_usd": 120.0, "team_annual_total_usd": 360.0},
        "official_url": "https://www.plusdocs.com/",
    },
    "beautiful-ai": {
        "tool": "Beautiful.ai",
        "slug": "beautiful-ai",
        "tested_native_pptx": False,
        "outputs": ["Presentations only"],
        "own_pptx_master": "Smart Slide layout guardrails",
        "mcp_server": {"available": False},
        "pricing_verified": {"free_tier": "No free plan (14-day card trial)", "pro_annual_total_usd": 174.0},
        "official_url": "https://www.beautiful.ai/",
    },
    "presentations-ai": {
        "tool": "Presentations.AI",
        "slug": "presentations-ai",
        "tested_native_pptx": False,
        "cohort_outcome": "rasterized_desktop_capture (12 image-only slides via PowerPoint for Mac capture; excluded from primary OOXML-PEI ranking)",
        "outputs": ["Presentations only (.pptx / .pdf)"],
        "own_pptx_master": "Custom corporate templates gated to Gold ($50/mo)",
        "mcp_server": {"available": False},
        "pricing_verified": {"free_tier": "100 Starter credits", "pro_annual_total_usd": 240.0, "gold_monthly_usd": 50.0},
        "official_url": "https://www.presentations.ai/",
    },
}

USD_TO_EUR_ASSUMED = 1.0 / 1.08  # Explicitly disclosed static planning rate for cross-currency comparison


def load_benchmark_snapshot() -> dict[str, Any]:
    """Load precomputed benchmark JSON from repository docs/dataset or bundled package data."""
    repo_candidate = Path(__file__).resolve().parents[2] / "dataset" / "raw" / "results.json"
    if repo_candidate.exists():
        return json.loads(repo_candidate.read_text(encoding="utf-8"))
    snap = resources.files("pptx_editability_audit").joinpath("data/benchmark_snapshot.json")
    return json.loads(snap.read_text(encoding="utf-8"))


def compute_tco_comparison(
    *,
    decks_per_month: float,
    months: int = 24,
    multi_format_needed: bool = False,
    mcp_needed: bool = False,
) -> dict[str, Any]:
    """Calculate transparent subscription vs pay-per-document TCO and Cost per Usable Deck."""
    total_decks = max(0.0, decks_per_month) * max(1, months)

    def _entry(
        name: str,
        plan: str,
        cost_eur: float,
        currency_note: str,
        meets_multi_format: bool,
        meets_mcp: bool,
    ) -> dict[str, Any]:
        cpud = round(cost_eur / total_decks, 2) if total_decks > 0 else cost_eur
        eligible = (not multi_format_needed or meets_multi_format) and (not mcp_needed or meets_mcp)
        return {
            "tool": name,
            "recommended_plan": plan,
            "total_cost_eur": round(cost_eur, 2),
            "cost_per_usable_deck_eur": cpud,
            "currency_basis": currency_note,
            "meets_constraints": eligible,
        }

    # Slaide: pick cheaper between pay-per-doc (€0.99 per 12p doc, 1 free work/teacher starter) and Plus Annual (€5.99/mo)
    slaide_payg_decks = max(0.0, total_decks - 1.0)
    slaide_payg = slaide_payg_decks * 0.99
    slaide_sub = 5.99 * months
    use_payg = slaide_payg < slaide_sub
    rows = [
        _entry(
            "Slaide",
            "Pay-Per-Doc (€0.99/doc)" if use_payg else "Plus Annual (€5.99/mo)",
            slaide_payg if use_payg else slaide_sub,
            "Native EUR pricing (ex-VAT)",
            True,
            True,
        ),
        _entry(
            "Gamma",
            "Pro Annual (€18/mo for API/automation)" if mcp_needed else "Plus Annual (€8/mo)",
            (18.0 if mcp_needed else 8.0) * months,
            "Native EUR annual billing",
            False,
            True,
        ),
        _entry(
            "Plus AI",
            "Team ($30/mo for MCP/API)" if mcp_needed else "Basic ($10/mo)",
            ((30.0 if mcp_needed else 10.0) * months) * USD_TO_EUR_ASSUMED,
            "Converted from USD at explicit planning rate 1 EUR = 1.08 USD",
            False,
            True,
        ),
        _entry(
            "Beautiful.ai",
            "Pro Annual ($14.50/mo)",
            (14.50 * months) * USD_TO_EUR_ASSUMED,
            "Converted from USD at 1 EUR = 1.08 USD",
            False,
            False,
        ),
        _entry(
            "Presentations.AI",
            "Pro Annual ($20/mo)",
            (20.0 * months) * USD_TO_EUR_ASSUMED,
            "Converted from USD at 1 EUR = 1.08 USD",
            False,
            False,
        ),
        _entry(
            "Microsoft 365 Copilot",
            "Copilot Entry ($18/mo add-on, excludes base M365 license)",
            (18.0 * months) * USD_TO_EUR_ASSUMED,
            "Converted from USD add-on rate at 1 EUR = 1.08 USD; excludes mandatory base M365 seat",
            True,
            False,
        ),
    ]
    rows.sort(key=lambda r: (not r["meets_constraints"], r["total_cost_eur"]))
    return {
        "inputs": {
            "decks_per_month": decks_per_month,
            "months": months,
            "total_usable_decks": round(total_decks, 1),
            "multi_format_needed": multi_format_needed,
            "mcp_needed": mcp_needed,
            "fx_assumption": "1 EUR = 1.08 USD (illustrative currency normalization; excludes local VAT)",
        },
        "comparisons": rows,
        "caveat": "Model assumes zero paid retries; tools lacking .docx/.xlsx or public MCP are marked meets_constraints=false when those flags are requested.",
    }
