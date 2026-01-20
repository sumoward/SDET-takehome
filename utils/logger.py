"""
Custom logger configuration for test execution.
Provides structured logging with timestamps and different log levels.
"""
import logging
from datetime import datetime
from pathlib import Path


class TestLogger:
    """
    Custom logger for test execution with file and console handlers.
    """

    def __init__(self, name: str = "DSR_Tests", log_dir: str = "reports"):
        """
        Initialize logger with specified name and log directory.

        Args:
            name: Logger name (typically test module name).
            log_dir: Directory to store log files.
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers()

    def _setup_handlers(self):
        """Setup console and file handlers with formatters."""
        # Console handler - INFO level and above
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)

        # File handler - DEBUG level and above
        log_file = self.log_dir / f"test_execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s [%(levelname)s] [%(name)s:%(funcName)s:%(lineno)d] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)

        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)

    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)

    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)

    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)

    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)

    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)

    def step(self, message: str):
        """Log test step with special formatting."""
        self.logger.info(f"STEP: {message}")

    def test_start(self, test_name: str):
        """Log test start."""
        separator = "=" * 80
        self.logger.info(f"\n{separator}")
        self.logger.info(f"TEST STARTED: {test_name}")
        self.logger.info(separator)

    def test_end(self, test_name: str, status: str = "PASSED") -> None:
        """
        Log test end with status.

        Args:
            test_name: Name of the test.
            status: Test status (PASSED, FAILED, SKIPPED).
        """
        separator = "=" * 80
        self.logger.info(separator)
        self.logger.info(f"TEST {status}: {test_name}")
        self.logger.info(f"{separator}\n")

    def api_request(self, method: str, url: str, **kwargs) -> None:
        """
        Log API request details.

        Args:
            method: HTTP method (GET, POST, etc.).
            url: Request URL.
            **kwargs: Additional request parameters.
        """
        self.logger.debug(f"API Request: {method} {url}")
        if kwargs:
            self.logger.debug(f"Request params: {kwargs}")

    def api_response(self, status_code: int, response_body: str | None = None) -> None:
        """
        Log API response details.

        Args:
            status_code: HTTP status code.
            response_body: Response body (optional).
        """
        self.logger.debug(f"API Response: Status {status_code}")
        if response_body:
            self.logger.debug(f"Response body: {response_body[:500]}")  # Truncate long responses


def get_logger(name: str | None = None, log_dir: str = "reports") -> TestLogger:
    """
    Get or create a logger instance.

    Args:
        name: Logger name. If None, uses calling module name.
        log_dir: Directory for log files.

    Returns:
        TestLogger instance.
    """
    if name is None:
        import inspect
        frame = inspect.currentframe().f_back
        name = frame.f_globals.get('__name__', 'TestLogger')

    return TestLogger(name, log_dir)
