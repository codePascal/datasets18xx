#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest

from unittest import mock

import transcripts18xx as trx

from datasets18xx import pipeline
from datasets18xx.core import config

from tests import context


class TestMakeConfig(unittest.TestCase):

    def test_no_filters_is_default(self):
        self.assertIsInstance(
            pipeline.make_config(), config.DefaultDatasetConfig
        )
        self.assertIsInstance(
            pipeline.make_config((), ()), config.DefaultDatasetConfig
        )

    def test_filters(self):
        conf = pipeline.make_config((3, 4), (config.GameEnding.BankBroke,))
        self.assertEqual({3, 4}, conf.num_players)
        self.assertEqual({config.GameEnding.BankBroke}, conf.game_ending)


class TestMakeDataset(unittest.TestCase):

    def setUp(self) -> None:
        env = {'DATABASE': str(context.mocked_database())}
        patcher = mock.patch.dict('os.environ', env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_defaults(self):
        ds = pipeline.make_dataset()
        self.assertEqual(trx.Games.G1830, ds.game)
        self.assertIsInstance(ds.conf, config.DefaultDatasetConfig)
        self.assertEqual(context.mocked_database().joinpath('1830'), ds.root)

    def test_default_config(self):
        ds = pipeline.make_dataset(trx.Games.G1830)
        self.assertIsInstance(ds.conf, config.DefaultDatasetConfig)

    def test_default_configs_are_not_shared(self):
        first = pipeline.make_dataset()
        second = pipeline.make_dataset()
        self.assertIsNot(first.conf, second.conf)

    def test_explicit_config(self):
        conf = config.DefaultDatasetConfig()
        ds = pipeline.make_dataset(trx.Games.G1830, conf)
        self.assertIs(conf, ds.conf)

    def test_missing_dataset_raises(self):
        conf = config.DatasetConfig(num_players={2})
        with self.assertRaises(IOError):
            pipeline.make_dataset(trx.Games.G1830, conf)
