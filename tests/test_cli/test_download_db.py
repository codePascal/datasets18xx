#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tempfile
import unittest

from pathlib import Path
from unittest import mock

from click.testing import CliRunner

from datasets18xx import cli


class TestDownloadDb(unittest.TestCase):

    def setUp(self) -> None:
        self.runner = CliRunner()
        self.response = mock.sentinel.response

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_default_target(self, download, extract):
        download.return_value = self.response
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict('os.environ', {'DATABASE': tmp}):
                result = self.runner.invoke(cli.app, ['download-db'])
        self.assertEqual(0, result.exit_code, result.output)
        download.assert_called_once()
        extract.assert_called_once_with(self.response, Path(tmp))

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_out_option(self, download, extract):
        download.return_value = self.response
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).joinpath('db')
            result = self.runner.invoke(cli.app, ['download-db', '-o', out])
            self.assertEqual(0, result.exit_code, result.output)
            extract.assert_called_once_with(self.response, out)
            self.assertIn(out.as_posix(), result.output)
