import sys
from src.pipeline.inference import run_full_pipeline


def main():
    try:
        report_df = run_full_pipeline()
    except Exception as e:
        # setup problems (no documents, missing API key, bad config) stop the run with a clear message
        print(f"Pipeline could not start: {e}")
        sys.exit(1)

    print("\n===== FINAL REPORT =====")
    print(report_df[["file_name", "processing_status", "complaint_category", "case_status", "escalation_required"]].to_string(index=False))

    failed = (report_df["processing_status"] == "failed").sum()
    if failed:
        print(f"\n{failed} document(s) failed, see the 'error' column of output/final_report.csv and logs/app.log")
    print("\nPipeline executed. Check the output/ folder.")


if __name__ == '__main__':
    main()
