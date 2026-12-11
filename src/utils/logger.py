import logging
from src.utils.config_loader import PROJECT_ROOT


def setup_logger(log_file: str = "logs/app.log") -> logging.Logger:
    # logs go to the console and to logs/app.log
    logger = logging.getLogger("complaint_processor")

    # do not add the handlers twice
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    log_path = PROJECT_ROOT / log_file
    log_path.parent.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.propagate = False

    return logger
