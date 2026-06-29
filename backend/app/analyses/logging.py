import logging

LOGGER_NAME = "cuppy.analyses"


def get_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def log_analysis_event(event: str, **fields):
    logger = get_logger()
    structured = " ".join([f"{key}={value}" for key, value in fields.items()])
    logger.info("event=%s %s", event, structured)
