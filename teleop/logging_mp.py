import logging
import sys

# Expose level constants for compatibility
DEBUG = logging.DEBUG
INFO = logging.INFO
WARNING = logging.WARNING
ERROR = logging.ERROR
CRITICAL = logging.CRITICAL


_DEFAULT_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def basic_config(level: int = INFO) -> None:
    """Light wrapper to configure root logging once.

    Matches expected API from existing code that called logging_mp.basic_config(...).
    """
    if not logging.getLogger().handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(_DEFAULT_FORMAT))
        logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(level)


def get_logger(name: str, level: int | None = None) -> logging.Logger:
    """Return a module logger, adding a stream handler if none is present.

    Parameters
    - name: logger name
    - level: optional log level to set for this logger
    """
    logger = logging.getLogger(name)
    if level is not None:
        logger.setLevel(level)
    # Ensure at least one handler exists (inherit root handler if configured)
    if not logger.handlers and not logging.getLogger().handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(_DEFAULT_FORMAT))
        logger.addHandler(handler)
    return logger


