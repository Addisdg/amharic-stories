#!/usr/bin/env python3
"""Regression tests for scripts/crawl_folktales.py text cleanup.

The crawler is an extraction utility (network step); these tests exercise only
its pure text-cleanup helper strip() — no HTTP, no production data.
Run: python3 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'scripts'))

import crawl_folktales as cf  # noqa: E402


class StripTests(unittest.TestCase):
    def test_named_entities_decode_without_stray_semicolons(self):
        src = ('&ldquo;Hello&rdquo; &lsquo;world&rsquo; '
               '&amp; more &quot;quotes&quot; &#39;single&#39;&nbsp;end')
        out = cf.strip(src)
        self.assertEqual(out, '\u201cHello\u201d \u2018world\u2019 & more '
                              '"quotes" \'single\' end')
        # Regression: a '&rdquo' (no-semicolon) replace once shadowed the
        # correct '&rdquo;' one, leaving a stray ';' after every right quote.
        self.assertNotIn(';', out)

    def test_tags_removed_and_whitespace_collapsed(self):
        src = '<b><i>Bold</i> text</b>   with  tabs\there'
        self.assertEqual(cf.strip(src), 'Bold text with tabs here')


if __name__ == '__main__':
    unittest.main()