import json
import logging
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import create_tv_show_app


class AppGeneratorTests(unittest.TestCase):
    """Exercise config validation and standalone HTML generation."""

    def test_load_config_returns_valid_source_and_display_settings(self):
        config = create_tv_show_app.load_config()

        self.assertEqual(config["apis"]["tvmaze_root"], "https://api.tvmaze.com")
        self.assertEqual(config["apis"]["wikidata_query"], "https://query.wikidata.org/sparql")
        self.assertEqual(config["ratings"], {"low_below": 6, "high_above": 7})

    def test_load_config_rejects_missing_required_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "create_tv_show_app.py"
            (Path(directory) / "config.json").write_text(
                json.dumps({"app": {}}),
                encoding="utf-8",
            )
            with patch.object(create_tv_show_app, "__file__", str(source_path)):
                with self.assertRaisesRegex(ValueError, "app.default_show"):
                    create_tv_show_app.load_config()

    def test_main_generates_standalone_html_with_config_and_error_semantics(self):
        source_directory = Path(create_tv_show_app.__file__).parent
        config_text = (source_directory / "config.json").read_text(encoding="utf-8")

        with tempfile.TemporaryDirectory() as directory:
            output_directory = Path(directory)
            (output_directory / "config.json").write_text(config_text, encoding="utf-8")
            source_path = output_directory / "create_tv_show_app.py"
            logger = logging.getLogger("test_app_generator")

            with patch.object(create_tv_show_app, "__file__", str(source_path)):
                with patch.object(create_tv_show_app, "configure_logging", return_value=logger):
                    create_tv_show_app.main()

            generated_path = output_directory / "A seat at the bar.html"
            self.assertTrue(generated_path.is_file())
            generated_html = generated_path.read_text(encoding="utf-8")

        self.assertIn('"default_show":"Cheers"', generated_html)
        self.assertNotIn("__APP_CONFIG_JSON__", generated_html)
        self.assertIn('aria-describedby="search-error"', generated_html)
        self.assertIn('id="search-error" class="field-error" role="alert"', generated_html)
        self.assertIn('input[aria-invalid="true"]', generated_html)
        self.assertIn("TVmaze audience rating", generated_html)
        self.assertIn(
            'document.title = `${show.name || "TV show"} | TV Show Finder`;',
            generated_html,
        )
        self.assertIn(
            "document.title = `Search: ${query} | TV Show Finder`;",
            generated_html,
        )
        self.assertIn("No unique Wikidata person match", generated_html)
        self.assertIn("Wikidata", generated_html)


if __name__ == "__main__":
    unittest.main()
