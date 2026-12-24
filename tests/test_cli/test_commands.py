#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json
import shutil
import unittest

from unittest import mock

from click.testing import CliRunner

from datasets18xx import cli

from tests import context

VALID_ID = 179003
INVALID_ID = 179295  # Fails to parse: "No players found".


class TestCommands(unittest.TestCase):
    """Run the dataset commands on a copy of the test data."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.db = context.temporary_database(cls.addClassCleanup)
        cls.env = mock.patch.dict('os.environ', {'DATABASE': str(cls.db)})
        cls.env.start()
        cls.runner = CliRunner()
        cls.make_result = cls.runner.invoke(
            cli.app, ['make', '-g', 'G1830', '--force']
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.env.stop()

    def invoke(self, *args):
        result = self.runner.invoke(cli.app, list(args))
        self.assertIsNone(result.exception, result.output)
        return result

    def assert_cli_error(self, message, *args):
        result = self.runner.invoke(cli.app, list(args))
        self.assertEqual(1, result.exit_code, result.output)
        self.assertEqual('', result.stdout)
        self.assertIn(f'Error: {message}', result.stderr)

    def test_make(self):
        self.assertEqual(0, self.make_result.exit_code,
                         self.make_result.output)
        self.assertIn('raw', self.make_result.output)
        self.assertTrue(self.db.joinpath('1830', 'context.csv').exists())

    def test_make_again_without_force(self):
        result = self.invoke('make', '-g', 'G1830')
        self.assertEqual(0, result.exit_code)
        self.assertIn('raw', result.output)

    def test_inspect(self):
        result = self.invoke('inspect', '-g', 'G1830')
        snapshot = json.loads(result.stdout)
        self.assertEqual(20, snapshot['size'])
        self.assertEqual(14, snapshot['valid'])
        self.assertIn('debug', snapshot)
        self.assertTrue(self.db.joinpath('1830', 'metadata.json').exists())

    def test_inspect_missing_dataset(self):
        self.assert_cli_error('Dataset does not exist', 'inspect', '-g', 'G1830', '-n', '2')

    def test_subset(self):
        target = self.db.joinpath('1830_3p4p_BankBroke')
        self.addCleanup(shutil.rmtree, target, ignore_errors=True)
        result = self.invoke(
            'subset', '-g', 'G1830', '-n', '3', '-n', '4', '-e', 'BankBroke'
        )
        snapshot = json.loads(result.stdout)
        self.assertEqual(6, snapshot['size'])
        self.assertEqual({'4': 3, '3': 2}, snapshot['num_players'])
        self.assertTrue(target.exists())

        self.assert_cli_error(
            'Dataset already exists',
            'subset', '-g', 'G1830', '-n', '3', '-n', '4', '-e', 'BankBroke'
        )

    def test_load(self):
        result = self.invoke('load', '-g', 'G1830', '-i', str(VALID_ID))
        self.assertIn(f'"game_id": {VALID_ID}', result.output)
        self.assertIn('"parse_result": "SUCCESS"', result.output)

    def test_load_invalid_game(self):
        for game_id in (INVALID_ID, 1):
            with self.subTest(game_id=game_id):
                self.assert_cli_error(
                    f'Game ID {game_id} does not exist or is invalid',
                    'load', '-g', 'G1830', '-i', str(game_id)
                )

    def test_rejects_players_outside_range(self):
        for command in ('make', 'inspect', 'subset', 'load'):
            for players in ('1', '7'):
                with self.subTest(command=command, players=players):
                    result = self.runner.invoke(cli.app, [command, '-n', players])
                    self.assertEqual(2, result.exit_code, result.output)
                    self.assertEqual('', result.stdout)
                    self.assertIn('is not in the range', result.stderr)
