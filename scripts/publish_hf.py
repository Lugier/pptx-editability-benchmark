"""Publish Org Card, Dataset, Static Checker Space, and Collection cleanly to Hugging Face Hub."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import tempfile

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upload Org Card, Dataset, Static Space & Collection to Hugging Face Hub."
    )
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
            delete_patterns=["index.html"],
            commit_message="Render full Best AI Presentation Makers (2026) Markdown Org Card",
        )
        print(f"Org Card live: https://huggingface.co/{args.owner}")

    api.create_repo(repo_id=dataset_id, repo_type="dataset", private=args.private, exist_ok=True)
    api.upload_folder(
        repo_id=dataset_id,
        repo_type="dataset",
        folder_path=str(ROOT / "dataset"),
        delete_patterns=["data/results.json"],
        commit_message="Publish v0.2 Parquet splits (default + slides) and fix HF Dataset Viewer",
    )
    print(f"Dataset live: https://huggingface.co/datasets/{dataset_id}")

    api.create_repo(
        repo_id=space_id,
        repo_type="space",
        space_sdk="static",
        private=args.private,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for src_dir in (ROOT / "hf" / "static-checker-space",):
            for src_file in src_dir.rglob("*"):
                if src_file.is_file():
                    rel = src_file.relative_to(src_dir)
                    dst_file = stage / rel
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    dst_file.write_bytes(src_file.read_bytes())

        for sub in ("data", "fixtures"):
            for src_file in (ROOT / "dataset" / sub).rglob("*"):
                if src_file.is_file():
                    rel = src_file.relative_to(ROOT)
                    dst_file = stage / rel
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    dst_file.write_bytes(src_file.read_bytes())

        raw_json = ROOT / "dataset" / "raw" / "results.json"
        if raw_json.exists():
            space_json = stage / "dataset" / "data" / "results.json"
            space_json.parent.mkdir(parents=True, exist_ok=True)
            space_json.write_bytes(raw_json.read_bytes())

        (stage / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
        api.upload_folder(
            repo_id=space_id,
            repo_type="space",
            folder_path=str(stage),
            commit_message="Deploy OOXML-PEI v0.2 Checker & Sensitivity Benchmark Space",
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
        print(f"Collection step warning: {exc}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
