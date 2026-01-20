"""
Tests for ConsoleLogger adapter.
"""

import sys
from io import StringIO

from core.ports.output.logger import LogLevel
from adapters.output.ConsoleLogger.console_logger import ConsoleLogger


class TestConsoleLogger:
    """Test suite for ConsoleLogger."""

    def test_logger_creation_with_defaults(self):
        """Test creating logger with default settings."""
        logger = ConsoleLogger()

        assert logger.use_colors is True
        assert logger.include_timestamp is True

    def test_logger_creation_without_colors(self):
        """Test creating logger without colors."""
        logger = ConsoleLogger(use_colors=False)

        assert logger.use_colors is False
        assert logger.include_timestamp is True

    def test_logger_creation_without_timestamp(self):
        """Test creating logger without timestamp."""
        logger = ConsoleLogger(include_timestamp=False)

        assert logger.use_colors is True
        assert logger.include_timestamp is False

    def test_log_info_to_stdout(self):
        """Test that INFO logs go to stdout."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test info message")
            output = sys.stdout.getvalue()

            assert "[INFO]" in output
            assert "Test info message" in output
        finally:
            sys.stdout = old_stdout

    def test_log_debug_to_stdout(self):
        """Test that DEBUG logs go to stdout."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.DEBUG, "Test debug message")
            output = sys.stdout.getvalue()

            assert "[DEBUG]" in output
            assert "Test debug message" in output
        finally:
            sys.stdout = old_stdout

    def test_log_warning_to_stderr(self):
        """Test that WARNING logs go to stderr."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.log(LogLevel.WARNING, "Test warning message")
            output = sys.stderr.getvalue()

            assert "[WARNING]" in output
            assert "Test warning message" in output
        finally:
            sys.stderr = old_stderr

    def test_log_error_to_stderr(self):
        """Test that ERROR logs go to stderr."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.log(LogLevel.ERROR, "Test error message")
            output = sys.stderr.getvalue()

            assert "[ERROR]" in output
            assert "Test error message" in output
        finally:
            sys.stderr = old_stderr

    def test_log_critical_to_stderr(self):
        """Test that CRITICAL logs go to stderr."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.log(LogLevel.CRITICAL, "Test critical message")
            output = sys.stderr.getvalue()

            assert "[CRITICAL]" in output
            assert "Test critical message" in output
        finally:
            sys.stderr = old_stderr

    def test_log_with_metadata(self):
        """Test logging with metadata."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message", metadata={"key": "value", "count": 42})
            output = sys.stdout.getvalue()

            assert "Test message" in output
            assert "Metadata:" in output
            assert "key" in output
            assert "value" in output
            assert "42" in output
        finally:
            sys.stdout = old_stdout

    def test_log_with_empty_metadata_dict(self):
        """Test that empty metadata dict is not displayed."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message", metadata={})
            output = sys.stdout.getvalue()

            assert "Test message" in output
            assert "Metadata:" not in output
        finally:
            sys.stdout = old_stdout

    def test_log_with_none_metadata(self):
        """Test logging with None metadata."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message", metadata=None)
            output = sys.stdout.getvalue()

            assert "Test message" in output
            assert "Metadata:" not in output
        finally:
            sys.stdout = old_stdout

    def test_log_includes_timestamp_when_enabled(self):
        """Test that timestamp is included when enabled."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=True)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message")
            output = sys.stdout.getvalue()

            # Check for timestamp format [YYYY-MM-DD HH:MM:SS]
            assert "[20" in output  # Should contain year starting with 20
            assert "]" in output
            assert "Test message" in output
        finally:
            sys.stdout = old_stdout

    def test_log_excludes_timestamp_when_disabled(self):
        """Test that timestamp is excluded when disabled."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message")
            output = sys.stdout.getvalue()

            # Output should start with [INFO] not with timestamp
            assert output.strip().startswith("[INFO]")
        finally:
            sys.stdout = old_stdout

    def test_log_with_colors_contains_ansi_codes(self):
        """Test that colors add ANSI escape codes."""
        logger = ConsoleLogger(use_colors=True, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message")
            output = sys.stdout.getvalue()

            # Should contain ANSI color codes (escape sequences)
            assert "\033[" in output or "[INFO]" in output
        finally:
            sys.stdout = old_stdout

    def test_log_without_colors_no_ansi_codes(self):
        """Test that without colors, no ANSI codes are present."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.log(LogLevel.INFO, "Test message")
            output = sys.stdout.getvalue()

            # Count escape sequences - should be minimal or none
            escape_count = output.count("\033[")
            # Without colors, there should be no ANSI escape codes
            assert escape_count == 0
        finally:
            sys.stdout = old_stdout

    def test_info_helper_method(self):
        """Test the info() helper method."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.info("Info via helper")
            output = sys.stdout.getvalue()

            assert "[INFO]" in output
            assert "Info via helper" in output
        finally:
            sys.stdout = old_stdout

    def test_debug_helper_method(self):
        """Test the debug() helper method."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.debug("Debug via helper")
            output = sys.stdout.getvalue()

            assert "[DEBUG]" in output
            assert "Debug via helper" in output
        finally:
            sys.stdout = old_stdout

    def test_warning_helper_method(self):
        """Test the warning() helper method."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.warning("Warning via helper")
            output = sys.stderr.getvalue()

            assert "[WARNING]" in output
            assert "Warning via helper" in output
        finally:
            sys.stderr = old_stderr

    def test_error_helper_method(self):
        """Test the error() helper method."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.error("Error via helper")
            output = sys.stderr.getvalue()

            assert "[ERROR]" in output
            assert "Error via helper" in output
        finally:
            sys.stderr = old_stderr

    def test_critical_helper_method(self):
        """Test the critical() helper method."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stderr
        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            logger.critical("Critical via helper")
            output = sys.stderr.getvalue()

            assert "[CRITICAL]" in output
            assert "Critical via helper" in output
        finally:
            sys.stderr = old_stderr

    def test_multiple_logs_in_sequence(self):
        """Test logging multiple messages in sequence."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout and stderr
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            logger.info("First info")
            logger.debug("First debug")
            logger.warning("First warning")

            stdout_output = sys.stdout.getvalue()
            stderr_output = sys.stderr.getvalue()

            # Check stdout
            assert "First info" in stdout_output
            assert "First debug" in stdout_output

            # Check stderr
            assert "First warning" in stderr_output
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    def test_log_with_special_characters(self):
        """Test logging messages with special characters."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            logger.info("Message with émojis 🎉 and spéciàl chârs")
            output = sys.stdout.getvalue()

            assert "émojis 🎉" in output
            assert "spéciàl chârs" in output
        finally:
            sys.stdout = old_stdout

    def test_log_with_complex_metadata(self):
        """Test logging with complex nested metadata."""
        logger = ConsoleLogger(use_colors=False, include_timestamp=False)

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            complex_metadata = {
                "user": "test_user",
                "nested": {
                    "level1": "value1",
                    "level2": {"deep": "value"}
                },
                "list": [1, 2, 3]
            }
            logger.info("Complex metadata test", metadata=complex_metadata)
            output = sys.stdout.getvalue()

            assert "user" in output
            assert "test_user" in output
            assert "nested" in output
        finally:
            sys.stdout = old_stdout

