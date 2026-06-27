import logging
import sys
from pythonjsonlogger import jsonlogger
from app.config import settings


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """
    Standardizes output format to include key tracing fields like time, level, and message.
    """
    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)
        log_record['level'] = record.levelname
        log_record['logger'] = record.name
        if not log_record.get('timestamp'):
            # Standardize timestamp format
            log_record['timestamp'] = record.created


def setup_logging():
    """
    Configures application-wide logging.
    Uses structured JSON logs in production environments and clean,
    readable logs for local development.
    """
    log_level_str = settings.LOG_LEVEL.upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Clear existing handlers
    root_logger.handlers = []

    handler = logging.StreamHandler(sys.stdout)

    if settings.ENVIRONMENT.lower() == "development":
        # Human readable format for local dev
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] (%(name)s) : %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    else:
        # Structured JSON format for cloud/production logging (EFK/Datadog/CloudWatch)
        formatter = CustomJsonFormatter(
            "%(timestamp)s %(level)s %(logger)s %(message)s"
        )

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

    # Reduce log noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)

    logging.info(
        f"Logging initialized. Level: {log_level_str}, Env: {settings.ENVIRONMENT}"
    )
