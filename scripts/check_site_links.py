#!/usr/bin/env python3
"""Check local href and src references in a static HTML site."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import stat
import sys
from typing import Sequence, TextIO
from urllib.parse import unquote, urlsplit


@dataclass(frozen=True, order=True)
class Reference:
    source: str
    line: int
    attribute: str
    value: str
    source_path: Path


@dataclass(frozen=True, order=True)
class Diagnostic:
    source: str
    line: int
    message: str


class PageParser(HTMLParser):
    """Collect link-like attributes and element IDs from one HTML page."""

    def __init__(self, source_path: Path, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source_path = source_path
        self.source = source
        self.ids: set[str] = set()
        self.references: list[Reference] = []

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        self._collect(attrs)

    def handle_startendtag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        self._collect(attrs)

    def _collect(self, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        for name, value in attrs:
            if name == "id" and value is not None:
                self.ids.add(value)
            elif name in {"href", "src"} and value is not None:
                self.references.append(
                    Reference(self.source, line, name, value, self.source_path)
                )


class SiteLinkChecker:
    def __init__(self, site_root: Path, real_root: Path | None = None) -> None:
        self.site_root = site_root.absolute()
        self.real_root = real_root or self.site_root.resolve()
        self.pages: dict[Path, PageParser] = {}
        self.diagnostics: list[Diagnostic] = []

    def check(self) -> tuple[int, list[Diagnostic]]:
        self.pages = {}
        self.diagnostics = []
        html_paths = sorted(
            (
                path
                for path in self.site_root.rglob("*")
                if path.suffix.lower() in {".html", ".htm"}
            ),
            key=lambda path: path.as_posix(),
        )
        for path in html_paths:
            self._load_page(path)

        references = sorted(
            (reference for page in self.pages.values() for reference in page.references)
        )
        for reference in references:
            self._check_reference(reference)

        self.diagnostics.sort()
        return len(self.pages), list(self.diagnostics)

    def _display_path(self, path: Path) -> str:
        try:
            return path.relative_to(self.site_root).as_posix()
        except ValueError:
            return path.as_posix()

    def _contained_path(self, path: Path) -> Path | None:
        resolved = path.resolve(strict=False)
        try:
            resolved.relative_to(self.real_root)
        except ValueError:
            return None
        return resolved

    def _load_page(self, path: Path) -> PageParser | None:
        display = self._display_path(path)
        try:
            resolved = self._contained_path(path)
        except (ValueError, OSError, RuntimeError):
            self.diagnostics.append(
                Diagnostic(display, 1, "cannot resolve HTML source")
            )
            return None
        if resolved is None:
            self.diagnostics.append(
                Diagnostic(display, 1, "HTML source escapes the site root")
            )
            return None
        if resolved in self.pages:
            return self.pages[resolved]
        try:
            text = resolved.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            self.diagnostics.append(
                Diagnostic(display, 1, f"cannot read HTML source: {error}")
            )
            return None

        parser = PageParser(resolved, display)
        try:
            parser.feed(text)
            parser.close()
        except Exception as error:  # HTMLParser can surface malformed entity data.
            self.diagnostics.append(
                Diagnostic(display, parser.getpos()[0], f"cannot parse HTML: {error}")
            )
            return None
        self.pages[resolved] = parser
        return parser

    def _check_reference(self, reference: Reference) -> None:
        value = reference.value.strip()
        if not value:
            return

        try:
            parsed = urlsplit(value)
        except ValueError as error:
            self._broken(reference, f"invalid URL: {error}")
            return

        scheme = parsed.scheme.lower()
        if scheme and scheme != "file":
            return
        if parsed.netloc:
            if scheme == "file":
                self._broken(reference, "file URL escapes the site root")
            return

        decoded_path = unquote(parsed.path)
        fragment = unquote(parsed.fragment)
        if not decoded_path and not fragment:
            return

        if decoded_path:
            if scheme == "file":
                file_path = Path(decoded_path)
                candidate = (
                    file_path
                    if file_path.is_absolute()
                    else reference.source_path.parent / file_path
                )
            elif decoded_path.startswith("/"):
                candidate = self.site_root / decoded_path.lstrip("/")
            else:
                candidate = reference.source_path.parent / decoded_path
        else:
            candidate = reference.source_path

        try:
            resolved = self._contained_path(candidate)
        except (ValueError, OSError, RuntimeError):
            self._broken(reference, "invalid local path")
            return
        if resolved is None:
            self._broken(reference, "reference escapes the site root")
            return

        try:
            resolved_stat = resolved.stat()
        except FileNotFoundError:
            resolved_stat = None
        except (ValueError, OSError, RuntimeError):
            self._broken(reference, "invalid local path")
            return

        if decoded_path.endswith("/") or (
            resolved_stat is not None and stat.S_ISDIR(resolved_stat.st_mode)
        ):
            resolved = resolved / "index.html"
            try:
                contained_index = self._contained_path(resolved)
            except (ValueError, OSError, RuntimeError):
                self._broken(reference, "invalid local path")
                return
            if contained_index is None:
                self._broken(reference, "reference escapes the site root")
                return
            resolved = contained_index
            try:
                resolved_stat = resolved.stat()
            except FileNotFoundError:
                resolved_stat = None
            except (ValueError, OSError, RuntimeError):
                self._broken(reference, "invalid local path")
                return

        if resolved_stat is None or not stat.S_ISREG(resolved_stat.st_mode):
            self._broken(reference, "missing local target")
            return

        if fragment and resolved.suffix.lower() in {".html", ".htm"}:
            page = self._load_page(resolved)
            if page is not None and fragment not in page.ids:
                self._broken(reference, f"missing fragment id {fragment!r}")

    def _broken(self, reference: Reference, reason: str) -> None:
        self.diagnostics.append(
            Diagnostic(
                reference.source,
                reference.line,
                f"{reference.attribute}={reference.value!r}: {reason}",
            )
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Check local href/src file targets and HTML fragment IDs in recursively "
            "discovered HTML files."
        ),
        epilog=(
            "This static check does not evaluate dynamic JavaScript, CSS url() values, "
            "srcset candidates, redirects, or remote resources."
        ),
    )
    parser.add_argument(
        "site_root",
        nargs="?",
        default="site",
        help="site directory to scan (default: ./site, relative to the current directory)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="write one JSON result object instead of text diagnostics and a summary",
    )
    return parser


def _write_json_result(
    stdout: TextIO, checked_files: int, diagnostics: Sequence[Diagnostic]
) -> None:
    result = {
        "schemaVersion": 1,
        "checkedFiles": checked_files,
        "errorCount": len(diagnostics),
        "diagnostics": [
            {
                "source": diagnostic.source,
                "line": diagnostic.line,
                "message": diagnostic.message,
            }
            for diagnostic in diagnostics
        ],
    }
    print(json.dumps(result), file=stdout)


def run(argv: Sequence[str] | None = None, *, stdout: TextIO | None = None) -> int:
    if stdout is None:
        stdout = sys.stdout
    args = build_parser().parse_args(argv)
    root = Path(args.site_root)
    try:
        root_stat = root.stat()
        real_root = root.resolve()
    except (ValueError, OSError, RuntimeError):
        root_stat = None
        real_root = None
    if (
        root_stat is None
        or not stat.S_ISDIR(root_stat.st_mode)
        or real_root is None
    ):
        if args.json:
            _write_json_result(
                stdout,
                0,
                [Diagnostic(args.site_root, 0, "invalid site root")],
            )
            return 2
        print(f"error: invalid site root: {root}", file=stdout)
        print("Checked 0 HTML files; found 1 error.", file=stdout)
        return 2

    page_count, diagnostics = SiteLinkChecker(root, real_root).check()
    if args.json:
        _write_json_result(stdout, page_count, diagnostics)
        return 1 if diagnostics else 0
    for diagnostic in diagnostics:
        print(
            f"{diagnostic.source}:{diagnostic.line}: error: {diagnostic.message}",
            file=stdout,
        )
    noun = "error" if len(diagnostics) == 1 else "errors"
    print(
        f"Checked {page_count} HTML files; found {len(diagnostics)} {noun}.",
        file=stdout,
    )
    return 1 if diagnostics else 0


if __name__ == "__main__":
    raise SystemExit(run())
