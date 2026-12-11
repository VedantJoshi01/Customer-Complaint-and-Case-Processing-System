import pandas as pd
from pathlib import Path


# text formatting for the saved files
def format_email_text(email: dict) -> str:
    return f"Subject: {email['subject']}\n\n{email['body']}\n"


def format_summary_text(summary: dict, file_name: str) -> str:
    return (
        f"INTERNAL CASE SUMMARY - {file_name}\n"
        f"{'=' * 60}\n\n"
        f"Case Overview:\n{summary['case_overview']}\n\n"
        f"Key Issue:\n{summary['key_issue']}\n\n"
        f"Action Taken:\n{summary['action_taken']}\n\n"
        f"Current Status:\n{summary['current_status']}\n\n"
        f"Recommended Next Action:\n{summary['recommended_next_action']}\n"
    )


# final consolidated report
REPORT_COLUMNS = [
    "file_name", "processing_status", "customer_name", "email", "phone_number",
    "product_or_service", "complaint_category", "is_complaint", "escalation_required",
    "supporting_document_available", "case_status", "issue_description",
    "resolution_provided", "email_subject", "key_issue", "recommended_next_action",
    "structured_file", "email_file", "summary_file", "error"
]


def build_report_row(result: dict) -> dict:
    # one document -> one row of the final report
    row = {column: "" for column in REPORT_COLUMNS}
    row["file_name"] = result["file_name"]
    row["processing_status"] = result["status"]
    row["error"] = result.get("error", "")

    if result.get("structured"):
        for key, value in result["structured"].items():
            if key in row:
                row[key] = value

    if result.get("email"):
        row["email_subject"] = result["email"]["subject"]

    if result.get("summary"):
        row["key_issue"] = result["summary"]["key_issue"]
        row["recommended_next_action"] = result["summary"]["recommended_next_action"]

    row["structured_file"] = result.get("structured_file", "")
    row["email_file"] = result.get("email_file", "")
    row["summary_file"] = result.get("summary_file", "")

    return row


def build_report(results: list[dict]) -> pd.DataFrame:
    rows = [build_report_row(result) for result in results]
    return pd.DataFrame(rows, columns=REPORT_COLUMNS)


def save_report(df: pd.DataFrame, file_path: Path) -> None:
    df.to_csv(file_path, index=False, encoding="utf-8-sig")
