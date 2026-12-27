import unittest

from xml_json_converter import convert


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

    def test_malformed_xml_rejected(self):
        with self.assertRaises(ValueError):
            convert("<x><y></x>")

    def test_multiple_roots_rejected(self):
        with self.assertRaises(ValueError):
            convert("<x/><y/>")


if __name__ == "__main__":
    unittest.main()
