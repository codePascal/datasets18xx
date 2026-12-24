#!/usr/bin/env python
# -*- coding: utf-8 -*-
import enum
import os
import tempfile
import unittest

from collections import Counter
from pathlib import Path
from unittest import mock

import transcripts18xx as trx

from datasets18xx.core import dataset, config

from tests import context


class TestDataset(unittest.TestCase):

    @staticmethod
    def count_files_in_dataset(ds: dataset.Dataset18xx) -> dict:
        suffixes = []
        for root, _, file in os.walk(ds.root):
            for f in file:
                suffixes.append(Path(root).joinpath(f).suffix)
        return Counter(suffixes)

    def setUp(self) -> None:
        self.db = context.temporary_database(self.addCleanup)
        self.ds = context.mocked_dataset(self.db)

    def test_make(self):
        self.ds.prune()
        n_files_prune = self.count_files_in_dataset(self.ds)
        self.assertEqual(20, n_files_prune['.txt'])

        self.ds.make(force=True)
        n_files_make = self.count_files_in_dataset(self.ds)
        self.assertEqual(20, n_files_make['.txt'])
        self.assertEqual(20, n_files_make['.json'])
        self.assertEqual(19, n_files_make['.csv'])

    def test_context(self):
        self.ds.make()
        df = self.ds.context(valid_only=False)
        cols = trx.TranscriptContext.__dict__['__annotations__'].keys()
        self.assertListEqual(list(cols), list(df.columns))
        self.assertEqual(20, df.shape[0])

        df2 = self.ds.context(valid_only=True)
        self.assertEqual(15, df2.shape[0])
        # A player name of this game contains `player1`; transcripts18xx
        # before 4.1.0 failed to anonymize and parse it.
        self.assertIn(179489, df2.game_id.tolist())

    def test_inspect(self):
        self.ds.make()
        snapshot = self.ds.inspect()
        self.assertEqual(20, snapshot['size'])
        self.assertEqual(15, snapshot['valid'])
        self.assertEqual({4: 6, 3: 3, 6: 2, 5: 3, 2: 1},
                         snapshot['num_players'])
        self.assertEqual(7, snapshot['game_endings']['BankBroke'])
        self.assertEqual(6, snapshot['game_endings']['PlayerGoesBankrupt'])
        self.assertEqual(2, snapshot['game_endings']['GameEndedManually'])
        self.assertTrue('unprocessed_lines' in snapshot['debug'])
        self.assertTrue('parse_errors' in snapshot['debug'])
        self.assertTrue('verify_errors' in snapshot['debug'])

    def test_subset(self):
        self.ds.make()
        new_conf = config.DatasetConfig(
            num_players={3, 4},
            game_ending={config.GameEnding.BankBroke}
        )
        new_ds = self.ds.subset(new_conf)

        n_files_subset = self.count_files_in_dataset(new_ds)
        self.assertEqual(6, n_files_subset['.txt'])
        self.assertEqual(7, n_files_subset['.json'])
        self.assertEqual(7, n_files_subset['.csv'])

        snapshot = new_ds.inspect()
        self.assertEqual(6, snapshot['size'])
        self.assertEqual(5, snapshot['valid'])
        self.assertEqual({4: 3, 3: 2}, snapshot['num_players'])
        self.assertEqual(5, snapshot['game_endings']['BankBroke'])

    def test_from_db(self):
        ds = dataset.Dataset18xx.from_db(self.db.joinpath('1830'))
        self.assertEqual(self.ds.game, ds.game)
        self.assertEqual(self.ds.root, ds.root)
        self.assertEqual(self.ds.conf, ds.conf)


class FakeGames(enum.IntEnum):
    """Stand-in for trx.Games with game names of other lengths."""
    G1830 = 0
    G18Chesapeake = 1
    G18EU = 2
    G18 = 3

    def game(self):
        return self.name[1:]


class TestFromDbGameNames(unittest.TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.db = Path(self._tmp.name)
        patcher = mock.patch.object(dataset.trx, 'Games', FakeGames)
        patcher.start()
        self.addCleanup(patcher.stop)

    def make_root(self, name: str) -> Path:
        root = self.db.joinpath(name)
        root.mkdir()
        return root

    def test_game_names(self):
        cases = {
            '18Chesapeake': (FakeGames.G18Chesapeake, None, None),
            '18EU_4p': (FakeGames.G18EU, {4}, None),
            '18_3p_BankBroke': (
                FakeGames.G18, {3}, {config.GameEnding.BankBroke}
            ),
            '18Chesapeake_2p3p_PlayerGoesBankrupt': (
                FakeGames.G18Chesapeake, {2, 3},
                {config.GameEnding.PlayerGoesBankrupt}
            ),
        }
        for name, (game, players, endings) in cases.items():
            with self.subTest(name=name):
                ds = dataset.Dataset18xx.from_db(self.make_root(name))
                self.assertEqual(game, ds.game)
                self.assertEqual(self.db, ds.db)
                self.assertEqual(self.db.joinpath(name), ds.root)
                self.assertEqual(players, ds.conf.num_players)
                self.assertEqual(endings, ds.conf.game_ending)

    def test_round_trip_with_create_root(self):
        conf = config.DatasetConfig(
            num_players={5}, game_ending={config.GameEnding.BankBroke}
        )
        root = self.make_root('18Chesapeake_' + conf.suffix())
        ds = dataset.Dataset18xx.from_db(root)
        self.assertEqual(FakeGames.G18Chesapeake, ds.game)
        self.assertEqual(conf, ds.conf)

    def test_unknown_game(self):
        for name in ('1817', '1817_3p', '18Ches', 'x1830'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError) as e:
                    dataset.Dataset18xx.from_db(self.make_root(name))
                self.assertIn(name, str(e.exception))
