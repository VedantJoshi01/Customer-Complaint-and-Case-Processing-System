import shutil
from pathlib import Path
import chainlit as cl

from src.utils.config_loader import load_config, get_path
from src.pipeline.inference import run_full_pipeline


WELCOME_TEXT = (
    "## Customer Complaint and Case Processing System\n\n"
    "For every document, three AI tasks are run:\n"
    "1. Structured extraction (name, category, status, escalation, etc.)\n"
    "2. Customer response email\n"
    "3. Internal case summary\n\n"
    "**How to use**\n"
    "- **Whole folder:** type `run` to process every .txt, .pdf and .docx file in the `data/` folder, "
    "including the files inside its sub-folders. Results are saved in `output/`.\n"
    "- **Single files:** attach one or more documents using the clip icon, or drag and drop them here, "
    "then press Enter. Only those files are processed and the results are saved in `uploads/output/`.\n\n"
    "Sample documents are available in the `data/` folder."
)


def show_result(result: dict) -> str:
    # build the chat message for one processed document
    if result["status"] != "success":
        return f"### {result['file_name']}\nFailed: `{result['error']}`"

    data = result["structured"]
    message = (
        f"### {result['file_name']}\n"
        f"**Customer:** {data['customer_name']} | **Email:** {data['email']} | **Phone:** {data['phone_number']}\n\n"
        f"**Category:** {data['complaint_category']} | **Complaint:** {data['is_complaint']} | "
        f"**Escalation:** {data['escalation_required']} | **Proof available:** {data['supporting_document_available']} | "
        f"**Status:** {data['case_status']}\n\n"
        f"**Issue:** {data['issue_description']}\n\n"
        f"**Resolution:** {data['resolution_provided']}\n\n"
    )

    if result["email"]:
        message += f"**Customer Email**\n\n*Subject: {result['email']['subject']}*\n\n{result['email']['body']}\n\n"
    else:
        message += "**Customer Email:** not generated (the document is not a complaint)\n\n"

    summary = result["summary"]
    message += (
        f"**Internal Case Summary**\n"
        f"- **Overview:** {summary['case_overview']}\n"
        f"- **Key issue:** {summary['key_issue']}\n"
        f"- **Action taken:** {summary['action_taken']}\n"
        f"- **Current status:** {summary['current_status']}\n"
        f"- **Next action:** {summary['recommended_next_action']}\n"
    )
    return message


def save_uploaded_files(elements, config: dict) -> tuple[list, list]:
    # copy the attached files into uploads/, returns (saved files, rejected file names)
    upload_dir = get_path(config, "upload_dir")
    upload_dir.mkdir(exist_ok=True)
    allowed = config["ingestion"]["supported_extensions"]

    saved, rejected = [], []
    for element in elements:
        file_name = Path(element.name).name  # drops any folder part of the name
        if Path(file_name).suffix.lower() not in allowed:
            rejected.append(file_name)
            continue
        target = upload_dir / file_name
        shutil.copy(element.path, target)
        saved.append(target)
    return saved, rejected


def send_result_to_chat(result: dict) -> None:
    # called by the pipeline (in a worker thread) after every document
    cl.run_sync(cl.Message(content=show_result(result)).send())


@cl.on_chat_start
async def start():
    await cl.Message(content=WELCOME_TEXT).send()


@cl.on_message
async def main(message: cl.Message):
    try:
        config = load_config()

        if message.elements:
            # single file execution: only the attached files
            files, rejected = save_uploaded_files(message.elements, config)
            if rejected:
                await cl.Message(content=f"Ignored (only .txt, .pdf and .docx are supported): {', '.join(rejected)}").send()
            if not files:
                return
            output_key = "ui_output_dir"
            await cl.Message(content=f"Processing {len(files)} document(s). Results will appear one by one.").send()

        elif message.content.strip().lower() == "run":
            # folder execution: every supported file in data/ and its sub-folders
            files = None
            output_key = "output_dir"
            await cl.Message(content="Processing every document in the `data/` folder and its sub-folders. Results will appear one by one.").send()

        else:
            await cl.Message(content="Type `run` to process the `data/` folder, or attach one or more documents and press Enter.").send()
            return

        report_df = await cl.make_async(run_full_pipeline)(files, send_result_to_chat, output_key)

    except Exception as e:
        await cl.Message(content=f"Pipeline failed: `{e}`").send()
        return

    success = int((report_df["processing_status"] == "success").sum())
    skipped = report_df.loc[report_df["processing_status"] == "skipped", "file_name"].tolist()
    processed = len(report_df) - len(skipped)

    summary = f"Done: {success}/{processed} document(s) processed."
    if skipped:
        summary += f" Skipped (unsupported type): {', '.join(skipped)}."
    summary += f" The consolidated report is saved at `{config['paths'][output_key]}/final_report.csv`"
    await cl.Message(content=summary).send()
