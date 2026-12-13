"""Publish both the Hugging Face Dataset and Gradio Space cleanly via huggingface_hub."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]

SPACE_README_TEMPLATE = """---
title: PowerPoint (.pptx) Editability Checker & Benchmark
emoji: 📊
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: mit
short_description: Inspect .pptx editability & explore the 2026 AI export benchmark
---

# PowerPoint (`.pptx`) Editability Checker & 2026 AI Benchmark

Upload any `.pptx` file (or inspect real exports from Slaide, Claude, ChatGPT, Manus, Canva, and Microsoft 365 Copilot) to check live text boxes, non-text shapes, slide masters, native tables, embedded chart workbooks, and flattened-image slides.

- **Dataset:** https://huggingface.co/datasets/{owner}/{dataset_name}
- **Open-Source Repo & CLI:** https://github.com/Lugier/pptx-editability-benchmark
- **Online Tool & Benchmark:** https://www.slaide.de/editable-powerpoint-export-benchmark
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload Dataset & Space to Hugging Face Hub.")
    parser.add_argument("--owner", required=True, help="HF username or org (e.g. slaide)")
    parser.add_argument("--dataset-name", default="ai-presentation-export-benchmark-2026")
    parser.add_argument("--space-name", default="pptx-editability-checker")
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args()

    token = os.environ.get("HF_TOKEN")
    api = HfApi(token=token) if token else HfApi()
    who = api.whoami()
    print(f"Authenticated on Hugging Face as: {who.get('name')}")

    dataset_id = f"{args.owner}/{args.dataset_name}"
    space_id = f"{args.owner}/{args.space_name}"

    api.create_repo(repo_id=dataset_id, repo_type="dataset", private=args.private, exist_ok=True)
    api.upload_folder(
        repo_id=dataset_id,
        repo_type="dataset",
        folder_path=str(ROOT / "dataset"),
        commit_message="Upload 2026 editable PPTX benchmark dataset & sanitized fixtures",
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

        # Copy analyzer package + dataset files into staged Space bundle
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
            commit_message="Deploy PowerPoint (.pptx) Editability Checker Space",
        )

    print(f"Space live: https://huggingface.co/spaces/{space_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
