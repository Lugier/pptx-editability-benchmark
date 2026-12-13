"""Open-source OOXML PowerPoint (.pptx) editability analyzer and benchmark audit CLI."""

from .analyzer import (
    OOXML_PEI_RUBRIC_VERSION,
    SENSITIVITY_PRESETS,
    EditabilityCheck,
    EditabilityReport,
    PackageExtras,
    PeiBreakdown,
    PptxEditabilityError,
    SensitivityScores,
    SlideEditability,
    analyze_pptx,
    analyze_pptx_bytes,
    compute_pei,
    compute_pei_legacy_v1,
    compute_sensitivity,
    format_markdown_report,
    inspect_package_extras,
    report_to_dict,
)

__all__ = [
    "OOXML_PEI_RUBRIC_VERSION",
    "SENSITIVITY_PRESETS",
    "EditabilityCheck",
    "EditabilityReport",
    "PackageExtras",
    "PeiBreakdown",
    "PptxEditabilityError",
    "SensitivityScores",
    "SlideEditability",
    "analyze_pptx",
    "analyze_pptx_bytes",
    "compute_pei",
    "compute_pei_legacy_v1",
    "compute_sensitivity",
    "format_markdown_report",
    "inspect_package_extras",
    "report_to_dict",
]
__version__ = "0.2.0"
