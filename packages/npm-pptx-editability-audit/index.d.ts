export type Locale = "en" | "de";

export interface PeiBreakdown {
  nonFlattening: number;
  modularStructure: number;
  tablesAndCharts: number;
  themeAndReflow: number;
  fontPortability: number;
  total: number;
  rubricVersion: string;
}

export interface SensitivityScores {
  balancedV2: number;
  chartPriority: number;
  minimalistSemantic: number;
}

export interface SlideEditability {
  number: number;
  path: string;
  words: number;
  textBoxes: number;
  shapes: number;
  nativeCharts: number;
  nativeTables: number;
  images: number;
  hasAnimation: boolean;
  layout: string | null;
  master: string | null;
  likelyFlattened: boolean;
}

export interface PptxEditabilityReport {
  slideCount: number;
  totalWords: number;
  totalTextBoxes: number;
  totalShapes: number;
  nonTextShapes: number;
  totalNativeCharts: number;
  chartsWithWorkbook: number;
  totalNativeTables: number;
  totalImages: number;
  uniqueLayouts: number;
  uniqueMasters: number;
  likelyFlattenedSlides: number;
  titlePlaceholderSlides: number;
  wrapNonePct: number | null;
  medianFontPt13in: number | null;
  embeddedFonts: string[];
  generatorApplication: string;
  slides: SlideEditability[];
  score: number;
  pei: PeiBreakdown;
  sensitivity: SensitivityScores;
}

export function analyzePptxFile(filePath: string, locale?: Locale): Promise<PptxEditabilityReport>;
export function analyzePptxBytes(buffer: Uint8Array | ArrayBuffer, locale?: Locale): Promise<PptxEditabilityReport>;
export const OOXML_PEI_RUBRIC_VERSION: string;
