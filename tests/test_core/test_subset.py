#!/usr/bin/env python
# -*- coding: utf-8 -*-
import shutil
import tempfile
import unittest

from pathlib import Path

import transcripts18xx as trx

from datasets18xx.core import dataset, config

from tests import context


class TestSubsetConfigs(unittest.TestCase):
    """Which configs subset() accepts, on a copy of the test data."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls._tmp.name)
        shutil.copytree(
            context.mocked_database().joinpath('1830'),
            cls.db.joinpath('1830'),
            ignore=shutil.ignore_patterns('context.csv', 'metadata.json')
        )
        cls.make_dataset(config.DefaultDatasetConfig()).make(force=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    @classmethod
    def make_dataset(cls, conf) -> dataset.Dataset18xx:
        return dataset.Dataset18xx(cls.db, trx.Games.G1830, conf)

    def subset_conf(self) -> config.DatasetConfig:
        return config.DatasetConfig(num_players={3})

    def tearDown(self) -> None:
        target = self.db.joinpath('1830_3p')
        if target.exists():
            shutil.rmtree(target)

    def test_unfiltered_dataset_config_can_subset(self):
        # A plain DatasetConfig() without filters is the full dataset too.
        ds = self.make_dataset(config.DatasetConfig())
        new_ds = ds.subset(self.subset_conf())
        self.assertEqual(self.db.joinpath('1830_3p'), new_ds.root)
        expected = (ds.context().num_players == 3).sum()
        self.assertEqual(expected, new_ds.inspect()['size'])

    def test_filtered_dataset_cannot_subset(self):
        ds = self.make_dataset(config.DefaultDatasetConfig())
        new_ds = ds.subset(self.subset_conf())
        with self.assertRaises(AttributeError):
            new_ds.subset(config.DatasetConfig(num_players={3}))

    def test_modified_default_config_cannot_subset(self):
        conf = config.DefaultDatasetConfig()
        ds = self.make_dataset(conf)
        conf.num_players = {3}
        with self.assertRaises(AttributeError):
            ds.subset(config.DatasetConfig(num_players={4}))

    def test_subset_without_filters_raises(self):
        ds = self.make_dataset(config.DefaultDatasetConfig())
        for conf in (config.DefaultDatasetConfig(), config.DatasetConfig()):
            with self.subTest(conf=conf):
                with self.assertRaises(ValueError):
                    ds.subset(conf)
