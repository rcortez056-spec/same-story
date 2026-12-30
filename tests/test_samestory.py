import contextlib
import io
import os
import tempfile
import unittest

from samestory.__main__ import main
from samestory.compare import compare
from samestory.scan import scan


def values(name, text, **kwargs):
    return [(c.kind, c.value) for c in scan(name, text, **kwargs)]


def run(files, *options):
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, text in files.items():
            path = os.path.join(folder, name)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            paths.append(path)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main(paths + list(options))
        return code, out.getvalue()


class ScanTests(unittest.TestCase):
    def test_prices_are_normalised(self):
        found = values("a.md", "Now $1,200.00 or US$ 49")
        self.assertEqual(found, [("price", "$1200"), ("price", "$49")])

    def test_big_money_talk_is_not_a_price(self):
        self.assertEqual(values("a.md", "A $5 million market, $2k saved"), [])

    def test_spending_limits_are_not_prices(self):
        self.assertEqual(values("a.md", "stopped at a $1 limit, a $20 budget"), [])

    def test_versions_and_python(self):
        found = values("a.md", "Version 1.2 (v1.2.0). Needs Python 3.10 or newer.")
        self.assertIn(("version", "1.2"), found)
        self.assertIn(("version", "1.2.0"), found)
        self.assertIn(("Python needed", "3.10+"), found)

    def test_counts(self):
        found = values("a.md", "47 live demos and 38 tests")
        self.assertEqual(found, [("number of tests", "38"), ("number of demos", "47")])

    def test_code_blocks_and_links_are_skipped(self):
        text = "```\nlimit = $5\n```\n[get it](https://x.test/v9.9.9)\n"
        self.assertEqual(values("a.md", text), [])

    def test_html_tags_and_scripts_are_skipped_and_lines_stay_right(self):
        text = '<script>\nvar a = "$3";\n</script>\n<a href="/v2.0.0">\n$49</a>'
        claims = scan("a.html", text)
        self.assertEqual([(c.value, c.line) for c in claims], [("$49", 5)])


class CompareTests(unittest.TestCase):
    def test_one_file_alone_cannot_disagree(self):
        self.assertEqual(compare(scan("a.md", "$49 or $149")), [])

    def test_mentioning_only_some_values_is_fine(self):
        claims = scan("a.md", "$49 and $149") + scan("b.md", "from $49")
        self.assertEqual(compare(claims), [])

    def test_odd_value_is_reported(self):
        claims = scan("a.md", "$49") + scan("b.md", "$49") + scan("c.md", "$39")
        [mismatch] = compare(claims)
        self.assertEqual([c.value for c in mismatch.odd], ["$39"])


class CommandTests(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(run({"a.md": "$49", "b.md": "$49"})[0], 0)
        self.assertEqual(run({"a.md": "$49", "b.md": "$39"})[0], 1)
        self.assertEqual(run({"a.md": "$49"})[0], 2)
        self.assertEqual(run({"a.md": "hello", "b.md": "hi"})[0], 2)

    def test_swapped_plan_prices_need_plan_names(self):
        files = {"a.md": "Personal $49\nTeam $149", "b.md": "Personal $149\nTeam $49"}
        self.assertEqual(run(files)[0], 0)
        self.assertEqual(run(files, "--plan", "Personal", "--plan", "Team")[0], 1)

    def test_ignore(self):
        files = {"a.md": "$49, limit $5", "b.md": "$49"}
        self.assertEqual(run(files, "--ignore", "$5")[0], 0)


if __name__ == "__main__":
    unittest.main()
