#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tempfile
import unittest

from pathlib import Path

import pandas as pd

from datasets18xx.core import config, context_manager


class TestFilterContext(unittest.TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.path = self.root.joinpath('context.csv')
        pd.DataFrame({
            'raw': ['a/a.txt', 'b/b.txt', 'c/c.txt'],
            'valid': [True, True, False],
            'num_players': [3.0, 4.0, None],
            'game_ending': ['BankBroke', 'PlayerGoesBankrupt', None],
            'unprocessed_lines': ['[]', '[]', '[]'],
        }).to_csv(self.path, index=False)
        self.manager = context_manager.ContextManager(self.path)

    def test_default_config_returns_all(self):
        result = self.manager.filter_context(config.DefaultDatasetConfig())
        self.assertListEqual(
            [self.root.joinpath(f) for f in ('a/a.txt', 'b/b.txt', 'c/c.txt')],
            result
        )

    def test_config_without_filters_returns_all(self):
        result = self.manager.filter_context(config.DatasetConfig())
        self.assertEqual(3, len(result))

    def test_filter_players(self):
        conf = config.DatasetConfig(num_players={4})
        self.assertListEqual(
            [self.root.joinpath('b/b.txt')], self.manager.filter_context(conf)
        )

    def test_filter_ending(self):
        conf = config.DatasetConfig(game_ending={config.GameEnding.BankBroke})
        self.assertListEqual(
            [self.root.joinpath('a/a.txt')], self.manager.filter_context(conf)
        )

    def test_no_match(self):
        conf = config.DatasetConfig(num_players={6})
        self.assertListEqual([], self.manager.filter_context(conf))

    def test_empty_context(self):
        manager = context_manager.ContextManager(
            Path(self._tmp.name).joinpath('missing.csv')
        )
        conf = config.DefaultDatasetConfig()
        self.assertListEqual([], manager.filter_context(conf))
