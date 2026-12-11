import json
import logging
from pathlib import Path
from tqdm import tqdm
from langchain_core.runnables import RunnableParallel

from src.components.extraction import get_extraction_chain
from src.components.email_writer import get_email_chain
from src.components.summary import get_summary_chain
from src.components.reporting import format_email_text, format_summary_text

from src.utils.data_loader import load_document
from src.utils.helpers import save_json, save_text

logger = logging.getLogger("complaint_processor")


def build_chains(llm, config: dict) -> dict:
    # one chain for each AI task
    # with_retry -> one more try if the model output does not match the schema
    return {
        "extraction": get_extraction_chain(llm).with_retry(stop_after_attempt=2),
        "email": get_email_chain(llm, config).with_retry(stop_after_attempt=2),
        "summary": get_summary_chain(llm).with_retry(stop_after_attempt=2)
    }


# Step 1: document -> structured extraction
def run_extraction(document_text: str, chains: dict) -> dict:
    extracted = chains["extraction"].invoke({"document_text": document_text})
    return extracted.model_dump()


# Step 2 and 3: extracted data -> email + case summary
def run_generation(document_text: str, extracted: dict, chains: dict, execution_mode: str) -> dict:
    # email and summary only need the document + extracted data, not each other,
    # so they can run in parallel or one after the other (set in config.json)
    # the email is written only if the document is a complaint
    if execution_mode not in ("parallel", "sequential"):
        raise ValueError(f"execution_mode must be 'parallel' or 'sequential', got '{execution_mode}'")

    inputs = {
        "document_text": document_text,
        "extracted_data": json.dumps(extracted, indent=2)
    }

    tasks = {"summary": chains["summary"]}
    if extracted["is_complaint"] == "Yes":
        tasks["email"] = chains["email"]
    else:
        logger.info("Not a complaint -> customer email skipped")

    if execution_mode == "parallel":
        outputs = RunnableParallel(**tasks).invoke(inputs)
    else:
        outputs = {name: chain.invoke(inputs) for name, chain in tasks.items()}

    return {
        "email": outputs["email"].model_dump() if "email" in outputs else None,
        "summary": outputs["summary"].model_dump()
    }


def remove_old_outputs(stem: str, folders: dict) -> None:
    # delete the outputs of an earlier run, so a failed or changed document
    # does not leave an old email/summary behind in the output folder
    for path in (folders["structured"] / f"{stem}.json",
                 folders["emails"] / f"{stem}.txt",
                 folders["summaries"] / f"{stem}.txt"):
        path.unlink(missing_ok=True)


def get_file_label(file_path: Path, data_dir: Path) -> tuple[str, str]:
    # label shown in the report and the name used for the output files
    # files inside data/ keep their sub-folder in the label, e.g. 2024/complaint_001.pdf
    try:
        label = file_path.relative_to(data_dir).as_posix()
    except (ValueError, TypeError):
        # uploaded files (outside data/) and calls without a data folder use the plain file name
        label = file_path.name

    # sub-folder and extension are kept in the output name so files with the same name
    # (complaint_001.pdf / complaint_001.txt / 2024/complaint_001.pdf) do not overwrite each other
    stem = label.rsplit(".", 1)[0].replace("/", "_")
    stem = f"{stem}_{file_path.suffix[1:].lower()}"
    return label, stem


# process one document end to end
def process_document(file_path: Path, chains: dict, config: dict, folders: dict, data_dir: Path = None) -> dict:
    label, stem = get_file_label(file_path, data_dir)
    result = {"file_name": label, "status": "failed", "error": ""}

    remove_old_outputs(stem, folders)

    try:
        # Ingestion
        text = load_document(file_path, config["ingestion"]["max_characters"])
        logger.info(f"[{label}] text extracted ({len(text)} characters)")

        # Task 1
        extracted = run_extraction(text, chains)
        logger.info(f"[{label}] extraction done | status={extracted['case_status']}")

        # Task 2 + Task 3
        generated = run_generation(text, extracted, chains, config["workflow"]["execution_mode"])
        logger.info(f"[{label}] email + summary done")

        # Save outputs
        save_json(extracted, folders["structured"] / f"{stem}.json")
        result["structured_file"] = f"structured_data/{stem}.json"

        if generated["email"]:
            save_text(format_email_text(generated["email"]), folders["emails"] / f"{stem}.txt")
            result["email_file"] = f"customer_emails/{stem}.txt"

        save_text(format_summary_text(generated["summary"], label), folders["summaries"] / f"{stem}.txt")
        result["summary_file"] = f"case_summaries/{stem}.txt"

        result.update({"status": "success", "structured": extracted, **generated})

    except Exception as e:
        # one bad file should never stop the whole batch
        logger.error(f"[{label}] FAILED: {e}")
        result["error"] = str(e)

    return result


# process the whole batch
def run_batch(files: list[Path], chains: dict, config: dict, folders: dict, progress_callback=None, data_dir: Path = None) -> list[dict]:
    results = []
    for file_path in tqdm(files, desc="Processing documents"):
        result = process_document(file_path, chains, config, folders, data_dir)
        results.append(result)
        if progress_callback:
            try:
                progress_callback(result)
            except Exception as e:
                logger.error(f"progress callback failed: {e}")
    return results
