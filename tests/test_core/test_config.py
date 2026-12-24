#!/usr/bin/env python
# -*- coding: utf-8 -*-
import unittest

from datasets18xx.core import config


class TestGameEnding(unittest.TestCase):

    def test_argparse(self):
        self.assertEqual(
            config.GameEnding.NotFinished,
            config.GameEnding.argparse('NotFinished')
        )
        with self.assertRaises(ValueError) as e:
            config.GameEnding.argparse('UnknownEnding')
        self.assertEqual(
            'Unknown game end: UnknownEnding', e.exception.__str__()
        )


class TestDatasetConfig(unittest.TestCase):

    def test_init_wrong_num_player(self):
        with self.assertRaises(TypeError):
            config.DatasetConfig(num_players={"1"})
        with self.assertRaises(TypeError):
            # noinspection PyTypeChecker
            config.DatasetConfig(num_players=[1])

    def test_init_mixed_num_player(self):
        with self.assertRaises(TypeError):
            config.DatasetConfig(num_players={3, "a"})
        with self.assertRaises(TypeError):
            config.DatasetConfig(num_players={3, 4.0})
        with self.assertRaises(TypeError):
            config.DatasetConfig(num_players={True})

    def test_init_num_player_out_of_range(self):
        for players in ({1}, {7}, {0}, {-3}, {3, 7}):
            with self.subTest(players=players):
                with self.assertRaises(ValueError) as e:
                    config.DatasetConfig(num_players=players)
                self.assertIn('between 2 and 6', str(e.exception))

    def test_init_valid_num_player(self):
        conf = config.DatasetConfig(num_players={2, 3, 4, 5, 6})
        self.assertEqual({2, 3, 4, 5, 6}, conf.num_players)

    def test_init_wrong_game_ending(self):
        with self.assertRaises(TypeError):
            # noinspection PyTypeChecker
            config.DatasetConfig(game_ending=[config.GameEnding.BankBroke])
        with self.assertRaises(TypeError):
            config.DatasetConfig(game_ending={1})

    def test_init_mixed_game_ending(self):
        with self.assertRaises(TypeError):
            config.DatasetConfig(
                game_ending={config.GameEnding.BankBroke, 'BankBroke'}
            )
        with self.assertRaises(TypeError):
            config.DatasetConfig(game_ending={config.GameEnding.BankBroke, 1})

    def test_suffix(self):
        conf = config.DatasetConfig(
            num_players={2, 3, 5},
            game_ending={
                config.GameEnding.BankBroke,
                config.GameEnding.PlayerGoesBankrupt
            }
        )
        self.assertEqual('2p3p5p_BankBroke_PlayerGoesBankrupt', conf.suffix())

    def test_suffix_players_only(self):
        conf = config.DatasetConfig(
            num_players={2, 3, 5}
        )
        self.assertEqual('2p3p5p', conf.suffix())

    def test_suffix_end_only(self):
        conf = config.DatasetConfig(
            game_ending={
                config.GameEnding.BankBroke,
                config.GameEnding.PlayerGoesBankrupt
            }
        )
        self.assertEqual('BankBroke_PlayerGoesBankrupt', conf.suffix())

    def test_is_default(self):
        self.assertTrue(config.DefaultDatasetConfig().is_default())
        self.assertTrue(config.DatasetConfig().is_default())
        self.assertTrue(
            config.DatasetConfig(num_players=set(), game_ending=set())
            .is_default()
        )
        self.assertFalse(config.DatasetConfig(num_players={3}).is_default())
        self.assertFalse(
            config.DatasetConfig(game_ending={config.GameEnding.BankBroke})
            .is_default()
        )

    def test_default_config_takes_no_arguments(self):
        with self.assertRaises(TypeError):
            # noinspection PyArgumentList
            config.DefaultDatasetConfig(num_players={3})
        with self.assertRaises(TypeError):
            # noinspection PyArgumentList
            config.DefaultDatasetConfig(None, {config.GameEnding.BankBroke})

    def test_query_without_filters(self):
        self.assertEqual('', config.DefaultDatasetConfig().query())
        self.assertEqual(
            '', config.DatasetConfig(num_players=set()).query()
        )

    def test_suffix_order_is_fixed(self):
        class ReversedSet(set):
            # A set that iterates in reverse order of the enum values.
            def __iter__(self):
                return iter(sorted(super().__iter__(), reverse=True))

        endings = ReversedSet(config.GameEnding)
        conf = config.DatasetConfig(num_players=ReversedSet({5, 2}),
                                    game_ending=endings)
        self.assertEqual(
            '2p5p_NotFinished_BankBroke_PlayerGoesBankrupt_GameEndedManually',
            conf.suffix()
        )

    def test_suffix_unchanged_for_existing_names(self):
        # Sorting by value keeps the names datasets were created with.
        conf = config.DatasetConfig(game_ending={
            config.GameEnding.BankBroke, config.GameEnding.NotFinished
        })
        self.assertEqual('NotFinished_BankBroke', conf.suffix())

    def test_suffix_default(self):
        self.assertEqual(str(), config.DefaultDatasetConfig().suffix())

    def test_query(self):
        conf = config.DatasetConfig(
            game_ending={
                config.GameEnding.BankBroke,
                config.GameEnding.PlayerGoesBankrupt
            }
        )
        self.assertEqual(
            "game_ending in ['BankBroke', 'PlayerGoesBankrupt']", conf.query()
        )

        conf.num_players = {3}
        conf.game_ending = {config.GameEnding.BankBroke}
        self.assertEqual(
            "num_players in [3] and game_ending in ['BankBroke']", conf.query()
        )

    def test_from_cli(self):
        np = [2, 3]
        conf = config.DatasetConfig.from_cli(np=tuple(np), ge=tuple())
        self.assertEqual({2, 3}, conf.num_players)
        self.assertIsNone(conf.game_ending)

        ge = config.GameEnding.BankBroke
        conf = config.DatasetConfig.from_cli(np=tuple(), ge=tuple([ge]))
        self.assertIsNone(conf.num_players)
        self.assertEqual({ge}, conf.game_ending)

        conf = config.DatasetConfig.from_cli(np=None, ge=None)
        self.assertIsInstance(conf, config.DefaultDatasetConfig)

    def test_from_db(self):
        dataset_name = '1830_3p4p_BankBroke'
        conf = config.DatasetConfig.from_db(dataset_name)
        self.assertEqual({3, 4}, conf.num_players)
        self.assertEqual({config.GameEnding.BankBroke}, conf.game_ending)

        dataset_name = '1830_BankBroke_PlayerGoesBankrupt'
        conf = config.DatasetConfig.from_db(dataset_name)
        self.assertIsNone(conf.num_players)
        self.assertEqual(
            {config.GameEnding.BankBroke, config.GameEnding.PlayerGoesBankrupt},
            conf.game_ending
        )

