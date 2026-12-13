"""Open-source OOXML PowerPoint (.pptx) editability analyzer and benchmark audit CLI."""

from .analyzer import (
    EditabilityCheck,
    EditabilityReport,
    PackageExtras,
    PeiBreakdown,
    PptxEditabilityError,
    SlideEditability,
    analyze_pptx,
    analyze_pptx_bytes,
    compute_pei,
    format_markdown_report,
    inspect_package_extras,
    report_to_dict,
)

__all__ = [
    "EditabilityCheck",
    "EditabilityReport",
    "PackageExtras",
    "PeiBreakdown",
    "PptxEditabilityError",
    "SlideEditability",
    "analyze_pptx",
    "analyze_pptx_bytes",
    "compute_pei",
    "format_markdown_report",
    "inspect_package_extras",
    "report_to_dict",
]
__version__ = "0.1.0"
