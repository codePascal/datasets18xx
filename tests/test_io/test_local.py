#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tempfile
import unittest

from pathlib import Path

from datasets18xx.io import local


class TestFindRawTranscripts(unittest.TestCase):

    def test_records_sorted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('1830_3', '1830_1', '1830_2'):
                root.joinpath(name).mkdir()
            root.joinpath('context.csv').write_text('')
            self.assertListEqual(
                [root.joinpath(n, n + '.txt')
                 for n in ('1830_1', '1830_2', '1830_3')],
                local.find_raw_transcripts(root)
            )

    def test_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertListEqual([], local.find_raw_transcripts(Path(tmp)))


class TestCreateRoot(unittest.TestCase):

    def test_without_suffix(self):
        self.assertEqual(
            Path('db', '1830'), local.create_root(Path('db'), '1830', '')
        )

    def test_with_suffix(self):
        self.assertEqual(
            Path('db', '1830_3p_BankBroke'),
            local.create_root(Path('db'), '1830', '3p_BankBroke')
        )
