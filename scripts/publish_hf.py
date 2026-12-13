"""Publish Org Card, Dataset, Gradio Space, and Collection cleanly to Hugging Face Hub."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]

SPACE_README_TEMPLATE = """---
title: Best AI Presentation Maker PPTX Checker & Benchmark (2026)
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: mit
short_description: Check if any AI .pptx export has editable text, shapes, masters & charts
---

# Best AI Presentation Makers (2026): PowerPoint (`.pptx`) Editability Checker & Benchmark

Inspect any `.pptx` export (or compare untouched `Mobility 2035` decks from **Slaide**, **Claude**, **Manus**, **ChatGPT**, **Canva**, and **Microsoft 365 Copilot**) directly at the OOXML layer:

- Detects **editable `<p:sp>` text boxes vs rasterized picture-only slides**
- Counts **non-text vector shapes**, **slide masters/layouts**, and **native tables**
- Distinguishes **native `.xlsx` workbook-backed charts** vs XML charts vs vector shapes
- Reports **`wrap="none"` reflow risk**, word-weighted median font sizes, and embedded fonts

Links:
- **Dataset:** https://huggingface.co/datasets/{owner}/{dataset_name}
- **Organization Hub:** https://huggingface.co/{owner}
- **Full Benchmark Portal:** https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/
- **Open-Source CLI (MIT):** https://github.com/Lugier/pptx-editability-benchmark
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload Org Card, Dataset, Space & Collection to Hugging Face Hub.")
    parser.add_argument("--owner", default="best-ai-presentation-makers", help="HF org or username")
    parser.add_argument("--dataset-name", default="ai-presentation-makers-editable-pptx-benchmark-2026")
    parser.add_argument("--space-name", default="best-ai-presentation-maker-pptx-checker")
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--skip-org-card", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN")
    api = HfApi(token=token) if token else HfApi()
    who = api.whoami()
    print(f"Authenticated on Hugging Face as: {who.get('name')}")

    dataset_id = f"{args.owner}/{args.dataset_name}"
    space_id = f"{args.owner}/{args.space_name}"
    org_card_id = f"{args.owner}/README"

    if not args.skip_org_card:
        api.create_repo(
            repo_id=org_card_id,
            repo_type="space",
            space_sdk="static",
            private=args.private,
            exist_ok=True,
        )
        api.upload_folder(
            repo_id=org_card_id,
            repo_type="space",
            folder_path=str(ROOT / "hf" / "org-card"),
            commit_message="Publish Best AI Presentation Makers (2026) benchmark org card",
        )
        print(f"Org Card live: https://huggingface.co/{args.owner} (repo: https://huggingface.co/spaces/{org_card_id})")

    api.create_repo(repo_id=dataset_id, repo_type="dataset", private=args.private, exist_ok=True)
    api.upload_folder(
        repo_id=dataset_id,
        repo_type="dataset",
        folder_path=str(ROOT / "dataset"),
        commit_message="Publish 2026 Best AI Presentation Makers editable PPTX benchmark dataset",
    )
    print(f"Dataset live: https://huggingface.co/datasets/{dataset_id}")

    api.create_repo(
        repo_id=space_id,
        repo_type="space",
        space_sdk="gradio",
        private=args.private,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for item in ("app.py", "requirements.txt", "LICENSE"):
            (stage / item).write_bytes((ROOT / item).read_bytes())

        (stage / "README.md").write_text(
            SPACE_README_TEMPLATE.format(owner=args.owner, dataset_name=args.dataset_name),
            encoding="utf-8",
        )

        for sub in ("src", "dataset"):
            for src_file in (ROOT / sub).rglob("*"):
                if src_file.is_file() and "__pycache__" not in src_file.parts:
                    rel = src_file.relative_to(ROOT)
                    dst_file = stage / rel
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    dst_file.write_bytes(src_file.read_bytes())

        api.upload_folder(
            repo_id=space_id,
            repo_type="space",
            folder_path=str(stage),
            commit_message="Deploy Best AI Presentation Makers PPTX Editability Checker Space",
        )
    print(f"Space live: https://huggingface.co/spaces/{space_id}")

    try:
        col = api.create_collection(
            title="Best AI Presentation Makers & Editable PPTX Benchmark (2026)",
            namespace=args.owner,
            description=(
                "Open OOXML benchmark dataset and interactive PowerPoint (.pptx) editability checker "
                "comparing AI presentation tools in 2026."
            ),
            private=args.private,
            exists_ok=True,
        )
        for item_id, item_type in ((space_id, "space"), (dataset_id, "dataset")):
            api.add_collection_item(
                collection_slug=col.slug,
                item_id=item_id,
                item_type=item_type,
                exists_ok=True,
            )
        print(f"Collection live: https://huggingface.co/collections/{col.slug}")
    except Exception as exc:
        print(f"Collection step skipped/warning: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
