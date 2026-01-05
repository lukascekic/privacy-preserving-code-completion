"""Tests for utility functions."""

import logging

from src.utils import get_logger


class TestGetLogger:
    """Tests for get_logger function."""

    def test_returns_logger_instance(self) -> None:
        """get_logger returns a Logger instance."""
        logger = get_logger("test_module")
        assert isinstance(logger, logging.Logger)

    def test_logger_has_correct_name(self) -> None:
        """Logger has the requested name."""
        logger = get_logger("my_custom_name")
        assert logger.name == "my_custom_name"

    def test_custom_log_level(self) -> None:
        """Logger respects custom log level."""
        logger = get_logger("test_level", level=logging.DEBUG)
        assert logger.level == logging.DEBUG

    def test_default_log_level(self) -> None:
        """Logger uses INFO as default level."""
        logger = get_logger("test_default")
        assert logger.level == logging.INFO

    def test_same_name_returns_same_logger(self) -> None:
        """Getting logger with same name returns the same instance."""
        logger1 = get_logger("same_name")
        logger2 = get_logger("same_name")
        assert logger1 is logger2
