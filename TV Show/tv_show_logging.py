"""Reusable logging helpers for the TV Show project and its tests."""

import logging
from contextlib import contextmanager
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Iterator, Optional, Union


DEFAULT_LOG_FILE = Path(__file__).with_name("logs") / "tv_show.log"
MAX_LOG_BYTES = 1_000_000
LOG_BACKUP_COUNT = 3
_HANDLER_MARKER = "_tv_show_logging_handler"


def configure_logging(
    log_file: Optional[Union[str, Path]] = None,
    logger_name: str = "tv_show",
    console_level: int = logging.INFO,
) -> logging.Logger:
    """Capture DEBUG+ logs to a rotating file and INFO+ logs to the console."""
    root_logger = logging.getLogger()
    for handler in root_logger.handlers[:]:
        if getattr(handler, _HANDLER_MARKER, False):
            root_logger.removeHandler(handler)
            handler.close()

    root_logger.setLevel(logging.DEBUG)
    log_path = Path(log_file) if log_file is not None else DEFAULT_LOG_FILE
    log_path.parent.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=MAX_LOG_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    setattr(file_handler, _HANDLER_MARKER, True)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    setattr(console_handler, _HANDLER_MARKER, True)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    logger = logging.getLogger(logger_name)
    logger.setLevel(logging.DEBUG)
    return logger


def log_test_result(
    logger: logging.Logger,
    test_name: str,
    passed: bool,
    details: Optional[str] = None,
) -> None:
    """Record a test outcome as INFO on success or ERROR on failure."""
    status = "PASS" if passed else "FAIL"
    message = "Test %s: %s"
    arguments = [status, test_name]
    if details:
        message += " - %s"
        arguments.append(details)
    logger.log(logging.INFO if passed else logging.ERROR, message, *arguments)


@contextmanager
def dependency_operation(
    logger: logging.Logger,
    dependency: str,
    operation: str,
    critical: bool = False,
) -> Iterator[None]:
    """Log dependency operation start, success, or failure, then re-raise errors."""
    logger.debug("Starting %s operation: %s", dependency, operation)
    try:
        yield
    except Exception as error:
        level = logging.CRITICAL if critical else logging.ERROR
        logger.log(
            level,
            "%s operation failed: %s",
            dependency,
            operation,
            exc_info=(type(error), error, error.__traceback__),
        )
        raise
    else:
        logger.info("Completed %s operation: %s", dependency, operation)
