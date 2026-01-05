"""Logging configuration."""

import logging
import sys

_configured = False


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Get a configured logger instance."""
    global _configured

    logger = logging.getLogger(name)

    if not _configured:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        )
        logging.root.addHandler(handler)
        logging.root.setLevel(level)
        _configured = True

    logger.setLevel(level)
    return logger
