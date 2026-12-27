#!/usr/bin/env python3
"""Regression tests for scripts/validate_stories.py.

Run: python3 -m unittest discover -s tests -v   (from the project root)
No third-party dependencies.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
VALIDATOR = REPO / 'scripts' / 'validate_stories.py'
sys.path.insert(0, str(REPO / 'scripts'))

import validate_stories as vs  # noqa: E402


def good_story(sid='s1'):
    return {
        'id': sid,
        'title_am': 'አንድ ታሪክ',
        'text_am': ['ሰላም ሀገሬ።', 'ተረታ ታሪክ።'],
        'title_en': 'A Story',
        'summary_en': 'A summary.',
        'category': 'ጥበብ ታሪኮች',
        'source': 'https://ethiopianfolktales.com/stories/x/',
    }


def run_validator(payload):
    """Write payload to a temp JSON file, run the validator, return (rc, stdout+stderr)."""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'stories.json'
        p.write_text(payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False),
                      encoding='utf-8')
        r = subprocess.run([sys.executable, str(VALIDATOR), str(p)],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


class ValidatorTests(unittest.TestCase):
    def test_valid_data_accepted(self):
        second = {**good_story('b'), 'title_am': 'ሌላ ታሪክ'}  # distinct title avoids dup-title check
        rc, out = run_validator({'stories': [good_story('a'), second]})
        self.assertEqual(rc, 0, out)
        self.assertIn('problems: none', out)

    def test_missing_category_flagged_not_crash(self):
        # H1 regression: old code raised KeyError here; must exit 1 with a diagnostic.
        s = good_story('a')
        del s['category']
        rc, out = run_validator({'stories': [s]})
        self.assertEqual(rc, 1)
        self.assertIn('category', out)

    def test_empty_required_fields_flagged(self):
        s = good_story('a')
        s['title_am'] = '   '
        s['source'] = ''
        rc, out = run_validator({'stories': [s]})
        self.assertEqual(rc, 1)
        self.assertIn('title_am', out)
        self.assertIn('source', out)

    def test_unknown_category_flagged(self):
        s = good_story('a')
        s['category'] = 'ብሔር'  # not in the controlled vocabulary
        rc, out = run_validator({'stories': [s]})
        self.assertEqual(rc, 1)
        self.assertIn('unknown category', out)

    def test_duplicate_ids_flagged(self):
        rc, out = run_validator({'stories': [good_story('dup'), good_story('dup')]})
        self.assertEqual(rc, 1)
        self.assertIn('duplicate story ids', out)

    def test_non_ethiopic_text_flagged(self):
        s = good_story('a')
        s['text_am'] = ['plain latin only']
        rc, out = run_validator({'stories': [s]})
        self.assertEqual(rc, 1)
        self.assertIn('Ethiopic', out)

    def test_malformed_json_exit_2(self):
        rc, out = run_validator('{not json')
        self.assertEqual(rc, 2)

    def test_missing_file_exit_2(self):
        r = subprocess.run([sys.executable, str(VALIDATOR), '/nonexistent/stories.json'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_real_data_passes(self):
        r = subprocess.run([sys.executable, str(VALIDATOR)],
                           capture_output=True, text=True, cwd='/tmp')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('count:', r.stdout)
        self.assertIn('problems: none', r.stdout)

    def test_default_path_is_repo_relative(self):
        # Runs from a foreign cwd with no args: must still find the real data file.
        self.assertTrue(VALIDATOR.exists())
        self.assertEqual(vs.DEFAULT_STORIES, REPO / 'data' / 'stories.json')


if __name__ == '__main__':
    unittest.main()