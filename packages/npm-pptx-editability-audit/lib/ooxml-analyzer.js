// Browser + Node OOXML PowerPoint (.pptx) editability analyzer with full benchmark parity.
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.PptxEditabilityAnalyzer = factory();
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const WIDE_SLIDE_EMU = 12192000;
  const DEFAULT_SLIDE_HEIGHT_EMU = 6858000;
  const OOXML_PEI_RUBRIC_VERSION = "ooxml-pei-v0.2";
  const SENSITIVITY_PRESETS = {
    balanced_v2: {
      non_flat: 20, populated: 10, modular_tb: 15, vector_shapes: 10,
      native_tables: 10, native_charts: 10, masters: 5, title_placeholders: 5,
      text_reflow: 5, embedded_fonts: 10,
    },
    chart_priority: {
      non_flat: 17, populated: 8, modular_tb: 12, vector_shapes: 8,
      native_tables: 12, native_charts: 18, masters: 5, title_placeholders: 5,
      text_reflow: 5, embedded_fonts: 10,
    },
    minimalist_semantic: {
      non_flat: 25, populated: 10, modular_tb: 12, vector_shapes: 8,
      native_tables: 7, native_charts: 8, masters: 6, title_placeholders: 8,
      text_reflow: 6, embedded_fonts: 10,
    },
  };
  const NAMED_ENTS = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'" };

  function decodeXml(str) {
    return String(str || "").replace(/&(#x[0-9a-fA-F]+|#\d+|[a-z]+);/g, (m, e) => {
      if (e[0] === "#") {
        const n = e[1] === "x" || e[1] === "X" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
        if (Number.isFinite(n) && n >= 0 && n <= 0x10ffff && !(n >= 0xd800 && n <= 0xdfff)) {
          return String.fromCodePoint(n);
        }
        return m;
      }
      return NAMED_ENTS[e] || m;
    });
  }

  function extractText(fragment) {
    const parts = [];
    for (const m of fragment.matchAll(/<a:t(?:\s[^>]*)?>([\s\S]*?)<\/a:t>/g)) {
      const cleaned = decodeXml(m[1]).replace(/\s+/g, " ").trim();
      if (cleaned) parts.push(cleaned);
    }
    return parts.join(" ").trim();
  }

  function wordCount(text) {
    const t = text.trim();
    return t ? t.split(/\s+/).filter(Boolean).length : 0;
  }

  function countMatches(xml, re) {
    let n = 0;
    for (const _ of xml.matchAll(re)) n++;
    return n;
  }

  function relsPathFor(part) {
    const i = part.lastIndexOf("/");
    return `${part.slice(0, i + 1)}_rels/${part.slice(i + 1)}.rels`;
  }

  function resolveTarget(ownerPart, target) {
    if (target.startsWith("/")) return target.slice(1);
    const i = ownerPart.lastIndexOf("/");
    const prefix = i >= 0 ? ownerPart.slice(0, i + 1) : "";
    const out = [];
    for (const seg of (prefix + target).split("/")) {
      if (seg === "..") out.pop();
      else if (seg !== "" && seg !== ".") out.push(seg);
    }
    return out.join("/");
  }

  function parseRels(xml) {
    const rels = [];
    for (const m of xml.matchAll(/<Relationship\b[^>]*>/g)) {
      const raw = m[0];
      const getAttr = (k) => raw.match(new RegExp(`\\b${k}\\s*=\\s*"([^"]*)"`))?.[1] ?? "";
      rels.push({
        id: getAttr("Id"),
        type: getAttr("Type"),
        target: decodeXml(getAttr("Target")),
        external: /TargetMode="External"/.test(raw),
      });
    }
    return rels;
  }

  function attrsRid(tag) {
    return (tag.match(/\br:id\s*=\s*"([^"]*)"/) || tag.match(/\b[A-Za-z_][\w.-]*:id\s*=\s*"([^"]*)"/))?.[1];
  }

  function computeScore(report) {
    if (report.slideCount === 0) return 0;
    const editableSlides = report.slideCount - report.likelyFlattenedSlides;
    const editableRatio = editableSlides / report.slideCount;
    const slidesWithContent = report.slides.filter(
      (s) => s.textBoxes > 0 || s.nativeTables > 0 || s.nativeCharts > 0
    ).length;
    const contentRatio = slidesWithContent / report.slideCount;
    let score = Math.round(editableRatio * 60) + Math.round(contentRatio * 20);
    if (report.uniqueLayouts > 0 && report.uniqueMasters > 0) score += 15;
    else if (report.uniqueLayouts > 0) score += 8;
    if (report.likelyFlattenedSlides === 0 || report.totalNativeCharts > 0 || report.totalNativeTables > 0) {
      score += 5;
    }
    return Math.max(0, Math.min(100, score));
  }

  function buildChecks(base, locale) {
    const de = locale === "de";
    const editableSlides = base.slideCount - base.likelyFlattenedSlides;
    const hasData = base.totalNativeCharts > 0 || base.totalNativeTables > 0;
    return [
      {
        id: "editable-slides",
        passed: base.slideCount > 0 && base.likelyFlattenedSlides === 0,
        label: de ? "Keine verflachten Bild-Folien" : "No flattened image-only slides",
        detail:
          base.slideCount === 0
            ? de ? "Keine Folien gefunden." : "No slides found."
            : base.likelyFlattenedSlides === 0
              ? de ? `Alle ${base.slideCount} Folien enthalten bearbeitbare Objekte.` : `All ${base.slideCount} slides contain editable objects.`
              : de
                ? `${base.likelyFlattenedSlides} von ${base.slideCount} Folien wirken wie gerasterte Bild-Folien. ${editableSlides} Folien sind bearbeitbar.`
                : `${base.likelyFlattenedSlides} of ${base.slideCount} slides look flattened. ${editableSlides} slides look editable.`,
      },
      {
        id: "text-boxes",
        passed: base.totalTextBoxes > 0 && base.totalWords > 0,
        label: de ? "Echte PowerPoint-Textfelder" : "Real PowerPoint text boxes",
        detail: de
          ? `${base.totalTextBoxes} Textfelder mit ${base.totalWords} Wörtern über ${base.slideCount} Folien.`
          : `${base.totalTextBoxes} text boxes with ${base.totalWords} words across ${base.slideCount} slides.`,
      },
      {
        id: "master-layout",
        passed: base.uniqueLayouts > 0 && base.uniqueMasters > 0,
        label: de ? "Folienmaster & Layouts verknüpft" : "Slide masters & layouts linked",
        detail: de
          ? `${base.uniqueLayouts} Folienlayout(s) und ${base.uniqueMasters} Folienmaster verknüpft.`
          : `${base.uniqueLayouts} slide layout(s) and ${base.uniqueMasters} slide master(s) linked.`,
      },
      {
        id: "charts-tables",
        passed: hasData,
        label: de ? "Native Tabellen oder Diagramme" : "Native tables or charts",
        detail: hasData
          ? de
            ? `${base.totalNativeTables} native Tabelle(n) und ${base.totalNativeCharts} natives PowerPoint-Diagramm(e).`
            : `${base.totalNativeTables} native table(s) and ${base.totalNativeCharts} native PowerPoint chart(s).`
          : de
            ? "Keine nativen Tabellen oder eingebetteten Chart-Parts erkannt (Diagramme können als Formen oder Bilder vorliegen)."
            : "No native PowerPoint tables or embedded chart parts detected (charts may be exported as shapes or images).",
      },
    ];
  }

  async function analyzePptxBuffer(input, JSZipLib, locale = "en") {
    const src = input instanceof Uint8Array ? input : new Uint8Array(input);
    if (src.length >= 4 && src[0] === 0xd0 && src[1] === 0xcf && src[2] === 0x11 && src[3] === 0xe0) {
      throw Object.assign(new Error("Legacy binary .ppt (OLE2) files are not supported."), { code: "legacy-ppt" });
    }
    let zip;
    try {
      zip = await JSZipLib.loadAsync(src);
    } catch {
      throw Object.assign(new Error("File is not a valid ZIP/OOXML package."), { code: "not-pptx" });
    }
    const readText = async (p) => (await zip.file(p)?.async("string")) ?? "";
    if (!zip.file("ppt/presentation.xml") || !zip.file("[Content_Types].xml")) {
      throw Object.assign(new Error("Missing ppt/presentation.xml or [Content_Types].xml."), { code: "not-pptx" });
    }

    const presXml = await readText("ppt/presentation.xml");
    const presRels = parseRels(await readText("ppt/_rels/presentation.xml.rels"));
    const byId = new Map(presRels.map((r) => [r.id, r]));
    const order = [];
    const lst = presXml.match(/<p:sldIdLst\b[\s\S]*?<\/p:sldIdLst>/)?.[0] ?? "";
    for (const m of lst.matchAll(/<p:sldId\b[^>]*>/g)) {
      const id = attrsRid(m[0]);
      const rel = id ? byId.get(id) : undefined;
      if (rel && !rel.external) {
        const target = resolveTarget("ppt/presentation.xml", rel.target);
        if (zip.file(target) && !order.includes(target)) order.push(target);
      }
    }
    if (order.length === 0) {
      for (const p of Object.keys(zip.files).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))) {
        if (!zip.files[p].dir && /^ppt\/slides\/slide\d+\.xml$/i.test(p)) order.push(p);
      }
    }

    const sldSz = presXml.match(/<p:sldSz\b[^>]*>/)?.[0] ?? "";
    const slideWidthEmu = Number(sldSz.match(/\bcx="(\d+)"/)?.[1] ?? 0) || null;
    const slideHeightEmu = Number(sldSz.match(/\bcy="(\d+)"/)?.[1] ?? 0) || null;
    const canvasCx = slideWidthEmu || WIDE_SLIDE_EMU;
    const canvasCy = slideHeightEmu || DEFAULT_SLIDE_HEIGHT_EMU;
    const slideAreaEmu2 = canvasCx * canvasCy;
    const scale = slideWidthEmu ? WIDE_SLIDE_EMU / slideWidthEmu : 1;
    const embeddedFonts = [...presXml.matchAll(/<p:embeddedFont>[\s\S]*?<p:font\b[^>]*\btypeface="([^"]*)"/g)].map(
      (m) => decodeXml(m[1])
    );
    const appXml = await readText("docProps/app.xml");
    const generatorApplication = decodeXml(appXml.match(/<Application>([\s\S]*?)<\/Application>/)?.[1] ?? "").trim();

    const layouts = new Set();
    const masters = new Set();
    const layoutToMaster = new Map();
    const slides = [];
    const sizedRuns = [];
    let chartsWithWorkbook = 0;
    let titlePlaceholderSlides = 0;
    let wrapNoneBoxes = 0;
    let totalBoxesForWrap = 0;

    for (const path of order) {
      const xml = await readText(path);
      if (!xml) continue;
      const rels = parseRels(await readText(relsPathFor(path)));
      let nativeCharts = 0;
      let layout = null;
      for (const r of rels) {
        if (r.external) continue;
        if (/\/chart$/i.test(r.type) || r.type.includes("/relationships/chart")) {
          nativeCharts++;
          const cPath = resolveTarget(path, r.target);
          const cRels = parseRels(await readText(relsPathFor(cPath)));
          if (cRels.some((c) => /\/package$/.test(c.type) || /\.xlsx$/i.test(c.target))) chartsWithWorkbook++;
        } else if (!layout && (/\/slideLayout$/i.test(r.type) || r.type.includes("/relationships/slideLayout"))) {
          layout = resolveTarget(path, r.target) || null;
        }
      }

      let master = null;
      if (layout) {
        layouts.add(layout);
        if (layoutToMaster.has(layout)) master = layoutToMaster.get(layout);
        else {
          const lRels = parseRels(await readText(relsPathFor(layout)));
          const mRel = lRels.find((r) => !r.external && (/\/slideMaster$/i.test(r.type) || r.type.includes("/relationships/slideMaster")));
          master = mRel ? resolveTarget(layout, mRel.target) : null;
          layoutToMaster.set(layout, master);
        }
        if (master) masters.add(master);
      }

      let spWords = 0;
      let textBoxes = 0;
      let shapes = 0;
      let titleInPlaceholder = false;
      for (const sp of xml.matchAll(/<p:sp\b(?![^>]*\/>)[^>]*>([\s\S]*?)<\/p:sp>/g)) {
        shapes++;
        const txt = extractText(sp[1]);
        if (txt) {
          textBoxes++;
          totalBoxesForWrap++;
          spWords += wordCount(txt);
          if (/<p:ph\b[^>]*\btype="(?:title|ctrTitle)"/.test(sp[1])) titleInPlaceholder = true;
          const bp = sp[1].match(/<a:bodyPr\b[^>]*>/)?.[0] ?? "";
          if (/\bwrap="none"/.test(bp)) wrapNoneBoxes++;
        }
      }
      if (titleInPlaceholder) titlePlaceholderSlides++;
      shapes += countMatches(xml, /<p:cxnSp(?:\s|\/|>)/g);
      const words = Math.max(spWords, wordCount(extractText(xml)));
      const nativeTables = countMatches(xml, /<a:tbl(?:\s|\/|>)/g);
      const images = countMatches(xml, /<p:pic(?:\s|\/|>)/g);
      const hasAnimation = /<p:timing(?:\s|\/|>)/.test(xml);
      let maxImageCoverage = 0;
      if (slideAreaEmu2 > 0) {
        for (const pic of xml.matchAll(/<p:pic\b(?![^>]*\/>)[^>]*>([\s\S]*?)<\/p:pic>/g)) {
          const ext = pic[1].match(/<a:ext\b[^>]*\bcx="(\d+)"[^>]*\bcy="(\d+)"/);
          if (ext) {
            const cov = Math.min(1, (Number(ext[1]) * Number(ext[2])) / slideAreaEmu2);
            if (cov > maxImageCoverage) maxImageCoverage = cov;
          }
        }
      }
      const hasNativeData = nativeTables > 0 || nativeCharts > 0;
      const likelyFlattened = images >= 1 && !hasNativeData && (
        textBoxes === 0 || (maxImageCoverage >= 0.65 && words <= 2 && textBoxes <= 1 && shapes <= 1)
      );

      for (const r of xml.matchAll(/<a:r>([\s\S]*?)<\/a:r>/g)) {
        const w = wordCount(extractText(r[1]));
        const sz = r[1].match(/<a:rPr\b[^>]*\bsz="(\d+)"/)?.[1];
        if (w > 0 && sz) sizedRuns.push({ pt: (Number(sz) / 100) * scale, words: w });
      }

      slides.push({ number: slides.length + 1, path, words, textBoxes, shapes, nativeCharts, nativeTables, images, hasAnimation, layout, master, likelyFlattened });
    }

    let medianFontPt13in = null;
    if (sizedRuns.length > 0) {
      sizedRuns.sort((a, b) => a.pt - b.pt);
      const total = sizedRuns.reduce((acc, r) => acc + r.words, 0);
      let seen = 0;
      for (const r of sizedRuns) {
        seen += r.words;
        if (seen * 2 >= total) {
          medianFontPt13in = Number(r.pt.toFixed(2));
          break;
        }
      }
    }

    const totalShapes = slides.reduce((a, s) => a + s.shapes, 0);
    const totalTextBoxes = slides.reduce((a, s) => a + s.textBoxes, 0);
    const base = {
      slideCount: slides.length,
      totalWords: slides.reduce((a, s) => a + s.words, 0),
      totalTextBoxes,
      totalShapes,
      nonTextShapes: Math.max(0, totalShapes - totalTextBoxes),
      totalNativeCharts: slides.reduce((a, s) => a + s.nativeCharts, 0),
      chartsWithWorkbook,
      totalNativeTables: slides.reduce((a, s) => a + s.nativeTables, 0),
      totalImages: slides.reduce((a, s) => a + s.images, 0),
      uniqueLayouts: layouts.size,
      uniqueMasters: masters.size,
      likelyFlattenedSlides: slides.filter((s) => s.likelyFlattened).length,
      titlePlaceholderSlides,
      wrapNonePct: totalBoxesForWrap > 0 ? Number(((wrapNoneBoxes / totalBoxesForWrap) * 100).toFixed(1)) : null,
      medianFontPt13in,
      embeddedFonts,
      generatorApplication,
      slides,
    };

    return {
      ...base,
      score: computeScore(base),
      pei: computePei(base),
      sensitivity: computeSensitivity(base),
      checks: buildChecks(base, locale),
    };
  }

  function normalizedAxes(base) {
    const n = base.slideCount;
    if (!n) {
      return {
        non_flat: 0, populated: 0, modular_tb: 0, vector_shapes: 0,
        native_tables: 0, native_charts: 0, masters: 0, title_placeholders: 0,
        text_reflow: 0, embedded_fonts: 0,
      };
    }
    const slidesWithContent = base.slides.filter(
      (s) => s.textBoxes > 0 || s.nativeTables > 0 || s.nativeCharts > 0
    ).length;
    return {
      non_flat: (n - base.likelyFlattenedSlides) / n,
      populated: slidesWithContent / n,
      modular_tb: Math.min(1, (base.totalTextBoxes / n) / 4),
      vector_shapes: Math.min(1, (base.nonTextShapes / n) / 4),
      native_tables: base.totalNativeTables > 0 ? 1 : 0,
      native_charts: base.chartsWithWorkbook > 0 ? 1 : (base.totalNativeCharts > 0 ? 0.5 : 0),
      masters: (base.uniqueMasters > 0 && base.uniqueLayouts > 0) ? 1 : (base.uniqueLayouts > 0 ? 0.6 : 0),
      title_placeholders: Math.min(1, (base.titlePlaceholderSlides || 0) / n),
      text_reflow: base.wrapNonePct !== null ? Math.max(0, 1 - (base.wrapNonePct / 100)) : 0,
      embedded_fonts: base.embeddedFonts.length >= 3 ? 1 : (base.embeddedFonts.length >= 1 ? 0.6 : 0),
    };
  }

  function scoreWeightedAxes(norm, weights) {
    const pts = {};
    for (const k of Object.keys(weights)) pts[k] = Math.round(weights[k] * norm[k]);
    const nonFlattening = pts.non_flat + pts.populated;
    const modularStructure = pts.modular_tb + pts.vector_shapes;
    const tablesAndCharts = pts.native_tables + pts.native_charts;
    const themeAndReflow = pts.masters + pts.title_placeholders + pts.text_reflow;
    const fontPortability = pts.embedded_fonts;
    const total = nonFlattening + modularStructure + tablesAndCharts + themeAndReflow + fontPortability;
    return {
      nonFlattening,
      modularStructure,
      tablesAndCharts,
      themeAndReflow,
      fontPortability,
      total,
      rubricVersion: OOXML_PEI_RUBRIC_VERSION,
    };
  }

  function computePei(base) {
    if (!base.slideCount) {
      return {
        nonFlattening: 0, modularStructure: 0, tablesAndCharts: 0,
        themeAndReflow: 0, fontPortability: 0, total: 0, rubricVersion: OOXML_PEI_RUBRIC_VERSION,
      };
    }
    return scoreWeightedAxes(normalizedAxes(base), SENSITIVITY_PRESETS.balanced_v2);
  }

  function computeSensitivity(base) {
    if (!base.slideCount) {
      return { balancedV2: 0, chartPriority: 0, minimalistSemantic: 0 };
    }
    const norm = normalizedAxes(base);
    return {
      balancedV2: scoreWeightedAxes(norm, SENSITIVITY_PRESETS.balanced_v2).total,
      chartPriority: scoreWeightedAxes(norm, SENSITIVITY_PRESETS.chart_priority).total,
      minimalistSemantic: scoreWeightedAxes(norm, SENSITIVITY_PRESETS.minimalist_semantic).total,
    };
  }

  return { analyzePptxBuffer, computePei, computeSensitivity, OOXML_PEI_RUBRIC_VERSION, SENSITIVITY_PRESETS };
});
