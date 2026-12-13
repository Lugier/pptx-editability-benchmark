"""Open-source OOXML PowerPoint (.pptx) editability analyzer and benchmark audit CLI."""

from .analyzer import (
    EditabilityCheck,
    EditabilityReport,
    PackageExtras,
    PptxEditabilityError,
    SlideEditability,
    analyze_pptx,
    analyze_pptx_bytes,
    format_markdown_report,
    inspect_package_extras,
    report_to_dict,
)

__all__ = [
    "EditabilityCheck",
    "EditabilityReport",
    "PackageExtras",
    "PptxEditabilityError",
    "SlideEditability",
    "analyze_pptx",
    "analyze_pptx_bytes",
    "format_markdown_report",
    "inspect_package_extras",
    "report_to_dict",
]
__version__ = "0.1.0"
