# Customer Complaint and Case Processing System

This project reads customer complaint documents (.txt, .pdf, .docx) from the `data/` folder, including its sub-folders, and runs three LLM tasks on each of them:

1. Structured extraction of the case details (validated with a Pydantic schema)
2. A professional response email for the customer
3. An internal case summary for the management

All the results are saved in the `output/` folder and combined into one `final_report.csv`. A simple Chainlit page (`app.py`) is also given to run the same workflow from a browser, either on the whole `data/` folder or on single uploaded files.

---

## 1. Project structure

```text
main_capstone_project/
├── main.py                      # runs the whole data/ folder (and sub-folders) from the terminal
├── app.py                       # Chainlit UI (single file)
├── template.py                  # creates the folder structure
├── requirements.txt
├── .env                         # API keys
├── config/
│   └── config.json              # provider, model, paths, execution mode, company name
├── data/                        # input documents (sample files), sub-folders are allowed
├── uploads/                     # files attached in the Chainlit UI and their results (uploads/output/)
├── output/
│   ├── structured_data/         # one JSON file per document
│   ├── customer_emails/         # one email per complaint
│   ├── case_summaries/          # one internal summary per document
│   └── final_report.csv         # consolidated report
├── logs/
│   └── app.log
└── src/
    ├── components/
    │   ├── extraction.py        # task 1: schema, prompt and chain
    │   ├── email_writer.py      # task 2: schema, prompt and chain
    │   ├── summary.py           # task 3: schema, prompt and chain
    │   └── reporting.py         # text formatting and final CSV report
    ├── pipeline/
    │   ├── pipeline.py          # workflow for one document and for the batch
    │   └── inference.py         # run_full_pipeline(), used by main.py and app.py
    └── utils/
        ├── config_loader.py     # reads .env and config.json
        ├── llm_loader.py        # OpenAI / Gemini model
        ├── data_loader.py       # finds the files and reads txt, pdf and docx
        ├── helpers.py           # saving json/text and creating output folders
        └── logger.py            # logging to console and logs/app.log
```

---

## 2. Architecture

```text
data/**/*.txt, *.pdf, *.docx
          |
          v
   Ingestion: find files, extract and clean the text
          |
          v
   Task 1: Structured Extraction  ->  ComplaintInfo (Pydantic)
          |
          +---------------------------+     RunnableParallel
          v                           v
   Task 2: Customer Email      Task 3: Case Summary
   (only if is_complaint=Yes)
          |                           |
          +-------------+-------------+
                        v
        Save JSON / email / summary files
                        |
                        v
              output/final_report.csv
```

The workflow is split into three separate chains, each with its own prompt and its own Pydantic schema. Task 1 runs first because the other two tasks use its extracted data. Task 2 and Task 3 do not depend on each other, so they run in parallel using `RunnableParallel`. If `execution_mode` in `config/config.json` is changed to `sequential`, they run one after the other.

The documents of the batch are processed one by one. If one document fails (empty file, corrupt pdf, LLM error), the error is logged, the row is marked as `failed` in the final report, and the remaining documents continue. Files with an unsupported extension are listed in the report as `skipped`.

---

## 3. Approach

- **Structured output:** every chain uses `llm.with_structured_output(<Pydantic model>)`, so the result is a validated object and not raw text. Yes/No fields, the category and the status are `Literal` types. The extraction schema also has two validators: missing values such as `N/A`, `None` or `Not given` are all saved as `Not provided`, and a case with status `Escalated` is always marked as `escalation_required = Yes`. The extracted data is passed to the email and summary chains as JSON.
- **Prompts:** the prompts tell the model to use only the information present in the document, to write `Not provided` for missing values, and not to make up amounts, dates, ticket numbers or promises. The email chain gets both the extracted data and the original document. This reduces wrong content but the generated text should still be read before it is sent to a customer.
- **Complaint check:** if the extraction marks `is_complaint` as `No` (for example a thank-you note), the customer email is not generated but the internal summary is.
- **Error handling:** unsupported file types are skipped and shown in the report, temporary Office files (`~$...`) and hidden files are ignored, text files that are not utf-8 are read as latin-1, empty or corrupt files are reported as failed, and a missing API key or empty data folder stops `main.py` with a clear message. API errors are retried by the model client, and each chain is tried once more if the output does not match the schema.
- **Re-runs:** the old output files of a document are deleted before it is processed again, so a document that fails or is no longer a complaint does not keep an old email or summary.
- **Folders and output names:** files inside sub-folders of `data/` are processed too. The sub-folder and the file extension are part of the output name (for example `complaint_001_pdf.json`, `2024_complaint_001_pdf.json` for `data/2024/complaint_001.pdf`), so files with the same name do not overwrite each other. The report shows the path relative to `data/`.
- **Provider:** `llm.provider` in `config/config.json` can be `openai` or `gemini`.
- **Logging:** each step is written to the console and to `logs/app.log`.

---

## 4. Setup

1. Create and activate a virtual environment (Python 3.11 or above)

```powershell
python -m venv capstone_env
capstone_env\Scripts\activate
```

2. Install the libraries

```powershell
pip install -r requirements.txt
```

`requirements.txt` keeps `opentelemetry-*` below 1.39 because Chainlit imports `traceloop`, which fails with the newer versions (`cannot import name 'LogExporter'`).

3. Create a `.env` file in this folder with the API keys

```text
OPENAI_API_KEY=your_key
GEMINI_API_KEY=your_key
```

4. Select the provider and model in `config/config.json`.

5. Keep the documents in `data/`, directly or inside sub-folders. Five sample documents are already included.

---

## 5. How to run

Terminal, processes every supported file of `data/` and its sub-folders

```powershell
python main.py
```

Chainlit UI

```powershell
chainlit run app.py
```

Open http://localhost:8000. The chat can be used in two ways:

- **Whole folder:** type `run` and press Enter. Every supported file in `data/` and its sub-folders is processed, the same as `python main.py`, and the results are saved in `output/`.
- **Single files:** attach one or more .txt/.pdf/.docx files with the clip icon (or drag and drop them into the chat) and press Enter. The sample documents of the `data/` folder can be used for this. The attached files are saved in `uploads/`, only those files are processed, and their results are written to `uploads/output/`, so the results in `output/` are not overwritten.

In both cases the extracted data, the email and the summary of every document appear in the chat as soon as they are ready.

---

## 6. Sample input

The `data/` folder has 5 documents (3 pdf, 1 txt, 1 docx):

| File | Scenario |
|---|---|
| complaint_001.pdf | Damaged blender, replacement already sent, photos and invoice attached |
| complaint_002.pdf | Charged twice for a membership, no resolution yet, escalated, no phone number |
| complaint_003.txt | Delayed delivery written like an email, courier contacted |
| complaint_004.docx | Positive feedback, not a complaint |
| complaint_005.pdf | Laptop shutting down repeatedly, escalated to the senior technical team |

## 7. Sample output

Running `python main.py` creates the following files in `output/`:

- `structured_data/`: 5 JSON files
- `customer_emails/`: 4 emails, there is no email for `complaint_004` because it is not a complaint
- `case_summaries/`: 5 summaries
- `final_report.csv`: one row per document with the extracted fields, the email subject, the key issue, the recommended next action, the output file names and the error message if any

Structured data of `complaint_002.pdf` is saved as below

```json
{
    "customer_name": "Priya Nair",
    "email": "priya.nair@example.com",
    "phone_number": "Not provided",
    "product_or_service": "BrightCart Prime Membership (annual plan)",
    "complaint_category": "Billing",
    "issue_description": "...",
    "resolution_provided": "...",
    "is_complaint": "Yes",
    "escalation_required": "Yes",
    "supporting_document_available": "No",
    "case_status": "Escalated"
}
```

The exact wording of the emails and summaries can change a little between runs because they are generated by the LLM. The files already present in `output/` are from one run on the sample data.
