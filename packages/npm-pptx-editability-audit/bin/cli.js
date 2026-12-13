#!/usr/bin/env node
"use strict";

const { analyzePptxFile } = require("../index");

async function main() {
  const args = process.argv.slice(2);
  let locale = "en";
  let failBelow = null;
  const files = [];

  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--locale" && args[i + 1]) {
      locale = args[++i];
    } else if (args[i] === "--fail-below" && args[i + 1]) {
      failBelow = Number(args[++i]);
    } else if (!args[i].startsWith("-")) {
      files.push(args[i]);
    }
  }

  if (files.length === 0) {
    console.error("Usage: pptx-editability-audit <file.pptx> [...] [--locale en|de] [--fail-below N]");
    process.exit(1);
  }

  const results = [];
  let minScore = 100;
  for (const file of files) {
    const res = await analyzePptxFile(file, locale);
    minScore = Math.min(minScore, res.pei.total);
    results.push({ file, ...res });
  }
  console.log(JSON.stringify(results.length === 1 ? results[0] : results, null, 2));
  if (failBelow !== null && minScore < failBelow) {
    process.exit(2);
  }
}

main().catch((err) => {
  console.error("ERROR:", err.message || err);
  process.exit(1);
});
