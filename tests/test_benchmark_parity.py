"""Parity, validation, PII-hygiene, CLI, and app smoke tests."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLIO_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pptx_editability_audit import (  # noqa: E402
    PptxEditabilityError,
    analyze_pptx,
    analyze_pptx_bytes,
    compute_pei,
    format_markdown_report,
)
from pptx_editability_audit.cli import main as cli_main  # noqa: E402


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
            "<p:sldIdLst><p:sldId id=\"256\" r:id=\"rId1\"/></p:sldIdLst>"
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


def test_parity_with_benchmark_kit_comparison_csv() -> None:
    ref_csv = FOLIO_ROOT / "benchmark-kit" / "results" / "comparison.csv"
    assert ref_csv.exists(), "Reference comparison.csv missing"
    pub_csv = ROOT / "dataset" / "data" / "mobility_2035.csv"
    assert pub_csv.exists(), "Generated dataset/data/mobility_2035.csv missing"

    ref_rows = {row["slug"]: row for row in csv.DictReader(ref_csv.open(encoding="utf-8"))}
    pub_rows = {row["slug"]: row for row in csv.DictReader(pub_csv.open(encoding="utf-8"))}
    assert set(ref_rows.keys()) == set(pub_rows.keys())

    for slug, ref in ref_rows.items():
        pub = pub_rows[slug]
        fixture = ROOT / "dataset" / str(pub["fixture_file"])
        assert fixture.exists()
        report, extras, _ = analyze_pptx(fixture)
        pei = compute_pei(report, extras)

        assert pei.total == int(pub["pei_score"]), slug
        assert report.score == int(ref["editability_score"]), slug
        assert report.slide_count == int(ref["slides"]), slug
        assert report.likely_flattened_slides == int(ref["flattened_slides"]), slug
        assert report.total_words == int(ref["words"]), slug
        assert report.total_text_boxes == int(ref["text_boxes"]), slug
        assert report.non_text_shapes == int(ref["non_text_shapes"]), slug
        assert report.total_native_tables == int(ref["native_tables"]), slug
        assert report.total_native_charts == int(ref["native_charts"]), slug
        assert report.total_images == int(ref["images"]), slug
        assert report.unique_masters == int(ref["masters"]), slug
        assert report.unique_layouts == int(ref["layouts"]), slug
        assert extras.charts_with_workbook == int(ref["charts_with_workbook"]), slug

        if ref["wrap_none_pct"]:
            assert extras.wrap_none_pct == float(ref["wrap_none_pct"]), slug
        if ref["median_font_pt_13in"]:
            assert extras.median_font_pt_13in == float(ref["median_font_pt_13in"]), slug
        if ref["generator_application"]:
            assert extras.generator_application == ref["generator_application"], slug


def test_public_fixtures_strip_tester_names() -> None:
    fixtures = sorted((ROOT / "dataset" / "fixtures").glob("*.pptx"))
    assert len(fixtures) == 7
    for fixture in fixtures:
        with zipfile.ZipFile(fixture) as zf:
            if "docProps/core.xml" in zf.namelist():
                core = zf.read("docProps/core.xml").decode("utf-8", errors="replace")
                creators = re.findall(r"<dc:creator[^>]*>(.*?)</dc:creator>", core)
                editors = re.findall(r"<cp:lastModifiedBy[^>]*>(.*?)</cp:lastModifiedBy>", core)
                for val in creators + editors:
                    assert val in ("", "Slaide", "Benchmark Tester", "Manus"), f"Unexpected creator metadata in {fixture.name}: {val}"


def test_flattened_slide_detection_and_invalid_inputs() -> None:
    flattened_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        "<p:cSld><p:spTree><p:pic/></p:spTree></p:cSld>"
        "</p:sld>"
    )
    report, _, _ = analyze_pptx_bytes(_make_minimal_pptx(flattened_xml), locale="en")
    assert report.slide_count == 1
    assert report.likely_flattened_slides == 1
    assert report.score < 20
    assert report.checks[0].passed is False

    md = format_markdown_report(report, analyze_pptx_bytes(_make_minimal_pptx(flattened_xml))[1], "flat.pptx", locale="de")
    assert "Bild-Folie" in md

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
    assert out["pei"]["total"] == 90
    assert out["report"]["score"] == 100
    assert out["report"]["slide_count"] == 13

    canva = ROOT / "dataset" / "fixtures" / "canva-mobility-2035.pptx"
    rc_fail = cli_main([str(canva), "--format", "csv", "--fail-below", "99"])
    assert rc_fail == 2


def test_gradio_app_handlers_and_samples(tmp_path: Path) -> None:
    sys.path.insert(0, str(ROOT))
    import app as hf_app  # noqa: E402

    scored_rows, scored_headers = hf_app.load_benchmark_tables()
    assert len(scored_rows) == 7
    assert len(scored_headers) == 15

    for label in hf_app.SAMPLE_OPTIONS:
        summary, slides, md, raw_json = hf_app.inspect_deck(None, label, "de")
        assert "PEI-100 Score:" in summary
        assert len(slides) >= 5
        assert "PowerPoint-Bearbeitbarkeitsbericht" in md
        parsed = json.loads(raw_json)
        assert "pei" in parsed and "report" in parsed and "extras" in parsed

    bad_file = tmp_path / "broken.pptx"
    bad_file.write_bytes(b"corrupt")
    err_md, err_rows, _, err_json = hf_app.inspect_deck(str(bad_file), "", "en")
    assert "not-pptx" in err_md
    assert err_rows == []
    assert json.loads(err_json)["error"] == "not-pptx"


def test_static_space_js_analyzer_parity() -> None:
    node_script = """
    const fs = require("fs");
    const path = require("path");
    const JSZip = require("./hf/static-checker-space/vendor/jszip.min.js");
    const { analyzePptxBuffer } = require("./hf/static-checker-space/ooxml-analyzer.js");
    const data = JSON.parse(fs.readFileSync("./dataset/data/results.json", "utf8"));
    (async () => {
      for (const row of data.scored_runs) {
        const buf = fs.readFileSync(path.join("./dataset", row.fixture_file));
        const res = await analyzePptxBuffer(buf, JSZip, "en");
        if (res.pei.total !== row.pei_score) throw new Error(row.slug + " pei mismatch: " + res.pei.total + " vs " + row.pei_score);
        if (res.score !== row.editability_score) throw new Error(row.slug + " score mismatch: " + res.score);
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
    assert "JS_PARITY_OK 7" in out.stdout


