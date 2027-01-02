import unittest
from translate_docs import translate_markdown

def marker(text): return "T[" + text + "]"

class MarkdownTranslationTests(unittest.TestCase):
    def test_fenced_code_and_heading(self):
        source = "# Heading\n\n\x60\x60\x60python\nprint('hello')\n\x60\x60\x60\n"
        result = translate_markdown(source, marker)
        self.assertIn("\x60\x60\x60python\nprint('hello')\n\x60\x60\x60", result)
        self.assertIn("# T[Heading]", result)
    def test_inline_code_and_url(self):
        source = "Use \x60python run.py\x60 and https://example.org/docs."
        result = translate_markdown(source, marker)
        self.assertIn("\x60python run.py\x60", result)
        self.assertIn("https://example.org/docs.", result)
    def test_table(self):
        result = translate_markdown("| Name | Description |\n|---|---|\n", marker)
        self.assertIn("| T[ Name ] | T[ Description ] |", result)
        self.assertIn("|---|---|", result)
    def test_link_destination(self):
        result = translate_markdown("Read [the protocol](https://example.org/protocol).", marker)
        self.assertIn("https://example.org/protocol", result)
    def test_blank_lines(self):
        result = translate_markdown("First.\n\nSecond.\n", marker)
        self.assertEqual(result.count("\n\n"), 1)

if __name__ == "__main__": unittest.main()
