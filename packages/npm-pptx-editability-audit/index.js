"use strict";

const fs = require("fs");
const path = require("path");

function _loadJSZip(customJSZip) {
  if (customJSZip) return customJSZip;
  try {
    return require("jszip");
  } catch {
    const repoFallback = path.resolve(__dirname, "../../hf/static-checker-space/vendor/jszip.min.js");
    if (fs.existsSync(repoFallback)) return require(repoFallback);
    throw new Error("JSZip dependency not found. Run npm install.");
  }
}

function _loadAnalyzer() {
  const localCopy = path.join(__dirname, "lib", "ooxml-analyzer.js");
  if (fs.existsSync(localCopy)) return require(localCopy);
  return require(path.resolve(__dirname, "../../hf/static-checker-space/ooxml-analyzer.js"));
}

const analyzer = _loadAnalyzer();

async function analyzePptxFile(filePath, locale = "en", customJSZip) {
  const buf = await fs.promises.readFile(filePath);
  return analyzer.analyzePptxBuffer(buf, _loadJSZip(customJSZip), locale);
}

async function analyzePptxBytes(buffer, locale = "en", customJSZip) {
  return analyzer.analyzePptxBuffer(buffer, _loadJSZip(customJSZip), locale);
}

module.exports = {
  analyzePptxFile,
  analyzePptxBytes,
  analyzePptxBuffer: analyzer.analyzePptxBuffer,
  computePei: analyzer.computePei,
  computeSensitivity: analyzer.computeSensitivity,
  OOXML_PEI_RUBRIC_VERSION: analyzer.OOXML_PEI_RUBRIC_VERSION,
  SENSITIVITY_PRESETS: analyzer.SENSITIVITY_PRESETS,
};
