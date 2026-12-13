# pptx-editability-audit (npm)

JavaScript/Node.js port of the DOM-free OOXML `.pptx` editability analyzer (`OOXML-PEI v0.2`) matching the Python CLI and Hugging Face browser inspector bit-for-bit.

## Usage

```bash
npm install pptx-editability-audit
npx pptx-editability-audit deck.pptx --fail-below 65
```

```js
const { analyzePptxFile } = require("pptx-editability-audit");

const report = await analyzePptxFile("./deck.pptx", "en");
console.log(report.pei, report.sensitivity);
```

Full benchmark dataset & methodology: [Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark)
