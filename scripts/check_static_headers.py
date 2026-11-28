#!/usr/bin/env python3
"""Reject static HTML that pretends unsupported HTTP response headers are active."""

from __future__ import annotations

import html.parser
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# HTTP response headers that browsers ignore when specified via <meta http-equiv>.
# CSP directives themselves remain validated centrally in scripts/check_site.py.
UNSUPPORTED_HTTP_EQUIV_HEADERS = (
    "permissions-policy",
    "feature-policy",
    "x-frame-options",
    "strict-transport-security",
    "x-content-type-options",
    "referrer-policy",
    "cross-origin-opener-policy",
    "cross-origin-embedder-policy",
    "cross-origin-resource-policy",
)
UNSUPPORTED_HTTP_EQUIV_SET = frozenset(UNSUPPORTED_HTTP_EQUIV_HEADERS)


class MetaParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.unsupported_headers: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "meta":
            return
        values = {name.lower(): value or "" for name, value in attrs}
        http_equiv = values.get("http-equiv", "").strip().lower()
        if http_equiv in UNSUPPORTED_HTTP_EQUIV_SET and http_equiv not in self.unsupported_headers:
            self.unsupported_headers.append(http_equiv)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def main() -> int:
    failures: list[tuple[str, list[str]]] = []
    for path in sorted(ROOT.rglob("*.html")):
        parser = MetaParser()
        parser.feed(path.read_text(encoding="utf-8"))
        if parser.unsupported_headers:
            failures.append((path.relative_to(ROOT).as_posix(), parser.unsupported_headers))

    if failures:
        for path_text, headers in failures:
            print(
                f"ERROR: {path_text}: unsupported <meta http-equiv> header(s): "
                + ", ".join(headers)
            )
        return 1

    print("Static response-header policy check: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
