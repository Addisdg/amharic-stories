#!/usr/bin/env python3
"""Isolated regression tests for the batch ingestion scripts.

The real add_18_stories.py / add_batch2_stories.py are executed as
subprocesses against temp-dir fixtures via the STORIES_JSON / EXTRACTED_JSON
env overrides, so production data/stories.json is never touched.
Run: python3 -m unittest discover -s tests -v
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / 'scripts'


def ex_record(slug, title_am, paras=None):
    """A well-formed extracted-story fixture record."""
    return {
        'slug': slug, 'ok': True, 'title_am': title_am, 'title_en': 'A Tale',
        'paras': paras if paras is not None else ['ሰላም ሀገሬ።', 'ተረቱ ታሪክ።'],
        'narrator': '', 'url': f'https://ethiopianfolktales.com/stories/{slug}/',
        'region': 'fixture',
    }


class IngestScriptTests(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.addCleanup(self._td.cleanup)
        self.tmp = Path(self._td.name)
        self.stories = self.tmp / 'stories.json'
        self.extracted = self.tmp / 'extracted.json'

    def run_script(self, name, env_extra=None):
        env = dict(os.environ)
        env['STORIES_JSON'] = str(self.stories)
        env['EXTRACTED_JSON'] = str(self.extracted)
        env.update(env_extra or {})
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name)],
            env=env, cwd=str(self.tmp), capture_output=True, text=True)

    def load(self):
        with open(self.stories, encoding='utf-8') as f:
            return json.load(f)['stories']

    # -- add_18_stories.py ------------------------------------------------

    def test_add18_appends_only_fixture_slugs(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        self.extracted.write_text(json.dumps([
            ex_record('the-crown-prince', 'ቁሱን ልጅ'),
            ex_record('sinzero', 'ሲንዜሮ'),
            ex_record('not-in-picks', 'ሌላ ታሪክ'),
        ]), encoding='utf-8')
        r = self.run_script('add_18_stories.py')
        self.assertEqual(r.returncode, 0, r.stderr)
        ids = [s['id'] for s in self.load()]
        self.assertEqual(ids, ['the-crown-prince', 'sinzero'])

    def test_add18_rerun_is_idempotent(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        self.extracted.write_text(json.dumps([ex_record('the-crown-prince', 'ቁሱን ልጅ')]),
                                  encoding='utf-8')
        self.assertEqual(self.run_script('add_18_stories.py').returncode, 0)
        first = self.load()
        r = self.run_script('add_18_stories.py')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('nothing to add', r.stdout)
        self.assertEqual(self.load(), first)  # no duplicates on rerun

    def test_add18_missing_input_exits_2_with_actionable_message(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        # extracted.json deliberately absent
        r = self.run_script('add_18_stories.py')
        self.assertEqual(r.returncode, 2)
        self.assertIn('not found', r.stderr)
        self.assertIn('EXTRACTED_JSON', r.stderr)

    def test_add18_rejects_invalid_merged_data_without_writing(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        # 'not-in-picks' slug is fine, but make the fixture text non-Ethiopic
        # for a PICKS slug -> validator must block the write.
        rec = ex_record('the-crown-prince', 'Crown Prince')
        rec['paras'] = ['plain latin text only']
        self.extracted.write_text(json.dumps([rec]), encoding='utf-8')
        r = self.run_script('add_18_stories.py')
        self.assertEqual(r.returncode, 1)
        self.assertIn('NOT written', r.stderr)
        # production target must be untouched
        self.assertEqual(self.load(), [])

    # -- add_batch2_stories.py ---------------------------------------------

    def test_batch2_appends_and_filters_chrome(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        rec = ex_record('the-clever-mongoose', 'ብሩኅ ሙስጉስ')
        rec['paras'] = ['Listen ›', 'ዘንድ ገጠራ የለም።', 'ብሩኅ ሙስጉስ ለአጎቱ አንበሣ ያገለግል ነበር።',
                        'ጨርሶ መልካም አይደለም።']
        self.extracted.write_text(json.dumps([rec]), encoding='utf-8')
        r = self.run_script('add_batch2_stories.py')
        self.assertEqual(r.returncode, 0, r.stderr)
        stories = self.load()
        self.assertEqual(len(stories), 1)
        s = stories[0]
        self.assertEqual(s['id'], 'the-clever-mongoose')
        self.assertEqual(s['category'], 'እንስሳት ታሪኮች')  # from PICKS
        self.assertIn('audio_url', s)
        # chrome paragraphs stripped, story text kept
        self.assertNotIn('Listen ›', s['text_am'])
        self.assertIn('ብሩኅ ሙስጉስ ለአጎቱ አንበሣ ያገለግል ነበር።', s['text_am'])

    def test_batch2_missing_input_exits_2(self):
        self.stories.write_text(json.dumps({'stories': []}), encoding='utf-8')
        r = self.run_script('add_batch2_stories.py')
        self.assertEqual(r.returncode, 2)
        self.assertIn('not found', r.stderr)


if __name__ == '__main__':
    unittest.main()