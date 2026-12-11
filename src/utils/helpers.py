import json
from pathlib import Path


def ensure_output_dirs(output_dir: Path) -> dict:
    # create the output sub-folders and return their paths
    folders = {
        "structured": output_dir / "structured_data",
        "emails": output_dir / "customer_emails",
        "summaries": output_dir / "case_summaries"
    }
    for folder in folders.values():
        folder.mkdir(parents=True, exist_ok=True)
    return folders


def save_json(data: dict, file_path: Path) -> None:
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def save_text(text: str, file_path: Path) -> None:
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text)
