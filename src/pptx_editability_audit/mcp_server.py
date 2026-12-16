"""Zero-dependency stdio JSON-RPC 2.0 Research MCP server for OOXML-PEI benchmark data."""

from __future__ import annotations

import json
import sys
from typing import Any, Callable

from .analyzer import OOXML_PEI_RUBRIC_VERSION, SENSITIVITY_PRESETS
from .research_data import (
    ACADEMIC_REFERENCES,
    COHORT_CAPTURE_SUMMARY,
    TOOL_CATALOG,
    compute_tco_comparison,
    load_benchmark_snapshot,
)

MCP_PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {
    "name": "pptx-editability-research-mcp",
    "version": "0.2.0",
}

PRESET_KEY_MAP = {
    "balanced_v2": "pei_score",
    "chart_priority": "pei_chart_priority",
    "minimalist_semantic": "pei_minimalist_semantic",
}


def _find_scored_run(tool: str) -> dict[str, Any] | None:
    snap = load_benchmark_snapshot()
    q = tool.strip().lower()
    for row in snap.get("scored_runs", []):
        if q in (row["slug"].lower(), row["tool"].lower()) or q in row["slug"].lower() or q in row["tool"].lower():
            return dict(row)
    return None


def _find_detailed_report(tool: str) -> dict[str, Any] | None:
    snap = load_benchmark_snapshot()
    q = tool.strip().lower()
    for rec in snap.get("detailed_reports", []):
        meta = rec.get("metadata", {})
        if q in (str(meta.get("slug", "")).lower(), str(meta.get("tool", "")).lower()):
            return dict(rec)
    return None


def tool_compare_presentation_tools(args: dict[str, Any]) -> dict[str, Any]:
    preset = str(args.get("preset", "balanced_v2"))
    if preset not in PRESET_KEY_MAP:
        raise ValueError(f"Unsupported preset '{preset}'. Choose balanced_v2, chart_priority, or minimalist_semantic.")
    score_col = PRESET_KEY_MAP[preset]
    filter_tools = {str(t).strip().lower() for t in (args.get("tools") or []) if str(t).strip()}
    use_case = str(args.get("use_case") or "").strip().lower() or None

    snap = load_benchmark_snapshot()
    scored_by_slug = {row["slug"]: row for row in snap.get("scored_runs", [])}
    compared = []
    for slug, info in TOOL_CATALOG.items():
        if filter_tools and slug not in filter_tools and info["tool"].lower() not in filter_tools:
            continue
        run = scored_by_slug.get(slug)
        compared.append(
            {
                "slug": slug,
                "tool": info["tool"],
                "tested_native_pptx": info["tested_native_pptx"],
                "ooxml_pei_score": run[score_col] if run else None,
                "sensitivity_scores": (
                    {
                        "balanced_v2": run["pei_score"],
                        "chart_priority": run["pei_chart_priority"],
                        "minimalist_semantic": run["pei_minimalist_semantic"],
                    }
                    if run
                    else None
                ),
                "outputs": info["outputs"],
                "own_pptx_master": info["own_pptx_master"],
                "mcp_server": info["mcp_server"],
                "pricing_verified": info["pricing_verified"],
                "caveats": info.get("caveats", []),
            }
        )
    compared.sort(key=lambda r: (r["ooxml_pei_score"] is None, -(r["ooxml_pei_score"] or 0)))
    return {
        "rubric_version": OOXML_PEI_RUBRIC_VERSION,
        "preset": preset,
        "use_case_filter": use_case,
        "tools": compared,
    }


def tool_get_benchmark_results(args: dict[str, Any]) -> dict[str, Any]:
    cohort = str(args.get("cohort", "all"))
    preset = str(args.get("preset", "balanced_v2"))
    if preset not in PRESET_KEY_MAP:
        raise ValueError(f"Unsupported preset '{preset}'.")
    score_col = PRESET_KEY_MAP[preset]
    snap = load_benchmark_snapshot()
    runs = list(snap.get("scored_runs", []))
    if cohort == "ai_only":
        runs = [r for r in runs if r["slug"] != "corporate-baseline"]
    runs.sort(key=lambda r: (r["slug"] == "corporate-baseline", -int(r[score_col])))
    return {
        "benchmark_version": snap.get("benchmark_version"),
        "rubric_version": OOXML_PEI_RUBRIC_VERSION,
        "preset": preset,
        "cohort_summary": COHORT_CAPTURE_SUMMARY,
        "runs": runs,
    }


def tool_get_tool_capabilities(args: dict[str, Any]) -> dict[str, Any]:
    query = str(args.get("tool", "")).strip().lower()
    if not query:
        raise ValueError("Missing required parameter 'tool'.")
    for slug, info in TOOL_CATALOG.items():
        if query == slug or query == info["tool"].lower() or query in slug or query in info["tool"].lower():
            return dict(info)
    raise ValueError(f"Unknown tool '{args.get('tool')}'. Known tools: {', '.join(TOOL_CATALOG)}")


def tool_get_export_quality(args: dict[str, Any]) -> dict[str, Any]:
    tool = str(args.get("tool", "")).strip()
    if not tool:
        raise ValueError("Missing required parameter 'tool'.")
    rec = _find_detailed_report(tool)
    if not rec:
        raise ValueError(
            f"No parsed native .pptx OOXML report for '{tool}'. Non-native captures: "
            + ", ".join(COHORT_CAPTURE_SUMMARY["outcomes"]["rasterized_image_pptx"])
        )
    return {
        "tool": rec["metadata"]["tool"],
        "slug": rec["metadata"]["slug"],
        "surface": rec["metadata"]["surface"],
        "tested_on": rec["metadata"]["tested_on"],
        "pei": rec["pei"],
        "sensitivity": rec["sensitivity"],
        "summary_metrics": {k: v for k, v in rec["report"].items() if k != "slides"},
        "extras": rec["extras"],
        "slides": rec["report"]["slides"],
    }


def tool_calculate_tco(args: dict[str, Any]) -> dict[str, Any]:
    decks_per_month = float(args.get("decks_per_month", 2))
    months = int(args.get("months", 24))
    multi_format_needed = bool(args.get("multi_format_needed", False))
    mcp_needed = bool(args.get("mcp_needed", False))
    return compute_tco_comparison(
        decks_per_month=decks_per_month,
        months=months,
        multi_format_needed=multi_format_needed,
        mcp_needed=mcp_needed,
    )


def tool_get_benchmark_methodology(_args: dict[str, Any]) -> dict[str, Any]:
    return {
        "rubric_version": OOXML_PEI_RUBRIC_VERSION,
        "anti_bloat_principles": [
            "Zero points awarded for raw word count (words/slide) so verbose dumps never outscore clean executive decks.",
            "Modular text box (15 pts) and vector primitive (10 pts) axes saturate at >= 4 objects per slide.",
            "Canvas-aware flattened detection checks <p:pic> bounding area vs <p:sldSz> so photo title slides with editable <p:sp> boxes are not false-flagged.",
            "Separately reports non-evaluable rasterized/PDF captures (6 of 15 tested systems) alongside the n=9 native vendor OOXML cohort.",
        ],
        "sensitivity_presets": SENSITIVITY_PRESETS,
        "academic_alignment": ACADEMIC_REFERENCES,
        "operator_disclosure": (
            "Originates from open-source MIT tooling maintained by Slaide (https://www.slaide.de/editable-powerpoint-export-benchmark). "
            "Slaide is explicitly penalized where it lacks features (0/10 on .xlsx chart workbooks, 0/5 on semantic title placeholders, 0/5 on wrap reflow)."
        ),
    }


def tool_get_source_evidence(args: dict[str, Any]) -> dict[str, Any]:
    tool = str(args.get("tool", "")).strip()
    if not tool:
        raise ValueError("Missing required parameter 'tool'.")
    run = _find_scored_run(tool)
    rec = _find_detailed_report(tool)
    cap = TOOL_CATALOG.get((run or {}).get("slug", ""), {})
    if not run or not rec:
        raise ValueError(f"No measured native fixture evidence stored for '{tool}'.")
    return {
        "tool": run["tool"],
        "slug": run["slug"],
        "original_file_sha256": run["original_file_sha256"],
        "public_fixture_sha256": run["public_fixture_sha256"],
        "fixture_repo_path": f"dataset/{run['fixture_file']}",
        "github_raw_url": f"https://raw.githubusercontent.com/Lugier/pptx-editability-benchmark/main/dataset/{run['fixture_file']}",
        "huggingface_dataset": "https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026",
        "generator_application": run["generator_application"],
        "file_size_bytes": run["file_size_bytes"],
        "official_url": cap.get("official_url"),
    }


TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "compare_presentation_tools",
        "description": "Compare AI presentation makers across OOXML-PEI v0.2 scores, 3 sensitivity presets, Office formats (.pptx/.docx/.xlsx), template support, MCP, and pricing.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tools": {"type": "array", "items": {"type": "string"}, "description": "Optional list of tool slugs/names to filter."},
                "use_case": {"type": "string", "description": "Optional audience/use-case label (consulting, students, startup, non-profit, mcp)."},
                "preset": {"type": "string", "enum": ["balanced_v2", "chart_priority", "minimalist_semantic"], "default": "balanced_v2"},
            },
        },
    },
    {
        "name": "get_benchmark_results",
        "description": "Retrieve versioned Mobility 2035 OOXML-PEI v0.2 benchmark standings plus n=15 capture outcome breakdown.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "cohort": {"type": "string", "enum": ["all", "ai_only"], "default": "all"},
                "preset": {"type": "string", "enum": ["balanced_v2", "chart_priority", "minimalist_semantic"], "default": "balanced_v2"},
            },
        },
    },
    {
        "name": "get_tool_capabilities",
        "description": "Get verified formats, template/master fidelity, MCP availability, pricing, and known caveats for a presentation platform.",
        "inputSchema": {
            "type": "object",
            "required": ["tool"],
            "properties": {"tool": {"type": "string"}},
        },
    },
    {
        "name": "get_export_quality",
        "description": "Inspect full deck and per-slide OOXML editability telemetry for an evaluated native .pptx export.",
        "inputSchema": {
            "type": "object",
            "required": ["tool"],
            "properties": {"tool": {"type": "string"}},
        },
    },
    {
        "name": "calculate_tco",
        "description": "Compute 12/24-month Total Cost of Ownership and Cost per Usable Deck across AI slide platforms.",
        "inputSchema": {
            "type": "object",
            "required": ["decks_per_month"],
            "properties": {
                "decks_per_month": {"type": "number", "minimum": 0},
                "months": {"type": "integer", "minimum": 1, "default": 24},
                "multi_format_needed": {"type": "boolean", "default": False},
                "mcp_needed": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "get_benchmark_methodology",
        "description": "Return OOXML-PEI v0.2 rubric weights, sensitivity presets, SlidesGen-Bench/PresentBench citations, and disclosure.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_source_evidence",
        "description": "Fetch SHA-256 checksums, docProps generator metadata, and raw fixture URLs for an evaluated deck.",
        "inputSchema": {
            "type": "object",
            "required": ["tool"],
            "properties": {"tool": {"type": "string"}},
        },
    },
]

DISPATCH: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "compare_presentation_tools": tool_compare_presentation_tools,
    "get_benchmark_results": tool_get_benchmark_results,
    "get_tool_capabilities": tool_get_tool_capabilities,
    "get_export_quality": tool_get_export_quality,
    "calculate_tco": tool_calculate_tco,
    "get_benchmark_methodology": tool_get_benchmark_methodology,
    "get_source_evidence": tool_get_source_evidence,
}


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 MCP message and return response dict (None for notifications)."""
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method and str(method).startswith("notifications/"):
        return None

    def _ok(result: Any) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def _err(code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}

    if method == "initialize":
        return _ok({"protocolVersion": MCP_PROTOCOL_VERSION, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO})
    if method == "ping":
        return _ok({})
    if method == "tools/list":
        return _ok({"tools": TOOL_DEFINITIONS})
    if method == "tools/call":
        name = str(params.get("name", ""))
        handler = DISPATCH.get(name)
        if not handler:
            return _err(-32601, f"Unknown tool: {name}")
        try:
            payload = handler(dict(params.get("arguments") or {}))
            return _ok({"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}]})
        except Exception as exc:
            return _ok({"isError": True, "content": [{"type": "text", "text": str(exc)}]})
    return _err(-32601, f"Unsupported method: {method}")


def main() -> int:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_rpc_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
