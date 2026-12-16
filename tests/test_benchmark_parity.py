"""Parity, sensitivity, anti-bloat flattened detection, MCP server, npm, and Parquet verification tests."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

import pyarrow.parquet as pq
import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLIO_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pptx_editability_audit import (  # noqa: E402
    OOXML_PEI_RUBRIC_VERSION,
    PptxEditabilityError,
    analyze_pptx,
    analyze_pptx_bytes,
    compute_pei,
    compute_sensitivity,
    format_markdown_report,
)
from pptx_editability_audit.cli import main as cli_main  # noqa: E402
from pptx_editability_audit.mcp_server import DISPATCH, handle_rpc_request  # noqa: E402


def _make_minimal_pptx(slide_xml: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
            '<Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            "</Types>",
        )
        zf.writestr(
            "ppt/presentation.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>'
            '<p:sldSz cx="12192000" cy="6858000"/>'
            "</p:presentation>",
        )
        zf.writestr(
            "ppt/_rels/presentation.xml.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>'
            "</Relationships>",
        )
        zf.writestr("ppt/slides/slide1.xml", slide_xml)
    return buf.getvalue()


def test_parity_with_csv_and_parquet_splits() -> None:
    pub_csv = ROOT / "dataset" / "data" / "mobility_2035.csv"
    pub_parquet = ROOT / "dataset" / "data" / "mobility_2035.parquet"
    slides_parquet = ROOT / "dataset" / "data" / "slides.parquet"
    assert pub_csv.exists() and pub_parquet.exists() and slides_parquet.exists()

    pub_rows = {row["slug"]: row for row in csv.DictReader(pub_csv.open(encoding="utf-8"))}
    pq_rows = {row["slug"]: row for row in pq.read_table(pub_parquet).to_pylist()}
    assert set(pub_rows.keys()) == set(pq_rows.keys()) == {
        "slaide",
        "canva",
        "manus-ai",
        "claude",
        "chatgpt",
        "gamma-design",
        "gamma",
        "microsoft-365-copilot",
        "popai-pro",
        "corporate-baseline",
    }

    ref_csv = FOLIO_ROOT / "benchmark-kit" / "results" / "comparison.csv"
    ref_rows = {row["slug"]: row for row in csv.DictReader(ref_csv.open(encoding="utf-8"))} if ref_csv.exists() else {}

    total_slides = 0
    for slug, pub in pub_rows.items():
        pq_row = pq_rows[slug]
        fixture = ROOT / "dataset" / str(pub["fixture_file"])
        assert fixture.exists()
        report, extras, _ = analyze_pptx(fixture)
        pei = compute_pei(report, extras)
        sens = compute_sensitivity(report, extras)

        assert pei.total == int(pub["pei_score"]) == int(pq_row["pei_score"]), slug
        assert sens.chart_priority == int(pub["pei_chart_priority"]), slug
        assert sens.minimalist_semantic == int(pub["pei_minimalist_semantic"]), slug
        assert pei.rubric_version == OOXML_PEI_RUBRIC_VERSION
        assert report.score == int(pub["editability_score"]), slug
        assert report.slide_count == int(pub["slides"]), slug
        assert report.likely_flattened_slides == int(pub["flattened_slides"]), slug
        assert extras.title_placeholder_slides == int(pub["title_placeholder_slides"]), slug
        assert report.total_words == int(pub["words"]), slug
        assert report.total_text_boxes == int(pub["text_boxes"]), slug
        assert report.non_text_shapes == int(pub["non_text_shapes"]), slug
        assert report.total_native_tables == int(pub["native_tables"]), slug
        assert report.total_native_charts == int(pub["native_charts"]), slug
        assert report.total_images == int(pub["images"]), slug
        assert report.unique_masters == int(pub["masters"]), slug
        assert report.unique_layouts == int(pub["layouts"]), slug
        assert extras.charts_with_workbook == int(pub["charts_with_workbook"]), slug
        if slug in ref_rows:
            ref = ref_rows[slug]
            assert int(pub["slides"]) == int(ref["slides"])
            assert int(pub["words"]) == int(ref["words"])
            assert int(pub["text_boxes"]) == int(ref["text_boxes"])
            assert int(pub["charts_with_workbook"]) == int(ref["charts_with_workbook"])
        total_slides += report.slide_count

    assert pq.read_table(slides_parquet).num_rows == total_slides
    assert not (ROOT / "dataset" / "data" / "results.json").exists(), "Nested JSON must stay out of dataset/data/"


def test_anti_bloat_word_count_neutrality() -> None:
    def _build_deck(words_per_slide: str) -> bytes:
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree>'
            + "".join(
                f"<p:sp><p:txBody><a:p><a:r><a:t>{words_per_slide}</a:t></a:r></a:p></p:txBody></p:sp>"
                for _ in range(4)
            )
            + "".join("<p:sp><p:nvSpPr/></p:sp>" for _ in range(4))
            + "</p:spTree></p:cSld></p:sld>"
        )
        return _make_minimal_pptx(xml)

    concise = compute_pei(*analyze_pptx_bytes(_build_deck("Executive headline summary"))[:2])
    verbose = compute_pei(*analyze_pptx_bytes(_build_deck(" ".join(["word"] * 60)))[:2])
    assert concise.total == verbose.total, "Word count bloat must never increase OOXML-PEI v0.2 score"


def test_public_fixtures_strip_tester_names() -> None:
    fixtures = sorted((ROOT / "dataset" / "fixtures").glob("*.pptx"))
    assert len(fixtures) == 10
    for fixture in fixtures:
        with zipfile.ZipFile(fixture) as zf:
            if "docProps/core.xml" in zf.namelist():
                core = zf.read("docProps/core.xml").decode("utf-8", errors="replace")
                creators = re.findall(r"<dc:creator[^>]*>(.*?)</dc:creator>", core)
                editors = re.findall(r"<cp:lastModifiedBy[^>]*>(.*?)</cp:lastModifiedBy>", core)
                for val in creators + editors:
                    assert val in ("", "Slaide", "Benchmark Tester", "Manus"), f"Unexpected metadata in {fixture.name}: {val}"


def test_canvas_aware_flattened_detection_and_invalid_inputs() -> None:
    flattened_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        "<p:cSld><p:spTree><p:pic/></p:spTree></p:cSld>"
        "</p:sld>"
    )
    report, extras, _ = analyze_pptx_bytes(_make_minimal_pptx(flattened_xml), locale="en")
    assert report.likely_flattened_slides == 1
    assert report.score < 20
    assert "Bild-Folie" in format_markdown_report(report, extras, "flat.pptx", locale="de")

    hero_title_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree>'
        '<p:sp><p:txBody><a:p><a:r><a:t>Mobility 2035 Executive Overview</a:t></a:r></a:p></p:txBody></p:sp>'
        '<p:pic><p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="6000000" cy="6000000"/></a:xfrm></p:spPr></p:pic>'
        "</p:spTree></p:cSld></p:sld>"
    )
    hero_report, _, _ = analyze_pptx_bytes(_make_minimal_pptx(hero_title_xml), locale="en")
    assert hero_report.likely_flattened_slides == 0, "Minimalist 4-word title slide with hero photo must stay Editable"

    watermarked_screenshot_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree>'
        '<p:sp><p:txBody><a:p><a:r><a:t>1</a:t></a:r></a:p></p:txBody></p:sp>'
        '<p:pic><p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="12000000" cy="6800000"/></a:xfrm></p:spPr></p:pic>'
        "</p:spTree></p:cSld></p:sld>"
    )
    wm_report, _, _ = analyze_pptx_bytes(_make_minimal_pptx(watermarked_screenshot_xml), locale="en")
    assert wm_report.likely_flattened_slides == 1

    with pytest.raises(PptxEditabilityError) as exc_ppt:
        analyze_pptx_bytes(b"\xd0\xcf\x11\xe0dummy")
    assert exc_ppt.value.code == "legacy-ppt"

    with pytest.raises(PptxEditabilityError) as exc_bad:
        analyze_pptx_bytes(b"not a zip file")
    assert exc_bad.value.code == "not-pptx"


def test_cli_json_and_fail_below_gate(capsys: pytest.CaptureFixture[str]) -> None:
    sample = ROOT / "dataset" / "fixtures" / "slaide-mobility-2035.pptx"
    rc = cli_main([str(sample), "--format", "json", "--fail-below", "95"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pei"]["total"] == 80
    assert out["sensitivity"] == {"balanced_v2": 80, "chart_priority": 72, "minimalist_semantic": 78}
    assert out["pei_legacy_v1"]["total"] == 90
    assert out["report"]["score"] == 100
    assert out["report"]["slide_count"] == 13

    canva = ROOT / "dataset" / "fixtures" / "canva-mobility-2035.pptx"
    rc_fail = cli_main([str(canva), "--format", "csv", "--fail-below", "99"])
    assert rc_fail == 2


def test_gradio_app_handlers_and_samples(tmp_path: Path) -> None:
    sys.path.insert(0, str(ROOT))
    import app as hf_app  # noqa: E402

    scored_rows, scored_headers = hf_app.load_benchmark_tables()
    assert len(scored_rows) == 10
    assert len(scored_headers) == 18

    for label in hf_app.SAMPLE_OPTIONS:
        summary, slides, md, raw_json = hf_app.inspect_deck(None, label, "de")
        assert "OOXML-PEI v0.2 Score:" in summary
        assert len(slides) >= 5
        assert "PowerPoint-Bearbeitbarkeitsbericht" in md
        parsed = json.loads(raw_json)
        assert "pei" in parsed and "sensitivity" in parsed and "report" in parsed and "extras" in parsed

    bad_file = tmp_path / "broken.pptx"
    bad_file.write_bytes(b"corrupt")
    err_md, err_rows, _, err_json = hf_app.inspect_deck(str(bad_file), "", "en")
    assert "not-pptx" in err_md
    assert err_rows == []
    assert json.loads(err_json)["error"] == "not-pptx"


def test_research_mcp_server_tools() -> None:
    init_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp and init_resp["result"]["serverInfo"]["version"] == "0.2.0"

    list_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp
    tool_names = [t["name"] for t in list_resp["result"]["tools"]]
    assert set(tool_names) == set(DISPATCH.keys()) == {
        "compare_presentation_tools",
        "get_benchmark_results",
        "get_tool_capabilities",
        "get_export_quality",
        "calculate_tco",
        "get_benchmark_methodology",
        "get_source_evidence",
    }

    tco_resp = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "calculate_tco",
                "arguments": {"decks_per_month": 0.4, "months": 24, "multi_format_needed": True, "mcp_needed": True},
            },
        }
    )
    assert tco_resp
    tco_data = json.loads(tco_resp["result"]["content"][0]["text"])
    assert tco_data["comparisons"][0]["tool"] == "Slaide"
    assert tco_data["comparisons"][0]["meets_constraints"] is True

    ev_resp = handle_rpc_request(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "get_source_evidence", "arguments": {"tool": "manus"}},
        }
    )
    assert ev_resp
    ev_data = json.loads(ev_resp["result"]["content"][0]["text"])
    assert ev_data["slug"] == "manus-ai"


def test_static_space_and_npm_js_analyzer_parity() -> None:
    node_script = """
    const fs = require("fs");
    const path = require("path");
    const JSZip = require("./hf/static-checker-space/vendor/jszip.min.js");
    const npmPkg = require("./packages/npm-pptx-editability-audit/index.js");
    const { analyzePptxBuffer } = require("./hf/static-checker-space/ooxml-analyzer.js");
    const data = JSON.parse(fs.readFileSync("./dataset/raw/results.json", "utf8"));
    (async () => {
      for (const row of data.scored_runs) {
        const buf = fs.readFileSync(path.join("./dataset", row.fixture_file));
        const res = await analyzePptxBuffer(buf, JSZip, "en");
        const npmRes = await npmPkg.analyzePptxBytes(buf, "en", JSZip);
        if (res.pei.total !== row.pei_score) throw new Error(row.slug + " pei mismatch: " + res.pei.total + " vs " + row.pei_score);
        if (npmRes.pei.total !== row.pei_score) throw new Error(row.slug + " npm pei mismatch");
        if (res.sensitivity.chartPriority !== row.pei_chart_priority) throw new Error(row.slug + " chart priority mismatch");
        if (res.sensitivity.minimalistSemantic !== row.pei_minimalist_semantic) throw new Error(row.slug + " minimalist mismatch");
        if (res.titlePlaceholderSlides !== row.title_placeholder_slides) throw new Error(row.slug + " title placeholders mismatch");
        if (res.score !== row.editability_score) throw new Error(row.slug + " score mismatch");
        if (res.slideCount !== row.slides) throw new Error(row.slug + " slides mismatch");
        if (res.totalWords !== row.words) throw new Error(row.slug + " words mismatch");
        if (res.totalTextBoxes !== row.text_boxes) throw new Error(row.slug + " textBoxes mismatch");
        if (res.nonTextShapes !== row.non_text_shapes) throw new Error(row.slug + " nonTextShapes mismatch");
        if (res.totalNativeTables !== row.native_tables) throw new Error(row.slug + " tables mismatch");
        if (res.totalNativeCharts !== row.native_charts) throw new Error(row.slug + " charts mismatch");
        if (res.chartsWithWorkbook !== row.charts_with_workbook) throw new Error(row.slug + " workbooks mismatch");
        if (res.totalImages !== row.images) throw new Error(row.slug + " images mismatch");
      }
      console.log("JS_PARITY_OK", data.scored_runs.length);
    })();
    """
    out = subprocess.run(["node", "-e", node_script], cwd=ROOT, capture_output=True, text=True, check=True)
    assert "JS_PARITY_OK 10" in out.stdout
