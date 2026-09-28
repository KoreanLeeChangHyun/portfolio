from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import check_site_links


class SiteLinkCheckerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name) / "site"
        self.root.mkdir()

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def write(self, relative_path: str, content: str = "content") -> Path:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def run_checker(self, *, json_output: bool = False) -> tuple[int, str]:
        output = io.StringIO()
        arguments = [str(self.root)]
        if json_output:
            arguments.append("--json")
        exit_code = check_site_links.run(arguments, stdout=output)
        return exit_code, output.getvalue()

    def run_cli(
        self,
        *arguments: str,
        cwd: Path | None = None,
        timeout: float | None = None,
    ) -> subprocess.CompletedProcess[str]:
        script = Path(check_site_links.__file__).resolve()
        return subprocess.run(
            [sys.executable, str(script), *arguments],
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    def write_ordering_fixture(
        self, directory: str, creation_order: tuple[str, ...]
    ) -> tuple[Path, list[dict[str, object]]]:
        fixture_root = self.root / directory
        pages = {
            "a.html": (
                "<p>Alpha</p>\n"
                '<a href="missing-a.html">Missing</a>\n'
                "<p>More</p>\n"
                '<img src="missing-a.png">'
            ),
            "nested/m.html": (
                "<h1>Nested</h1>\n"
                "<p>More</p>\n"
                '<a href="../missing-m.html">Missing</a>'
            ),
            "z.html": '<img src="missing-z.png">',
        }
        for relative_path in creation_order:
            path = fixture_root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(pages[relative_path], encoding="utf-8")

        return fixture_root, [
            {
                "source": "a.html",
                "line": 2,
                "message": "href='missing-a.html': missing local target",
            },
            {
                "source": "a.html",
                "line": 4,
                "message": "src='missing-a.png': missing local target",
            },
            {
                "source": "nested/m.html",
                "line": 3,
                "message": "href='../missing-m.html': missing local target",
            },
            {
                "source": "z.html",
                "line": 1,
                "message": "src='missing-z.png': missing local target",
            },
        ]

    def test_repeated_check_does_not_duplicate_diagnostics(self) -> None:
        self.write("index.html", '<a href="missing.html">Missing</a>')
        checker = check_site_links.SiteLinkChecker(self.root)

        first_count, first_diagnostics = checker.check()
        second_count, second_diagnostics = checker.check()

        self.assertEqual(1, first_count)
        self.assertEqual(first_count, second_count)
        self.assertEqual(1, len(first_diagnostics))
        self.assertEqual(first_diagnostics, second_diagnostics)

    def test_repeated_check_sees_fixed_reference(self) -> None:
        self.write("index.html", '<a href="about.html">About</a>')
        checker = check_site_links.SiteLinkChecker(self.root)

        _, first_diagnostics = checker.check()
        self.write("about.html", "<h1>About</h1>")
        second_count, second_diagnostics = checker.check()

        self.assertEqual(1, len(first_diagnostics))
        self.assertEqual(2, second_count)
        self.assertEqual([], second_diagnostics)

    def test_repeated_check_refreshes_changed_and_removed_pages(self) -> None:
        self.write("index.html", '<a href="about.html#team">Team</a>')
        about = self.write("about.html", '<main id="team"></main>')
        checker = check_site_links.SiteLinkChecker(self.root)

        first_count, first_diagnostics = checker.check()
        self.write("about.html", '<main id="company"></main>')
        second_count, second_diagnostics = checker.check()
        about.unlink()
        third_count, third_diagnostics = checker.check()

        self.assertEqual((2, []), (first_count, first_diagnostics))
        self.assertEqual(2, second_count)
        self.assertEqual(1, len(second_diagnostics))
        self.assertIn("missing fragment id 'team'", second_diagnostics[0].message)
        self.assertEqual(1, third_count)
        self.assertEqual(1, len(third_diagnostics))
        self.assertIn("missing local target", third_diagnostics[0].message)

    def test_repeated_check_preserves_previous_result_snapshot(self) -> None:
        self.write("index.html", '<a href="missing.html">Missing</a>')
        checker = check_site_links.SiteLinkChecker(self.root)

        _, first_diagnostics = checker.check()
        first_snapshot = list(first_diagnostics)
        self.write("missing.html", "<h1>Found</h1>")
        _, second_diagnostics = checker.check()

        self.assertEqual(first_snapshot, first_diagnostics)
        self.assertEqual(1, len(first_diagnostics))
        self.assertEqual([], second_diagnostics)

    def test_json_valid_site(self) -> None:
        self.write("index.html", '<a href="about.html">About</a>')
        self.write("about.html", "<h1>About</h1>")

        exit_code, output = self.run_checker(json_output=True)

        self.assertEqual(0, exit_code)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 2,
                "errorCount": 0,
                "diagnostics": [],
            },
            json.loads(output),
        )

    def test_json_broken_link_preserves_diagnostic_order(self) -> None:
        self.write(
            "index.html",
            '<img src="second.png">\n<a href="first.html">First</a>',
        )

        exit_code, output = self.run_checker(json_output=True)

        self.assertEqual(1, exit_code)
        result = json.loads(output)
        self.assertEqual(1, result["checkedFiles"])
        self.assertEqual(2, result["errorCount"])
        self.assertEqual(
            [
                {
                    "source": "index.html",
                    "line": 1,
                    "message": "src='second.png': missing local target",
                },
                {
                    "source": "index.html",
                    "line": 2,
                    "message": "href='first.html': missing local target",
                },
            ],
            result["diagnostics"],
        )

    def test_json_invalid_root(self) -> None:
        supplied_root = str(self.root / "not-there")
        output = io.StringIO()

        exit_code = check_site_links.run(
            [supplied_root, "--json"], stdout=output
        )

        self.assertEqual(2, exit_code)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 0,
                "errorCount": 1,
                "diagnostics": [
                    {
                        "source": supplied_root,
                        "line": 0,
                        "message": "invalid site root",
                    }
                ],
            },
            json.loads(output.getvalue()),
        )

    def test_default_output_remains_text(self) -> None:
        self.write("index.html", '<img src="missing.png">')

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertEqual(
            "index.html:1: error: src='missing.png': missing local target\n"
            "Checked 1 HTML files; found 1 error.\n",
            output,
        )

    def test_valid_files_and_missing_href_and_src(self) -> None:
        self.write("assets/logo.png")
        self.write("about.html", '<main id="team"></main>')
        self.write(
            "index.html",
            """<a href="about.html#team">Team</a>
<img src="assets/logo.png">
<a href="missing.html">Missing</a>
<script src="assets/missing.js"></script>""",
        )

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertIn("index.html:3: error: href='missing.html'", output)
        self.assertIn("index.html:4: error: src='assets/missing.js'", output)
        self.assertLess(output.index("index.html:3"), output.index("index.html:4"))

    def test_same_page_cross_page_and_percent_decoded_fragments(self) -> None:
        self.write(
            "other page.html",
            '<section id="café"></section><section id="plain"></section>',
        )
        self.write(
            "index.html",
            """<main id="local"></main>
<a href="#local">Local</a>
<a href="other%20page.html#caf%C3%A9">Encoded</a>
<a href="other%20page.html#missing">Missing</a>
<a href="#">Top</a><a href="">Empty</a>""",
        )

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertIn("index.html:4: error:", output)
        self.assertIn("missing fragment id 'missing'", output)
        self.assertNotIn("index.html:2: error:", output)
        self.assertNotIn("index.html:3: error:", output)
        self.assertNotIn("index.html:5: error:", output)

    def test_nested_root_relative_query_and_directory_index(self) -> None:
        self.write("index.html", '<a href="/docs/?from=home#start">Docs</a>')
        self.write("docs/index.html", '<h1 id="start">Docs</h1>')
        self.write(
            "nested/page.html",
            '<a href="../docs/index.html?view=all#start">Docs</a>',
        )

        exit_code, output = self.run_checker()

        self.assertEqual(0, exit_code)
        self.assertIn("Checked 3 HTML files; found 0 errors.", output)

    def test_external_protocol_relative_and_non_file_schemes_are_ignored(self) -> None:
        self.write(
            "index.html",
            """<a href="https://example.com/nope">HTTP</a>
<img src="//cdn.example.com/nope.png">
<a href="mailto:user@example.com">Mail</a>
<a href="tel:+821012345678">Phone</a>
<a href="javascript:void(0)">JS</a>
<img src="data:image/png;base64,AAAA">""",
        )

        exit_code, output = self.run_checker()

        self.assertEqual(0, exit_code)
        self.assertIn("found 0 errors", output)

    def test_parent_traversal_is_reported(self) -> None:
        outside = self.root.parent / "outside.txt"
        outside.write_text("secret", encoding="utf-8")
        self.write("index.html", '<a href="../outside.txt">Outside</a>')

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertIn("reference escapes the site root", output)

    def test_symlink_escape_is_reported_without_reading_target(self) -> None:
        outside = self.root.parent / "outside.txt"
        outside.write_text("secret", encoding="utf-8")
        link = self.root / "linked.txt"
        try:
            link.symlink_to(outside)
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"symlinks are unavailable: {error}")
        self.write("index.html", '<a href="linked.txt">Outside</a>')

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertIn("reference escapes the site root", output)

    def test_percent_encoded_nul_is_reported_and_checking_continues(self) -> None:
        self.write(
            "index.html",
            '<a href="bad%00path.html">Bad</a>\n'
            '<a href="also-missing.html">Missing</a>',
        )

        exit_code, output = self.run_checker()

        self.assertEqual(1, exit_code)
        self.assertIn(
            "index.html:1: error: href='bad%00path.html': invalid local path",
            output,
        )
        self.assertIn(
            "index.html:2: error: href='also-missing.html': missing local target",
            output,
        )
        self.assertIn("found 2 errors", output)

    def test_symlink_loop_is_reported_and_checking_continues(self) -> None:
        loop = self.root / "loop"
        try:
            loop.symlink_to("loop")
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"symlinks are unavailable: {error}")
        self.write(
            "index.html",
            '<a href="loop">Loop</a>\n'
            '<a href="also-missing.html">Missing</a>',
        )

        exit_code, output = self.run_checker(json_output=True)

        self.assertEqual(1, exit_code)
        result = json.loads(output)
        self.assertEqual(2, result["errorCount"])
        self.assertEqual(
            [
                "href='loop': invalid local path",
                "href='also-missing.html': missing local target",
            ],
            [diagnostic["message"] for diagnostic in result["diagnostics"]],
        )

    def test_symlink_loop_site_root_returns_two(self) -> None:
        loop = self.root.parent / "root-loop"
        try:
            loop.symlink_to("root-loop")
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"symlinks are unavailable: {error}")
        output = io.StringIO()

        exit_code = check_site_links.run(
            [str(loop), "--json"], stdout=output
        )

        self.assertEqual(2, exit_code)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 0,
                "errorCount": 1,
                "diagnostics": [
                    {
                        "source": str(loop),
                        "line": 0,
                        "message": "invalid site root",
                    }
                ],
            },
            json.loads(output.getvalue()),
        )

    def test_invalid_root_returns_two(self) -> None:
        output = io.StringIO()

        exit_code = check_site_links.run(
            [str(self.root / "not-there")], stdout=output
        )

        self.assertEqual(2, exit_code)
        self.assertIn("invalid site root", output.getvalue())
        self.assertIn("Checked 0 HTML files", output.getvalue())

    def test_cli_exit_codes_and_help(self) -> None:
        script = Path(check_site_links.__file__)
        self.write("index.html", '<img src="missing.png">')

        broken = subprocess.run(
            [sys.executable, str(script), str(self.root)],
            check=False,
            capture_output=True,
            text=True,
        )
        help_result = subprocess.run(
            [sys.executable, str(script), "--help"],
            check=False,
            capture_output=True,
            text=True,
        )

        self.assertEqual(1, broken.returncode)
        self.assertIn("missing local target", broken.stdout)
        self.assertEqual(0, help_result.returncode)
        self.assertIn("dynamic JavaScript", help_result.stdout)
        self.assertIn("srcset", help_result.stdout)

    def test_cli_success_exit_zero_in_text_and_json_modes(self) -> None:
        self.write("index.html", '<a href="about.html">About</a>')
        self.write("about.html", "<h1>About</h1>")

        text_result = self.run_cli(str(self.root))
        json_result = self.run_cli(str(self.root), "--json")

        self.assertEqual(0, text_result.returncode)
        self.assertEqual(
            "Checked 2 HTML files; found 0 errors.\n", text_result.stdout
        )
        self.assertEqual("", text_result.stderr)
        self.assertEqual(0, json_result.returncode)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 2,
                "errorCount": 0,
                "diagnostics": [],
            },
            json.loads(json_result.stdout),
        )
        self.assertEqual("", json_result.stderr)

    def test_cli_broken_target_exit_one_in_text_and_json_modes(self) -> None:
        self.write("index.html", '<img src="missing.png">')

        text_result = self.run_cli(str(self.root))
        json_result = self.run_cli(str(self.root), "--json")

        self.assertEqual(1, text_result.returncode)
        self.assertEqual(
            "index.html:1: error: src='missing.png': missing local target\n"
            "Checked 1 HTML files; found 1 error.\n",
            text_result.stdout,
        )
        self.assertEqual("", text_result.stderr)
        self.assertEqual(1, json_result.returncode)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 1,
                "errorCount": 1,
                "diagnostics": [
                    {
                        "source": "index.html",
                        "line": 1,
                        "message": "src='missing.png': missing local target",
                    }
                ],
            },
            json.loads(json_result.stdout),
        )
        self.assertEqual("", json_result.stderr)

    def test_cli_text_order_is_stable_across_file_creation_orders(self) -> None:
        creation_orders = (
            ("z.html", "nested/m.html", "a.html"),
            ("a.html", "nested/m.html", "z.html"),
        )

        for index, creation_order in enumerate(creation_orders):
            with self.subTest(creation_order=creation_order):
                fixture_root, diagnostics = self.write_ordering_fixture(
                    f"text-order-{index}", creation_order
                )
                result = self.run_cli(str(fixture_root), timeout=5)
                expected_lines = [
                    f"{diagnostic['source']}:{diagnostic['line']}: error: "
                    f"{diagnostic['message']}"
                    for diagnostic in diagnostics
                ]

                self.assertEqual(1, result.returncode)
                self.assertEqual(
                    "\n".join(
                        [
                            *expected_lines,
                            "Checked 3 HTML files; found 4 errors.",
                            "",
                        ]
                    ),
                    result.stdout,
                )
                self.assertEqual("", result.stderr)

    def test_cli_json_order_is_stable_across_file_creation_orders(self) -> None:
        creation_orders = (
            ("z.html", "nested/m.html", "a.html"),
            ("a.html", "nested/m.html", "z.html"),
        )

        for index, creation_order in enumerate(creation_orders):
            with self.subTest(creation_order=creation_order):
                fixture_root, diagnostics = self.write_ordering_fixture(
                    f"json-order-{index}", creation_order
                )
                result = self.run_cli(str(fixture_root), "--json", timeout=5)
                parsed = json.loads(result.stdout)

                self.assertEqual(1, result.returncode)
                self.assertIsInstance(parsed, dict)
                self.assertEqual(
                    {
                        "schemaVersion": 1,
                        "checkedFiles": 3,
                        "errorCount": 4,
                        "diagnostics": diagnostics,
                    },
                    parsed,
                )
                self.assertEqual("", result.stderr)

    def test_cli_percent_encoded_nul_reports_text_and_json_without_traceback(
        self,
    ) -> None:
        self.write(
            "index.html",
            '<a href="bad%00path.html">Bad</a>\n'
            '<a href="also-missing.html">Missing</a>',
        )

        text_result = self.run_cli(str(self.root), timeout=5)
        json_result = self.run_cli(str(self.root), "--json", timeout=5)

        self.assertEqual(1, text_result.returncode)
        self.assertIn("href='bad%00path.html': invalid local path", text_result.stdout)
        self.assertIn(
            "href='also-missing.html': missing local target", text_result.stdout
        )
        self.assertNotIn("Traceback", text_result.stdout + text_result.stderr)
        self.assertEqual("", text_result.stderr)

        self.assertEqual(1, json_result.returncode)
        result = json.loads(json_result.stdout)
        self.assertEqual(1, result["schemaVersion"])
        self.assertEqual(2, result["errorCount"])
        self.assertEqual(
            [
                "href='bad%00path.html': invalid local path",
                "href='also-missing.html': missing local target",
            ],
            [diagnostic["message"] for diagnostic in result["diagnostics"]],
        )
        self.assertNotIn("Traceback", json_result.stdout + json_result.stderr)
        self.assertEqual("", json_result.stderr)

    def test_cli_symlink_loop_reports_text_and_json_without_traceback(self) -> None:
        loop = self.root / "loop"
        try:
            loop.symlink_to("loop")
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"symlinks are unavailable: {error}")
        self.write(
            "index.html",
            '<a href="loop">Loop</a>\n'
            '<a href="also-missing.html">Missing</a>',
        )

        text_result = self.run_cli(str(self.root), timeout=5)
        json_result = self.run_cli(str(self.root), "--json", timeout=5)

        self.assertEqual(1, text_result.returncode)
        self.assertIn("href='loop': invalid local path", text_result.stdout)
        self.assertIn(
            "href='also-missing.html': missing local target", text_result.stdout
        )
        self.assertNotIn("Traceback", text_result.stdout + text_result.stderr)
        self.assertEqual("", text_result.stderr)

        self.assertEqual(1, json_result.returncode)
        result = json.loads(json_result.stdout)
        self.assertEqual(1, result["schemaVersion"])
        self.assertEqual(2, result["errorCount"])
        self.assertEqual(
            [
                "href='loop': invalid local path",
                "href='also-missing.html': missing local target",
            ],
            [diagnostic["message"] for diagnostic in result["diagnostics"]],
        )
        self.assertNotIn("Traceback", json_result.stdout + json_result.stderr)
        self.assertEqual("", json_result.stderr)

    def test_cli_nonexistent_root_exit_two_in_text_and_json_modes(self) -> None:
        missing_root = self.root / "not-there"

        text_result = self.run_cli(str(missing_root))
        json_result = self.run_cli(str(missing_root), "--json")

        self.assertEqual(2, text_result.returncode)
        self.assertEqual(
            f"error: invalid site root: {missing_root}\n"
            "Checked 0 HTML files; found 1 error.\n",
            text_result.stdout,
        )
        self.assertEqual("", text_result.stderr)
        self.assertEqual(2, json_result.returncode)
        self.assertEqual(
            {
                "schemaVersion": 1,
                "checkedFiles": 0,
                "errorCount": 1,
                "diagnostics": [
                    {
                        "source": str(missing_root),
                        "line": 0,
                        "message": "invalid site root",
                    }
                ],
            },
            json.loads(json_result.stdout),
        )
        self.assertEqual("", json_result.stderr)

    def test_cli_omitted_root_uses_site_from_working_directory(self) -> None:
        self.write("index.html", "<h1>Home</h1>")

        result = self.run_cli(cwd=self.root.parent)

        self.assertEqual(0, result.returncode)
        self.assertEqual(
            "Checked 1 HTML files; found 0 errors.\n", result.stdout
        )
        self.assertEqual("", result.stderr)


if __name__ == "__main__":
    unittest.main()
