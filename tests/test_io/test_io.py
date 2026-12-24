#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tempfile
import unittest

from pathlib import Path, PureWindowsPath

from datasets18xx.io import io


class TestSerialize(unittest.TestCase):

    def test_strings_unchanged(self):
        for text in ('', 'https://18xx.games/game/1', 'a//b', 'dir/',
                     './x', 'C:\\data\\x', 'PRR buys B&O for $320'):
            with self.subTest(text=text):
                self.assertEqual(text, io.serialize(text))

    def test_paths(self):
        self.assertEqual('a/b.txt', io.serialize(Path('a', 'b.txt')))

    def test_windows_path(self):
        win = PureWindowsPath('C:\\Users\\me\\db\\1830.txt')
        self.assertEqual('C:/Users/me/db/1830.txt', io.unix_path(win))
        self.assertEqual('C:/Users/me/db/1830.txt', io.unix_path(str(win)))

    def test_nested(self):
        obj = {
            'raw': Path('db', '1830_1.txt'),
            'winner': 'player1',
            'game_id': 1,
            'valid': True,
            'game_ending': None,
            'unprocessed_lines': ['', 'a // b', 'ends with /'],
            'pair': (Path('x'), 'y'),
        }
        self.assertDictEqual(
            {
                'raw': 'db/1830_1.txt',
                'winner': 'player1',
                'game_id': 1,
                'valid': True,
                'game_ending': None,
                'unprocessed_lines': ['', 'a // b', 'ends with /'],
                'pair': ['x', 'y'],
            },
            io.serialize(obj)
        )


class TestJson(unittest.TestCase):

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp).joinpath('x.json')
            content = {'a': [1, 2], 'b': {'c': 'd'}}
            io.write_json(file, content)
            self.assertDictEqual(content, io.read_json(file))

    def test_read_missing(self):
        with self.assertRaises(FileNotFoundError):
            io.read_json(Path('does', 'not', 'exist.json'))
