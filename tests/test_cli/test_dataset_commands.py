#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Exercise the dataset CLI without accessing a database."""
import unittest
from unittest import mock

import click
from click.testing import CliRunner

from datasets18xx import cli


class TestDatasetCommands(unittest.TestCase):
    commands = ('make', 'inspect', 'subset', 'load')

    def setUp(self):
        self.runner = CliRunner()

    @mock.patch.object(cli.pipeline, 'make_dataset')
    def test_io_error(self, make_dataset):
        make_dataset.side_effect = IOError('dataset unavailable')
        for command in self.commands:
            with self.subTest(command=command):
                result = self.runner.invoke(cli.app, [command])
                self.assertEqual(1, result.exit_code)
                self.assertEqual('', result.stdout)
                self.assertEqual('Error: dataset unavailable\n', result.stderr)

    @mock.patch.object(cli.pipeline, 'make_dataset')
    def test_load_value_error(self, make_dataset):
        make_dataset.return_value.load.side_effect = ValueError('unknown game')
        result = self.runner.invoke(cli.app, ['load', '-i', '42'])
        self.assertEqual(1, result.exit_code)
        self.assertEqual('', result.stdout)
        self.assertEqual('Error: unknown game\n', result.stderr)

    @mock.patch.object(cli.pipeline, 'make_dataset')
    def test_interrupt(self, make_dataset):
        make_dataset.return_value.make.side_effect = KeyboardInterrupt()
        result = self.runner.invoke(cli.app, ['make'])
        self.assertEqual(1, result.exit_code)
        self.assertEqual('', result.stdout)
        self.assertEqual('Aborted!\n', result.stderr)
        result = self.runner.invoke(cli.app, ['make'], standalone_mode=False)
        self.assertIsInstance(result.exception, click.Abort)

    def test_shared_options_in_help(self):
        for command in self.commands:
            with self.subTest(command=command):
                result = self.runner.invoke(cli.app, [command, '--help'])
                self.assertEqual(0, result.exit_code, result.output)
                for option in ('-g, --game', '-n, --num_players', '-e, --game_ending'):
                    self.assertIn(option, result.stdout)

    @mock.patch.object(cli.pipeline, 'make_dataset')
    def test_inspect_with_filters(self, make_dataset):
        make_dataset.return_value.inspect.return_value = {'count': 2}
        result = self.runner.invoke(cli.app, [
            'inspect', '-g', 'G1830', '-n', '3', '-n', '4', '-e', 'BankBroke',
        ])
        self.assertEqual(0, result.exit_code, result.output)
        self.assertEqual('', result.stderr)
        self.assertEqual('{\n  "count": 2\n}\n', result.stdout)
        game, conf = make_dataset.call_args.args
        self.assertEqual(cli.trx.Games.G1830, game)
        self.assertEqual({3, 4}, conf.num_players)
        self.assertEqual({cli.pipeline.GameEnding.BankBroke}, conf.game_ending)
