"""DOM-free OOXML PowerPoint (.pptx/.potx/.ppsx) editability and forensics analyzer.

Matches the live methodology used on:
- https://www.slaide.de/check-powerpoint-editability
- https://www.slaide.de/editable-powerpoint-export-benchmark
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import html
import io
from pathlib import Path
import re
from typing import Iterable, Literal
import urllib.parse
import zipfile

WIDE_SLIDE_EMU = 12_192_000  # 13.333 in wide standard 16:9 PowerPoint canvas
DEFAULT_SLIDE_HEIGHT_EMU = 6_858_000  # 7.5 in standard 16:9 PowerPoint height
OOXML_PEI_RUBRIC_VERSION = "ooxml-pei-v0.2"

# Aligned with SlidesGen-Bench (arXiv:2601.09487) Presentation Editability Intelligence,
# scoped specifically to native OOXML structural decomposition without word-count bloat.
SENSITIVITY_PRESETS: dict[str, dict[str, int]] = {
    "balanced_v2": {
        "non_flat": 20,
        "populated": 10,
        "modular_tb": 15,
        "vector_shapes": 10,
        "native_tables": 10,
        "native_charts": 10,
        "masters": 5,
        "title_placeholders": 5,
        "text_reflow": 5,
        "embedded_fonts": 10,
    },
    "chart_priority": {
        "non_flat": 17,
        "populated": 8,
        "modular_tb": 12,
        "vector_shapes": 8,
        "native_tables": 12,
        "native_charts": 18,
        "masters": 5,
        "title_placeholders": 5,
        "text_reflow": 5,
        "embedded_fonts": 10,
    },
    "minimalist_semantic": {
        "non_flat": 25,
        "populated": 10,
        "modular_tb": 12,
        "vector_shapes": 8,
        "native_tables": 7,
        "native_charts": 8,
        "masters": 6,
        "title_placeholders": 8,
        "text_reflow": 6,
        "embedded_fonts": 10,
    },
}

Locale = Literal["en", "de"]


class PptxEditabilityError(ValueError):
    """Raised when an input file is legacy binary .ppt or not a valid OOXML package."""

    def __init__(self, code: Literal["legacy-ppt", "not-pptx"], message: str = "") -> None:
        self.code = code
        super().__init__(message or code)


@dataclass(frozen=True)
class SlideEditability:
    number: int
    path: str
    words: int
    text_boxes: int
    shapes: int
    native_charts: int
    native_tables: int
    images: int
    has_animation: bool
    layout: str | None
    master: str | None
    likely_flattened: bool


@dataclass(frozen=True)
class EditabilityCheck:
    id: Literal["editable-slides", "text-boxes", "master-layout", "charts-tables"]
    passed: bool
    label: str
    detail: str


@dataclass(frozen=True)
class PeiBreakdown:
    """OOXML Production Editability Index (OOXML-PEI v0.2) deterministic sub-scores."""

    non_flattening: int  # max 30 (anti-flattening 20 + populated slides 10)
    modular_structure: int  # max 25 (modular text boxes 15 + vector shapes 10, saturated at 4/slide)
    tables_and_charts: int  # max 20 (native tables 10 + chart workbooks/XML 10)
    theme_and_reflow: int  # max 15 (masters/layouts 5 + semantic title placeholders 5 + reflow 5)
    font_portability: int  # max 10 (embedded fonts >=3 -> 10, >=1 -> 6)
    total: int  # max 100
    rubric_version: str = OOXML_PEI_RUBRIC_VERSION


@dataclass(frozen=True)
class SensitivityScores:
    balanced_v2: int
    chart_priority: int
    minimalist_semantic: int


@dataclass(frozen=True)
class EditabilityReport:
    slide_count: int
    total_words: int
    total_text_boxes: int
    total_shapes: int
    non_text_shapes: int
    total_native_charts: int
    total_native_tables: int
    total_images: int
    animated_slides: int
    unique_layouts: int
    unique_masters: int
    likely_flattened_slides: int
    score: int
    checks: list[EditabilityCheck]
    slides: list[SlideEditability]


@dataclass(frozen=True)
class PackageExtras:
    slide_width_emu: int | None
    slide_height_emu: int | None
    generator_application: str
    embedded_fonts: list[str]
    media_files: int
    media_bytes: int
    charts_with_workbook: int
    morph_slides: int
    transition_slides: int
    animation_effects: int
    title_placeholder_slides: int
    text_boxes_wrap_none: int
    text_boxes_wrap_none_multi_paragraph: int
    wrap_none_pct: float | None
    min_font_pt_13in: float | None
    median_font_pt_13in: float | None
    pct_words_below_12pt_13in: float | None
    external_link_hosts: list[str]
    notes_slides_with_text: int
    total_notes_words: int


_ATTR_RE = re.compile(r'([^\s=>/]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
_REL_TAG_RE = re.compile(r"<Relationship\b[^>]*>")
_ENT_RE = re.compile(r"&(#x[0-9a-fA-F]+|#\d+|[a-z]+);")
_AT_TEXT_RE = re.compile(r"<a:t(?:\s[^>]*)?>([\s\S]*?)</a:t>")
_SP_BLOCK_RE = re.compile(r"<p:sp\b(?![^>]*/>)[^>]*>([\s\S]*?)</p:sp>")
_CXN_SP_RE = re.compile(r"<p:cxnSp(?:\s|/|>)/?")
_TBL_RE = re.compile(r"<a:tbl(?:\s|/|>)/?")
_PIC_RE = re.compile(r"<p:pic(?:\s|/|>)/?")
_PIC_BLOCK_RE = re.compile(r"<p:pic\b(?![^>]*/>)[^>]*>([\s\S]*?)</p:pic>")
_EXT_SIZE_RE = re.compile(r'<a:ext\b[^>]*\bcx="(\d+)"[^>]*\bcy="(\d+)"')
_TIMING_RE = re.compile(r"<p:timing(?:\s|/|>)/?")
_SLD_ID_LST_RE = re.compile(r"<p:sldIdLst\b[\s\S]*?</p:sldIdLst>")
_SLD_ID_RE = re.compile(r"<p:sldId\b[^>]*>")
_RID_RE = re.compile(r'\br:id\s*=\s*"([^"]*)"')
_ANY_ID_RE = re.compile(r'\b[A-Za-z_][\w.-]*:id\s*=\s*"([^"]*)"')
_SLIDE_XML_PATH_RE = re.compile(r"^ppt/slides/slide(\d+)\.xml$", re.IGNORECASE)
_EMBEDDED_FONT_RE = re.compile(r'<p:embeddedFont>[\s\S]*?<p:font\b[^>]*\btypeface="([^"]*)"')
_APP_NAME_RE = re.compile(r"<Application>([\s\S]*?)</Application>")
_AP_BLOCK_RE = re.compile(r"<a:p\b[^>]*>([\s\S]*?)</a:p>")
_AR_BLOCK_RE = re.compile(r"<a:r>([\s\S]*?)</a:r>")
_RPR_SZ_RE = re.compile(r'<a:rPr\b[^>]*\bsz="(\d+)"')
_BODY_PR_RE = re.compile(r"<a:bodyPr\b[^>]*>")

_NAMED_ENTS = {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'"}


def _decode_xml(text: str) -> str:
    def _sub(match: re.Match[str]) -> str:
        ent = match.group(1)
        if ent.startswith("#"):
            num = int(ent[2:], 16) if ent.startswith("#x") else int(ent[1:], 10)
            if 0 <= num <= 0x10FFFF and not (0xD800 <= num <= 0xDFFF):
                return chr(num)
            return match.group(0)
        return _NAMED_ENTS.get(ent, match.group(0))

    return _ENT_RE.sub(_sub, text)


def _extract_text(fragment: str) -> str:
    parts: list[str] = []
    for match in _AT_TEXT_RE.finditer(fragment):
        cleaned = re.sub(r"\s+", " ", _decode_xml(match.group(1))).strip()
        if cleaned:
            parts.append(cleaned)
    return " ".join(parts).strip()


def _word_count(text: str) -> int:
    stripped = text.strip()
    return len(stripped.split()) if stripped else 0


def _rels_path_for(part: str) -> str:
    idx = part.rfind("/")
    return f"{part[: idx + 1]}_rels/{part[idx + 1 :]}.rels"


def _resolve_target(owner_part: str, target: str) -> str:
    if target.startswith("/"):
        return target.lstrip("/")
    base_prefix = owner_part[: owner_part.rfind("/") + 1] if "/" in owner_part else ""
    out: list[str] = []
    for seg in (base_prefix + target).split("/"):
        if seg == "..":
            if out:
                out.pop()
        elif seg not in ("", "."):
            out.append(seg)
    return "/".join(out)


def _parse_attrs(raw_attrs: str) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for m in _ATTR_RE.finditer(raw_attrs):
        name = m.group(1)
        local = name.split(":", 1)[1] if ":" in name else name
        parsed[local] = m.group(2) if m.group(2) is not None else (m.group(3) or "")
    return parsed


def _parse_rels(xml: str) -> list[dict[str, object]]:
    rels: list[dict[str, object]] = []
    for m in _REL_TAG_RE.finditer(xml):
        tag = m.group(0)
        inner = re.sub(r"^<Relationship", "", tag)
        inner = re.sub(r"/?>\s*$", "", inner)
        a = _parse_attrs(inner)
        rels.append(
            {
                "id": a.get("Id", ""),
                "type": a.get("Type", ""),
                "target": html.unescape(_decode_xml(a.get("Target", ""))),
                "external": a.get("TargetMode") == "External",
            }
        )
    return rels


def _attrs_rid(tag: str) -> str | None:
    m = _RID_RE.search(tag) or _ANY_ID_RE.search(tag)
    return m.group(1) if m else None


def _read_zip_text(zf: zipfile.ZipFile, name: str) -> str:
    try:
        return zf.read(name).decode("utf-8", errors="replace")
    except KeyError:
        return ""


def _resolve_slide_order(zf: zipfile.ZipFile) -> list[str]:
    names_set = set(zf.namelist())
    pres_xml = _read_zip_text(zf, "ppt/presentation.xml")
    pres_rels = _parse_rels(_read_zip_text(zf, "ppt/_rels/presentation.xml.rels"))
    by_id = {str(r["id"]): r for r in pres_rels}

    order: list[str] = []
    lst_match = _SLD_ID_LST_RE.search(pres_xml)
    lst_xml = lst_match.group(0) if lst_match else ""
    for m in _SLD_ID_RE.finditer(lst_xml):
        rid = _attrs_rid(m.group(0))
        rel = by_id.get(rid) if rid else None
        if rel and not rel["external"]:
            target = _resolve_target("ppt/presentation.xml", str(rel["target"]))
            if target in names_set and target not in order:
                order.append(target)

    if not order:
        candidates: list[tuple[int, str]] = []
        for p in zf.namelist():
            m = _SLIDE_XML_PATH_RE.match(p)
            if m:
                candidates.append((int(m.group(1)), p))
        order = [p for _, p in sorted(candidates)]
    return order


def _compute_score(slides: list[SlideEditability], unique_layouts: int, unique_masters: int, charts: int, tables: int) -> int:
    if not slides:
        return 0
    likely_flattened = sum(1 for s in slides if s.likely_flattened)
    editable_slides = len(slides) - likely_flattened
    editable_ratio = editable_slides / len(slides)
    slides_with_content = sum(
        1 for s in slides if s.text_boxes > 0 or s.native_tables > 0 or s.native_charts > 0
    )
    content_ratio = slides_with_content / len(slides)

    # JS Math.round(x + 0.0) parity: round half up for non-negative values
    def _js_round(val: float) -> int:
        return int(val + 0.5)

    score = _js_round(editable_ratio * 60) + _js_round(content_ratio * 20)
    if unique_layouts > 0 and unique_masters > 0:
        score += 15
    elif unique_layouts > 0:
        score += 8

    if likely_flattened == 0 or charts > 0 or tables > 0:
        score += 5

    return max(0, min(100, score))


def _build_checks(
    slide_count: int,
    likely_flattened_slides: int,
    total_text_boxes: int,
    total_words: int,
    unique_layouts: int,
    unique_masters: int,
    total_native_charts: int,
    total_native_tables: int,
    locale: Locale,
) -> list[EditabilityCheck]:
    de = locale == "de"
    editable_slides = slide_count - likely_flattened_slides

    if slide_count == 0:
        editable_detail = "Keine Folien gefunden." if de else "No slides found."
    elif likely_flattened_slides == 0:
        editable_detail = (
            f"Alle {slide_count} Folien enthalten bearbeitbare Objekte."
            if de
            else f"All {slide_count} slides contain editable objects."
        )
    else:
        editable_detail = (
            f"{likely_flattened_slides} von {slide_count} Folien wirken wie gerasterte Bild-Folien "
            f"(Bild mit kaum Text). {editable_slides} Folien sind bearbeitbar."
            if de
            else f"{likely_flattened_slides} of {slide_count} slides look flattened "
            f"(image with little or no selectable text). {editable_slides} slides look editable."
        )

    has_data = total_native_charts > 0 or total_native_tables > 0
    if has_data:
        data_detail = (
            f"{total_native_tables} native Tabelle(n) und {total_native_charts} natives PowerPoint-Diagramm(e)."
            if de
            else f"{total_native_tables} native table(s) and {total_native_charts} native PowerPoint chart(s)."
        )
    else:
        data_detail = (
            "Keine nativen PowerPoint-Tabellen oder eingebetteten Chart-Parts erkannt "
            "(Diagramme können als Formen oder Bilder vorliegen)."
            if de
            else "No native PowerPoint tables or embedded chart parts detected "
            "(charts may be exported as shapes or images)."
        )

    return [
        EditabilityCheck(
            id="editable-slides",
            passed=slide_count > 0 and likely_flattened_slides == 0,
            label="Keine verflachten Bild-Folien" if de else "No flattened image-only slides",
            detail=editable_detail,
        ),
        EditabilityCheck(
            id="text-boxes",
            passed=total_text_boxes > 0 and total_words > 0,
            label="Echte PowerPoint-Textfelder" if de else "Real PowerPoint text boxes",
            detail=(
                f"{total_text_boxes} Textfelder mit {total_words} Wörtern über {slide_count} Folien."
                if de
                else f"{total_text_boxes} text boxes with {total_words} words across {slide_count} slides."
            ),
        ),
        EditabilityCheck(
            id="master-layout",
            passed=unique_layouts > 0 and unique_masters > 0,
            label="Folienmaster & Layouts verknüpft" if de else "Slide masters & layouts linked",
            detail=(
                f"{unique_layouts} Folienlayout(s) und {unique_masters} Folienmaster verknüpft."
                if de
                else f"{unique_layouts} slide layout(s) and {unique_masters} slide master(s) linked."
            ),
        ),
        EditabilityCheck(
            id="charts-tables",
            passed=has_data,
            label="Native Tabellen oder Diagramme" if de else "Native tables or charts",
            detail=data_detail,
        ),
    ]


def _open_valid_pptx_zip(data: bytes) -> zipfile.ZipFile:
    if len(data) >= 4 and data[:4] == b"\xd0\xcf\x11\xe0":
        raise PptxEditabilityError("legacy-ppt", "Legacy binary .ppt (OLE2) files are not supported.")
    try:
        zf = zipfile.ZipFile(io.BytesIO(data), "r")
    except zipfile.BadZipFile as exc:
        raise PptxEditabilityError("not-pptx", "File is not a valid ZIP/OOXML package.") from exc

    names = set(zf.namelist())
    if "ppt/presentation.xml" not in names or "[Content_Types].xml" not in names:
        zf.close()
        raise PptxEditabilityError("not-pptx", "Missing ppt/presentation.xml or [Content_Types].xml.")
    return zf


def _read_slide_canvas_dims(zf: zipfile.ZipFile) -> tuple[int, int]:
    pres = _read_zip_text(zf, "ppt/presentation.xml")
    sld_sz_match = re.search(r"<p:sldSz\b[^>]*>", pres)
    sld_sz = sld_sz_match.group(0) if sld_sz_match else ""
    cx_m = re.search(r'\bcx="(\d+)"', sld_sz)
    cy_m = re.search(r'\bcy="(\d+)"', sld_sz)
    cx = int(cx_m.group(1)) if cx_m and int(cx_m.group(1)) > 0 else WIDE_SLIDE_EMU
    cy = int(cy_m.group(1)) if cy_m and int(cy_m.group(1)) > 0 else DEFAULT_SLIDE_HEIGHT_EMU
    return cx, cy


def _max_image_canvas_coverage(xml: str, slide_area_emu2: int) -> float:
    if slide_area_emu2 <= 0:
        return 0.0
    max_ratio = 0.0
    for pic_match in _PIC_BLOCK_RE.finditer(xml):
        ext_m = _EXT_SIZE_RE.search(pic_match.group(1))
        if not ext_m:
            continue
        area = int(ext_m.group(1)) * int(ext_m.group(2))
        ratio = min(1.0, area / slide_area_emu2)
        if ratio > max_ratio:
            max_ratio = ratio
    return max_ratio


def _is_slide_flattened(
    *,
    images: int,
    text_boxes: int,
    words: int,
    shapes: int,
    native_tables: int,
    native_charts: int,
    max_image_coverage: float,
) -> bool:
    """Detect rasterized image-only or full-canvas watermarked screenshot slides.

    Does NOT penalize minimalist photo/hero title slides containing editable <p:sp> text boxes.
    """
    if images < 1 or native_tables > 0 or native_charts > 0:
        return False
    if text_boxes == 0:
        return True
    return max_image_coverage >= 0.65 and words <= 2 and text_boxes <= 1 and shapes <= 1


def _analyze_open_zip(zf: zipfile.ZipFile, locale: Locale = "en") -> tuple[EditabilityReport, list[str]]:
    order = _resolve_slide_order(zf)
    slide_cx, slide_cy = _read_slide_canvas_dims(zf)
    slide_area = slide_cx * slide_cy
    layouts: set[str] = set()
    masters: set[str] = set()
    layout_to_master: dict[str, str | None] = {}
    slides: list[SlideEditability] = []

    for path in order:
        xml = _read_zip_text(zf, path)
        if not xml:
            continue
        rels = _parse_rels(_read_zip_text(zf, _rels_path_for(path)))

        native_charts = 0
        layout: str | None = None
        for rel in rels:
            if rel["external"]:
                continue
            rtype = str(rel["type"])
            target = str(rel["target"])
            if rtype.lower().endswith("/chart") or "/relationships/chart" in rtype:
                native_charts += 1
            elif layout is None and (rtype.lower().endswith("/slidelayout") or "/relationships/slideLayout" in rtype):
                resolved = _resolve_target(path, target)
                if resolved:
                    layout = resolved

        master: str | None = None
        if layout:
            layouts.add(layout)
            if layout in layout_to_master:
                master = layout_to_master[layout]
            else:
                layout_rels = _parse_rels(_read_zip_text(zf, _rels_path_for(layout)))
                for lr in layout_rels:
                    ltype = str(lr["type"])
                    if not lr["external"] and (ltype.lower().endswith("/slidemaster") or "/relationships/slideMaster" in ltype):
                        master = _resolve_target(layout, str(lr["target"]))
                        break
                layout_to_master[layout] = master
            if master:
                masters.add(master)

        text_box_words = 0
        text_boxes = 0
        shapes = 0
        for sp_match in _SP_BLOCK_RE.finditer(xml):
            shapes += 1
            txt = _extract_text(sp_match.group(1))
            if txt:
                text_boxes += 1
                text_box_words += _word_count(txt)

        shapes += len(_CXN_SP_RE.findall(xml))
        all_words = _word_count(_extract_text(xml))
        words = max(text_box_words, all_words)
        native_tables = len(_TBL_RE.findall(xml))
        images = len(_PIC_RE.findall(xml))
        has_animation = bool(_TIMING_RE.search(xml))
        max_cov = _max_image_canvas_coverage(xml, slide_area)
        likely_flattened = _is_slide_flattened(
            images=images,
            text_boxes=text_boxes,
            words=words,
            shapes=shapes,
            native_tables=native_tables,
            native_charts=native_charts,
            max_image_coverage=max_cov,
        )

        slides.append(
            SlideEditability(
                number=len(slides) + 1,
                path=path,
                words=words,
                text_boxes=text_boxes,
                shapes=shapes,
                native_charts=native_charts,
                native_tables=native_tables,
                images=images,
                has_animation=has_animation,
                layout=layout,
                master=master,
                likely_flattened=likely_flattened,
            )
        )

    total_words = sum(s.words for s in slides)
    total_text_boxes = sum(s.text_boxes for s in slides)
    total_shapes = sum(s.shapes for s in slides)
    non_text_shapes = max(0, total_shapes - total_text_boxes)
    total_native_charts = sum(s.native_charts for s in slides)
    total_native_tables = sum(s.native_tables for s in slides)
    total_images = sum(s.images for s in slides)
    animated_slides = sum(1 for s in slides if s.has_animation)
    likely_flattened_slides = sum(1 for s in slides if s.likely_flattened)

    score = _compute_score(slides, len(layouts), len(masters), total_native_charts, total_native_tables)
    checks = _build_checks(
        slide_count=len(slides),
        likely_flattened_slides=likely_flattened_slides,
        total_text_boxes=total_text_boxes,
        total_words=total_words,
        unique_layouts=len(layouts),
        unique_masters=len(masters),
        total_native_charts=total_native_charts,
        total_native_tables=total_native_tables,
        locale=locale,
    )

    report = EditabilityReport(
        slide_count=len(slides),
        total_words=total_words,
        total_text_boxes=total_text_boxes,
        total_shapes=total_shapes,
        non_text_shapes=non_text_shapes,
        total_native_charts=total_native_charts,
        total_native_tables=total_native_tables,
        total_images=total_images,
        animated_slides=animated_slides,
        unique_layouts=len(layouts),
        unique_masters=len(masters),
        likely_flattened_slides=likely_flattened_slides,
        score=score,
        checks=checks,
        slides=slides,
    )
    return report, order


def _inspect_open_extras(zf: zipfile.ZipFile, slide_paths: Iterable[str]) -> PackageExtras:
    pres = _read_zip_text(zf, "ppt/presentation.xml")
    sld_sz_match = re.search(r"<p:sldSz\b[^>]*>", pres)
    sld_sz = sld_sz_match.group(0) if sld_sz_match else ""
    cx_m = re.search(r'\bcx="(\d+)"', sld_sz)
    cy_m = re.search(r'\bcy="(\d+)"', sld_sz)
    slide_width_emu = int(cx_m.group(1)) if cx_m and int(cx_m.group(1)) > 0 else None
    slide_height_emu = int(cy_m.group(1)) if cy_m and int(cy_m.group(1)) > 0 else None
    scale = (WIDE_SLIDE_EMU / slide_width_emu) if slide_width_emu else 1.0

    embedded_fonts = [_decode_xml(m.group(1)) for m in _EMBEDDED_FONT_RE.finditer(pres)]
    app_xml = _read_zip_text(zf, "docProps/app.xml")
    app_m = _APP_NAME_RE.search(app_xml)
    generator_application = _decode_xml(app_m.group(1)).strip() if app_m else ""

    media_files = 0
    media_bytes = 0
    for info in zf.infolist():
        if not info.is_dir() and info.filename.startswith("ppt/media/"):
            media_files += 1
            media_bytes += info.file_size

    charts_with_workbook = 0
    morph_slides = 0
    transition_slides = 0
    animation_effects = 0
    title_placeholder_slides = 0
    text_boxes = 0
    text_boxes_wrap_none = 0
    text_boxes_wrap_none_multi_paragraph = 0
    hosts: set[str] = set()
    sized_runs: list[tuple[float, int]] = []
    notes_paths_seen: set[str] = set()
    notes_slides_with_text = 0
    total_notes_words = 0

    for path in slide_paths:
        xml = _read_zip_text(zf, path)
        for rel in _parse_rels(_read_zip_text(zf, _rels_path_for(path))):
            rtype = str(rel["type"])
            target = str(rel["target"])
            if rel["external"]:
                try:
                    parsed_host = urllib.parse.urlparse(target).netloc
                    hosts.add(parsed_host or target)
                except ValueError:
                    hosts.add(target)
            if rtype.endswith("/chart"):
                chart_path = _resolve_target(path, target)
                chart_rels = _parse_rels(_read_zip_text(zf, _rels_path_for(chart_path)))
                if any(
                    str(c["type"]).endswith("/package") or str(c["target"]).lower().endswith(".xlsx")
                    for c in chart_rels
                ):
                    charts_with_workbook += 1
            if not rel["external"] and (rtype.lower().endswith("/notesslide") or "/relationships/notesSlide" in rtype):
                notes_path = _resolve_target(path, target)
                if notes_path and notes_path not in notes_paths_seen:
                    notes_paths_seen.add(notes_path)
                    n_xml = _read_zip_text(zf, notes_path)
                    n_words = _word_count(_extract_text(n_xml))
                    if n_words > 0:
                        notes_slides_with_text += 1
                        total_notes_words += n_words

        if "p159:morph" in xml:
            morph_slides += 1
        if re.search(r"<p:transition\b", xml):
            transition_slides += 1
        animation_effects += len(re.findall(r'<p:cTn\b[^>]*\bpresetClass="[^"]*"', xml))

        title_in_placeholder = False
        for sp_m in _SP_BLOCK_RE.finditer(xml):
            body = sp_m.group(1)
            if not _extract_text(body):
                continue
            text_boxes += 1
            if re.search(r'<p:ph\b[^>]*\btype="(?:title|ctrTitle)"', body):
                title_in_placeholder = True
            bp_m = _BODY_PR_RE.search(body)
            body_pr = bp_m.group(0) if bp_m else ""
            if re.search(r'\bwrap="none"', body_pr):
                text_boxes_wrap_none += 1
                paras = sum(1 for p_m in _AP_BLOCK_RE.finditer(body) if _extract_text(p_m.group(1)))
                if paras > 1:
                    text_boxes_wrap_none_multi_paragraph += 1
        if title_in_placeholder:
            title_placeholder_slides += 1

        for r_m in _AR_BLOCK_RE.finditer(xml):
            run_body = r_m.group(1)
            w = _word_count(_extract_text(run_body))
            sz_m = _RPR_SZ_RE.search(run_body)
            if w > 0 and sz_m:
                sized_runs.append(((int(sz_m.group(1)) / 100.0) * scale, w))

    min_pt: float | None = None
    median_pt: float | None = None
    pct_below_12: float | None = None
    if sized_runs:
        sized_runs.sort(key=lambda pair: pair[0])
        total_run_words = sum(w for _, w in sized_runs)
        seen = 0
        for pt, w in sized_runs:
            seen += w
            if seen * 2 >= total_run_words:
                median_pt = round(pt, 2)
                break
        min_pt = round(sized_runs[0][0], 2)
        below = sum(w for pt, w in sized_runs if pt < 12.0)
        pct_below_12 = round((below / total_run_words) * 100.0, 1)

    wrap_none_pct = round((text_boxes_wrap_none / text_boxes) * 100.0, 1) if text_boxes > 0 else None

    return PackageExtras(
        slide_width_emu=slide_width_emu,
        slide_height_emu=slide_height_emu,
        generator_application=generator_application,
        embedded_fonts=embedded_fonts,
        media_files=media_files,
        media_bytes=media_bytes,
        charts_with_workbook=charts_with_workbook,
        morph_slides=morph_slides,
        transition_slides=transition_slides,
        animation_effects=animation_effects,
        title_placeholder_slides=title_placeholder_slides,
        text_boxes_wrap_none=text_boxes_wrap_none,
        text_boxes_wrap_none_multi_paragraph=text_boxes_wrap_none_multi_paragraph,
        wrap_none_pct=wrap_none_pct,
        min_font_pt_13in=min_pt,
        median_font_pt_13in=median_pt,
        pct_words_below_12pt_13in=pct_below_12,
        external_link_hosts=sorted(hosts),
        notes_slides_with_text=notes_slides_with_text,
        total_notes_words=total_notes_words,
    )


def analyze_pptx_bytes(
    data: bytes,
    locale: Locale = "en",
) -> tuple[EditabilityReport, PackageExtras, str]:
    """Analyze raw .pptx bytes, returning (EditabilityReport, PackageExtras, sha256_hex)."""
    digest = hashlib.sha256(data).hexdigest()
    with _open_valid_pptx_zip(data) as zf:
        report, order = _analyze_open_zip(zf, locale=locale)
        extras = _inspect_open_extras(zf, order)
    return report, extras, digest


def analyze_pptx(
    path: str | Path,
    locale: Locale = "en",
) -> tuple[EditabilityReport, PackageExtras, str]:
    """Analyze a .pptx/.potx/.ppsx file on disk."""
    raw = Path(path).read_bytes()
    return analyze_pptx_bytes(raw, locale=locale)


def inspect_package_extras(path: str | Path) -> PackageExtras:
    """Convenience wrapper returning only PackageExtras for a .pptx file."""
    _, extras, _ = analyze_pptx(path)
    return extras


def _js_round(val: float) -> int:
    return int(val + 0.5)


def _normalized_axes(report: EditabilityReport, extras: PackageExtras) -> dict[str, float]:
    n = report.slide_count
    if n == 0:
        return {k: 0.0 for k in SENSITIVITY_PRESETS["balanced_v2"]}

    slides_with_content = sum(
        1 for s in report.slides if s.text_boxes > 0 or s.native_tables > 0 or s.native_charts > 0
    )
    avg_tb = report.total_text_boxes / n
    avg_nt = report.non_text_shapes / n
    reflow_ratio = (
        max(0.0, 1.0 - (extras.wrap_none_pct / 100.0)) if extras.wrap_none_pct is not None else 0.0
    )
    master_ratio = (
        1.0
        if (report.unique_masters > 0 and report.unique_layouts > 0)
        else (0.6 if report.unique_layouts > 0 else 0.0)
    )
    return {
        "non_flat": (n - report.likely_flattened_slides) / n,
        "populated": slides_with_content / n,
        "modular_tb": min(1.0, avg_tb / 4.0),
        "vector_shapes": min(1.0, avg_nt / 4.0),
        "native_tables": 1.0 if report.total_native_tables > 0 else 0.0,
        "native_charts": (
            1.0
            if extras.charts_with_workbook > 0
            else (0.5 if report.total_native_charts > 0 else 0.0)
        ),
        "masters": master_ratio,
        "title_placeholders": min(1.0, extras.title_placeholder_slides / n),
        "text_reflow": reflow_ratio,
        "embedded_fonts": (
            1.0
            if len(extras.embedded_fonts) >= 3
            else (0.6 if len(extras.embedded_fonts) >= 1 else 0.0)
        ),
    }


def _score_weighted_axes(norm: dict[str, float], weights: dict[str, int]) -> PeiBreakdown:
    pts = {k: _js_round(weights[k] * norm[k]) for k in weights}
    non_flattening = pts["non_flat"] + pts["populated"]
    modular_structure = pts["modular_tb"] + pts["vector_shapes"]
    tables_and_charts = pts["native_tables"] + pts["native_charts"]
    theme_and_reflow = pts["masters"] + pts["title_placeholders"] + pts["text_reflow"]
    font_portability = pts["embedded_fonts"]
    total = non_flattening + modular_structure + tables_and_charts + theme_and_reflow + font_portability
    return PeiBreakdown(
        non_flattening=non_flattening,
        modular_structure=modular_structure,
        tables_and_charts=tables_and_charts,
        theme_and_reflow=theme_and_reflow,
        font_portability=font_portability,
        total=total,
    )


def compute_pei(report: EditabilityReport, extras: PackageExtras) -> PeiBreakdown:
    """Compute the deterministic OOXML-PEI v0.2 score (zero raw word-count bloat bias)."""
    if report.slide_count == 0:
        return PeiBreakdown(0, 0, 0, 0, 0, 0)
    return _score_weighted_axes(_normalized_axes(report, extras), SENSITIVITY_PRESETS["balanced_v2"])


def compute_sensitivity(report: EditabilityReport, extras: PackageExtras) -> SensitivityScores:
    """Evaluate ranking stability across 3 explicit weight presets."""
    if report.slide_count == 0:
        return SensitivityScores(0, 0, 0)
    norm = _normalized_axes(report, extras)
    return SensitivityScores(
        balanced_v2=_score_weighted_axes(norm, SENSITIVITY_PRESETS["balanced_v2"]).total,
        chart_priority=_score_weighted_axes(norm, SENSITIVITY_PRESETS["chart_priority"]).total,
        minimalist_semantic=_score_weighted_axes(norm, SENSITIVITY_PRESETS["minimalist_semantic"]).total,
    )


def compute_pei_legacy_v1(report: EditabilityReport, extras: PackageExtras) -> dict[str, int]:
    """Historical v0.1 rubric retained strictly for CHANGELOG / regression reproducibility."""
    if report.slide_count == 0:
        return {"non_flattening": 0, "containers": 0, "geometry_tables": 0, "packaging_fonts": 0, "chart_workbooks": 0, "total": 0}
    n = report.slide_count
    nf = _js_round(30 * ((n - report.likely_flattened_slides) / n))
    containers = min(15, _js_round(15 * ((report.total_text_boxes / n) / 15.0))) + min(
        10, _js_round(10 * ((report.total_words / n) / 120.0))
    )
    geom = min(15, _js_round(15 * ((report.non_text_shapes / n) / 12.0))) + (
        5 if report.total_native_tables > 0 else 0
    )
    slides_with_content = sum(
        1 for s in report.slides if s.text_boxes > 0 or s.native_tables > 0 or s.native_charts > 0
    )
    pkg = (
        (5 if (report.unique_masters > 0 and report.unique_layouts > 0) else 0)
        + min(5, _js_round(5 * (slides_with_content / n)))
        + (5 if len(extras.embedded_fonts) >= 3 else (3 if len(extras.embedded_fonts) >= 1 else 0))
    )
    charts = (5 if report.total_native_charts > 0 else 0) + (5 if extras.charts_with_workbook > 0 else 0)
    return {
        "non_flattening": nf,
        "containers": containers,
        "geometry_tables": geom,
        "packaging_fonts": pkg,
        "chart_workbooks": charts,
        "total": nf + containers + geom + pkg + charts,
    }


def report_to_dict(
    report: EditabilityReport,
    extras: PackageExtras,
    file_name: str,
    sha256: str,
    file_size_bytes: int,
) -> dict[str, object]:
    return {
        "file": file_name,
        "sha256": sha256,
        "file_size_bytes": file_size_bytes,
        "pei": asdict(compute_pei(report, extras)),
        "sensitivity": asdict(compute_sensitivity(report, extras)),
        "pei_legacy_v1": compute_pei_legacy_v1(report, extras),
        "report": asdict(report),
        "extras": asdict(extras),
    }


def format_markdown_report(
    report: EditabilityReport,
    extras: PackageExtras,
    file_name: str,
    locale: Locale = "en",
) -> str:
    de = locale == "de"
    pei = compute_pei(report, extras)
    sens = compute_sensitivity(report, extras)
    nowrap_label = 'Textumbruch wrap="none"' if de else 'No-wrap text boxes (wrap="none")'
    median_label = 'Median-Schriftgröße (skaliert auf 13.333")' if de else 'Median font size (scaled to 13.333")'
    lines = [
        f"# {'PowerPoint-Bearbeitbarkeitsbericht' if de else 'PowerPoint Editability Report'}: {file_name}",
        "",
        f"- **OOXML-PEI Score ({pei.rubric_version}):** {pei.total}/100 (Non-Flat {pei.non_flattening}/30 · Modular/Vector {pei.modular_structure}/25 · Tables/Charts {pei.tables_and_charts}/20 · Theme/Reflow {pei.theme_and_reflow}/15 · Font Embedding {pei.font_portability}/10)",
        f"- **Sensitivity Presets:** Balanced {sens.balanced_v2}/100 · Chart-Priority {sens.chart_priority}/100 · Minimalist-Semantic {sens.minimalist_semantic}/100",
        f"- **{'Basis-Score (Anti-Flattening)' if de else 'Base Score (Anti-Flattening)'}:** {report.score}/100",
        f"- **{'Folien' if de else 'Slides'}:** {report.slide_count}",
        f"- **{'Wörter' if de else 'Words'}:** {report.total_words}",
        f"- **{'Textfelder' if de else 'Text boxes'}:** {report.total_text_boxes}",
        f"- **{'Formen (gesamt / ohne Text)' if de else 'Shapes (total / non-text)'}:** {report.total_shapes} / {report.non_text_shapes}",
        f"- **{'Native Tabellen' if de else 'Native tables'}:** {report.total_native_tables}",
        f"- **{'Native Diagramme (mit Excel-Datenblatt)' if de else 'Native charts (with workbook)'}:** {report.total_native_charts} ({extras.charts_with_workbook})",
        f"- **{'Bilder' if de else 'Images'}:** {report.total_images}",
        f"- **{'Layouts / Master' if de else 'Layouts / Masters'}:** {report.unique_layouts} / {report.unique_masters}",
        f"- **{'Wahrscheinlich verflachte Bild-Folien' if de else 'Likely flattened image slides'}:** {report.likely_flattened_slides}",
        f"- **{nowrap_label}:** {extras.wrap_none_pct if extras.wrap_none_pct is not None else '—'}%",
        f"- **{median_label}:** {extras.median_font_pt_13in or '—'} pt",
        f"- **{'Eingebettete Schriften' if de else 'Embedded fonts'}:** {', '.join(extras.embedded_fonts) if extras.embedded_fonts else ('Keine' if de else 'None')}",
        "",
        f"## {'Prüfungen' if de else 'Checks'}",
        *[f"- [{'x' if c.passed else ' '}] **{c.label}:** {c.detail}" for c in report.checks],
        "",
        f"## {'Folien im Detail' if de else 'Slide Breakdown'}",
        "| Slide | Words | Text boxes | Shapes | Tables | Charts | Images | Status |"
        if not de
        else "| Folie | Wörter | Textfelder | Formen | Tabellen | Diagramme | Bilder | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for s in report.slides:
        status = (
            ("Bild-Folie" if de else "Likely flattened")
            if s.likely_flattened
            else ("Bearbeitbar" if de else "Editable")
        )
        lines.append(
            f"| {s.number} | {s.words} | {s.text_boxes} | {s.shapes} | "
            f"{s.native_tables} | {s.native_charts} | {s.images} | {status} |"
        )
    lines.append("")
    return "\n".join(lines)
