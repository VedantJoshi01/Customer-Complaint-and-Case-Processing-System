import json
from pathlib import Path
from dotenv import load_dotenv

# Project root = two folders above this file (src/utils/config_loader.py)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_config(path: str = "config/config.json") -> dict:
    # load the .env file and config.json
    load_dotenv(PROJECT_ROOT / ".env")

    config_path = PROJECT_ROOT / path
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found at: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    return cfg


def get_path(config: dict, key: str) -> Path:
    # absolute path of a folder/file written under config['paths']
    return PROJECT_ROOT / config["paths"][key]
