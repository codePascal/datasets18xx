#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tarfile
import tempfile
import unittest

from pathlib import Path
from unittest import mock

import requests

from click.testing import CliRunner

from datasets18xx import cli


class TestDownloadDb(unittest.TestCase):

    def setUp(self) -> None:
        self.runner = CliRunner()

    @staticmethod
    def fake_download(url, file):
        # Mimic a successful download into the given file.
        del url
        file.write_bytes(b'')
        return file

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_default_target(self, download, extract):
        download.side_effect = self.fake_download
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict('os.environ', {'DATABASE': tmp}):
                result = self.runner.invoke(cli.app, ['download-db'])
        self.assertEqual(0, result.exit_code, result.output)
        download.assert_called_once()
        archive, out = extract.call_args.args
        self.assertEqual('database.tar.gz', archive.name)
        self.assertEqual(Path(tmp), out)

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_out_option(self, download, extract):
        download.side_effect = self.fake_download
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).joinpath('db')
            result = self.runner.invoke(cli.app, ['download-db', '-o', out])
            self.assertEqual(0, result.exit_code, result.output)
            self.assertEqual(out, extract.call_args.args[1])
            self.assertIn(out.as_posix(), result.output)

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_temporary_archive_is_removed(self, download, extract):
        download.side_effect = self.fake_download
        with tempfile.TemporaryDirectory() as tmp:
            self.runner.invoke(cli.app, ['download-db', '-o', tmp])
        archive = extract.call_args.args[0]
        self.assertFalse(archive.exists())

    @mock.patch('datasets18xx.cli.database.download')
    def test_download_error(self, download):
        download.side_effect = requests.ConnectionError('no network')
        with tempfile.TemporaryDirectory() as tmp:
            result = self.runner.invoke(cli.app, ['download-db', '-o', tmp])
        self.assertEqual(1, result.exit_code)
        self.assertIn('Download failed: no network', result.output)

    @mock.patch('datasets18xx.cli.database.extract')
    @mock.patch('datasets18xx.cli.database.download')
    def test_extract_error(self, download, extract):
        download.side_effect = self.fake_download
        extract.side_effect = tarfile.TarError('unsafe')
        with tempfile.TemporaryDirectory() as tmp:
            result = self.runner.invoke(cli.app, ['download-db', '-o', tmp])
        self.assertEqual(1, result.exit_code)
        self.assertIn('Extraction failed: unsafe', result.output)
