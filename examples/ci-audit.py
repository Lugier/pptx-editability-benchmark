"""Minimal CI/pipeline integration example using pptx-editability-audit & Research MCP."""

from pathlib import Path
from pptx_editability_audit import analyze_pptx, compute_pei, compute_sensitivity


def audit_generated_deck(pptx_path: Path, min_pei: int = 65) -> None:
    report, extras, sha256 = analyze_pptx(pptx_path)
    pei = compute_pei(report, extras)
    sens = compute_sensitivity(report, extras)
    print(f"File: {pptx_path.name} (sha256={sha256[:12]})")
    print(f"  OOXML-PEI v0.2: {pei.total}/100 | Sensitivity={sens}")
    print(f"  Flattened={report.likely_flattened_slides}/{report.slide_count} | Boxes={report.total_text_boxes} | Tables={report.total_native_tables} | XLSX Charts={extras.charts_with_workbook}")
    if pei.total < min_pei:
        raise SystemExit(f"Editability gate failed: {pei.total} < {min_pei}")


if __name__ == "__main__":
    sample = Path(__file__).resolve().parents[1] / "dataset" / "fixtures" / "slaide-mobility-2035.pptx"
    audit_generated_deck(sample, min_pei=75)
