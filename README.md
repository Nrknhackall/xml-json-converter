# XML to JSON Converter

Convert one XML document into a JSON object using a predictable tree mapping. Element names, including ElementTree expanded namespace names, become object keys. Attributes use an `@` prefix, repeated sibling elements become arrays, and mixed text is stored under `#text`.

## Requirements

- Python 3.11 or later
- Uses the standard-library XML parser
- No network access

## Usage

```powershell
py xml_json_converter.py document.xml
Get-Content document.xml -Raw | py xml_json_converter.py -
```

Text-only leaves become strings with their whitespace preserved, empty leaves become JSON `null`, and attribute-only elements become objects. For mixed content, text before and after child elements is concatenated under `#text` without trimming; original interleaving order is not represented. File and standard-input XML is passed to the XML parser as bytes so its BOM or encoding declaration can select the encoding. Malformed XML, nesting deeper than the converter can process, and unreadable files return exit code `2`.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
