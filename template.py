import os

# folders and files of the project
folders = [
    "src",
    "src/components",
    "src/pipeline",
    "src/utils",
    "config",
    "data",
    "logs",
    "output/structured_data",
    "output/customer_emails",
    "output/case_summaries"
]

files = {
    # Package markers
    "src/__init__.py": "",
    "src/components/__init__.py": "",
    "src/pipeline/__init__.py": "",
    "src/utils/__init__.py": "",

    # Components
    "src/components/extraction.py": "",
    "src/components/email_writer.py": "",
    "src/components/summary.py": "",
    "src/components/reporting.py": "",

    # Pipeline
    "src/pipeline/pipeline.py": "",
    "src/pipeline/inference.py": "",

    # Utils
    "src/utils/config_loader.py": "",
    "src/utils/llm_loader.py": "",
    "src/utils/data_loader.py": "",
    "src/utils/helpers.py": "",
    "src/utils/logger.py": "",

    # Logs
    "logs/app.log": ""
}

# create folders
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# create files
for file_path, content in files.items():
    if not os.path.exists(file_path):
        with open(file_path, "w") as f:
            f.write(content)

print("Project structure created successfully")
