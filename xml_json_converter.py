"""Convert XML trees into a documented JSON object representation."""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def _element_value(element: ET.Element):
    attributes = {f"@{name}": value for name, value in element.attrib.items()}
    children: dict[str, object] = {}
    for child in element:
        value = _element_value(child)
        if child.tag in children:
            if not isinstance(children[child.tag], list):
                children[child.tag] = [children[child.tag]]
            children[child.tag].append(value)
        else:
            children[child.tag] = value
    text = "".join(part for part in (element.text, *(child.tail for child in element)) if part is not None)
    if not attributes and not children:
        return text if text else None
    result = dict(attributes)
    if text:
        result["#text"] = text
    result.update(children)
    return result


def convert(text: str | bytes) -> dict[str, object]:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"invalid XML: {exc}") from exc
    try:
        return {root.tag: _element_value(root)}
    except RecursionError as exc:
        raise ValueError("XML nesting exceeds the supported depth") from exc


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Convert an XML document into JSON.")
    parser.add_argument("file", help="XML file path, or - to read standard input")
    args = parser.parse_args(argv)
    try:
        source = sys.stdin.buffer.read() if args.file == "-" and hasattr(sys.stdin, "buffer") else (
            sys.stdin.read() if args.file == "-" else Path(args.file).read_bytes()
        )
        result = convert(source)
    except (OSError, UnicodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
