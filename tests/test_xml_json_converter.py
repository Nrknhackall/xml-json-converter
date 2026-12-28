import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from xml_json_converter import convert

ROOT = Path(__file__).resolve().parents[1]


class XmlJsonTests(unittest.TestCase):
    def test_simple_text(self):
        self.assertEqual(convert("<note>Hello</note>"), {"note": "Hello"})

    def test_attributes_use_at_prefix(self):
        self.assertEqual(convert('<item id="7" />'), {"item": {"@id": "7"}})

    def test_nested_elements(self):
        self.assertEqual(convert("<root><child>value</child></root>"), {"root": {"child": "value"}})

    def test_repeated_elements_become_lists(self):
        self.assertEqual(convert("<root><item>a</item><item>b</item></root>"), {"root": {"item": ["a", "b"]}})

    def test_empty_element_is_null(self):
        self.assertEqual(convert("<root><empty /></root>"), {"root": {"empty": None}})

    def test_mixed_text_is_preserved(self):
        self.assertEqual(convert("<p>before<b>bold</b>after</p>"), {"p": {"#text": "beforeafter", "b": "bold"}})

    def test_text_whitespace_is_preserved(self):
        self.assertEqual(convert("<x>  value  </x>"), {"x": "  value  "})

    def test_mixed_text_whitespace_is_preserved(self):
        self.assertEqual(convert("<p> before <b>bold</b> after </p>"), {"p": {"#text": " before  after ", "b": "bold"}})

    def test_attribute_and_text(self):
        self.assertEqual(convert('<x lang="en">Hi</x>'), {"x": {"@lang": "en", "#text": "Hi"}})

    def test_namespace_expanded_tag_preserved(self):
        self.assertEqual(convert('<x xmlns="urn:test"><y>ok</y></x>'), {"{urn:test}x": {"{urn:test}y": "ok"}})

    def test_whitespace_only_text_is_preserved(self):
        self.assertEqual(convert("<x>  </x>"), {"x": "  "})

    def test_unicode_text(self):
        self.assertEqual(convert("<x>日本語</x>"), {"x": "日本語"})

    def test_utf16_xml_encoding_declaration_is_supported(self):
        text = '<?xml version="1.0" encoding="UTF-16"?><root><item>ok</item></root>'
        encoded = text.encode("utf-16")
        expected = {"root": {"item": "ok"}}
        self.assertEqual(convert(encoded), expected)

        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "encoded.xml"
            path.write_bytes(encoded)
            result = subprocess.run(
                [sys.executable, str(ROOT / "xml_json_converter.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), expected)

        result = subprocess.run(
            [sys.executable, str(ROOT / "xml_json_converter.py"), "-"],
            input=encoded, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        self.assertEqual(json.loads(result.stdout.decode("utf-8")), expected)

    def test_malformed_xml_rejected(self):
        with self.assertRaises(ValueError):
            convert("<x><y></x>")

    def test_multiple_roots_rejected(self):
        with self.assertRaises(ValueError):
            convert("<x/><y/>")

    def test_deep_xml_returns_input_error_without_traceback(self):
        text = "<x>" * 1500 + "PRIVATE-TEXT" + "</x>" * 1500
        with self.assertRaisesRegex(ValueError, "nesting exceeds the supported depth"):
            convert(text)

        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "deep.xml"
            path.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "xml_json_converter.py"), str(path)],
                capture_output=True, text=True, errors="replace"
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("nesting exceeds the supported depth", json.loads(result.stdout)["error"])
            self.assertNotIn("Traceback", result.stdout + result.stderr)
            self.assertNotIn("PRIVATE-TEXT", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
