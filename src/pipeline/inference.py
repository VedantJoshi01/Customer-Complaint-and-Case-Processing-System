import pandas as pd
from pathlib import Path
from typing import Optional

from src.utils.config_loader import load_config, get_path
from src.utils.llm_loader import load_llm
from src.utils.data_loader import discover_files
from src.utils.helpers import ensure_output_dirs
from src.utils.logger import setup_logger

from src.components.reporting import build_report, save_report
from src.pipeline.pipeline import build_chains, run_batch


def run_full_pipeline(files: Optional[list[Path]] = None, progress_callback=None, output_key: str = "output_dir") -> pd.DataFrame:
    # used by main.py and app.py, if no files are given the whole data/ folder is processed
    # output_key picks the output folder from config['paths'] (the UI uses its own folder)
    config = load_config()
    logger = setup_logger(config["paths"]["log_file"])

    output_dir = get_path(config, output_key)
    folders = ensure_output_dirs(output_dir)

    data_dir = get_path(config, "data_dir")
    skipped = []
    if files is None:
        files, skipped = discover_files(data_dir, config["ingestion"]["supported_extensions"])
        for path in skipped:
            logger.warning(f"Skipping unsupported file: {path.relative_to(data_dir).as_posix()}")

    if not files:
        raise FileNotFoundError("No supported documents (.txt / .pdf / .docx) found to process")

    logger.info(f"Starting batch of {len(files)} document(s) | mode={config['workflow']['execution_mode']}")

    llm = load_llm(config)
    chains = build_chains(llm, config)

    results = run_batch(files, chains, config, folders, progress_callback, data_dir)

    # unsupported files are also listed in the report so nothing in data/ goes missing silently
    skipped_results = [
        {"file_name": path.relative_to(data_dir).as_posix(), "status": "skipped", "error": f"Unsupported file type: {path.suffix or 'none'}"}
        for path in skipped
    ]
    report_df = build_report(results + skipped_results)
    save_report(report_df, output_dir / "final_report.csv")

    success = (report_df["processing_status"] == "success").sum()
    logger.info(f"Batch finished: {success}/{len(files)} succeeded, {len(skipped)} skipped | report saved to {config['paths'][output_key]}/final_report.csv")

    return report_df
