import logging
import tempfile
import unittest
from pathlib import Path

from tv_show_logging import configure_logging, dependency_operation, log_test_result


class LoggingLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.log_path = Path(self.temp_dir.name) / "test.log"
        self.logger = configure_logging(
            log_file=self.log_path,
            logger_name="tv_show_logging_tests",
            console_level=logging.CRITICAL + 1,
        )

    def tearDown(self):
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            if getattr(handler, "_tv_show_logging_handler", False):
                root_logger.removeHandler(handler)
                handler.close()
        self.temp_dir.cleanup()

    def read_log(self):
        for handler in logging.getLogger().handlers:
            if getattr(handler, "_tv_show_logging_handler", False):
                handler.flush()
        return self.log_path.read_text(encoding="utf-8")

    def test_records_all_levels_including_propagated_dependency_logs(self):
        self.logger.debug("debug detail")
        self.logger.info("information")
        self.logger.error("recoverable error")
        self.logger.critical("critical failure")
        logging.getLogger("sample_dependency.client").debug("dependency debug")

        contents = self.read_log()
        for message in (
            "DEBUG",
            "INFO",
            "ERROR",
            "CRITICAL",
            "dependency debug",
        ):
            with self.subTest(message=message):
                self.assertIn(message, contents)

    def test_logs_test_results_and_dependency_failures(self):
        log_test_result(self.logger, "config exists", True)
        log_test_result(self.logger, "config parses", False, "invalid JSON")

        with self.assertRaisesRegex(ValueError, "request timed out"):
            with dependency_operation(
                self.logger,
                "sample_dependency",
                "request data",
            ):
                raise ValueError("request timed out")

        with self.assertRaisesRegex(RuntimeError, "service unavailable"):
            with dependency_operation(
                self.logger,
                "sample_dependency",
                "fetch data",
                critical=True,
            ):
                raise RuntimeError("service unavailable")

        contents = self.read_log()
        self.assertIn("Test PASS: config exists", contents)
        self.assertIn("Test FAIL: config parses - invalid JSON", contents)
        self.assertIn("ERROR", contents)
        self.assertIn("request data", contents)
        self.assertIn("CRITICAL", contents)
        self.assertIn("fetch data", contents)
        self.assertIn("RuntimeError: service unavailable", contents)


if __name__ == "__main__":
    unittest.main()
