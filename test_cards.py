import json
from pathlib import Path
import unittest

from cards import render


class CardTests(unittest.TestCase):
    def setUp(self):
        self.card = json.loads(Path("examples/card.json").read_text(encoding="utf-8"))

    def test_render_escapes_text_and_lists_evidence(self):
        self.card["title"] = "<demo>"
        result = render(self.card)
        self.assertIn("&lt;demo&gt;", result)
        self.assertIn('href="https://example.org/"', result)
        self.assertIn("[D1]", result)

    def test_unknown_ref_fails(self):
        self.card["elements"][0]["evidence"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "evidence"):
            render(self.card)

    def test_outside_safe_margin_fails(self):
        self.card["elements"][0]["region"][0] = 0
        with self.assertRaisesRegex(ValueError, "LAYOUT"):
            render(self.card)
