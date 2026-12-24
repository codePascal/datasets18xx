#!/usr/bin/env python
# -*- coding: utf-8 -*-
import io
import tarfile
import tempfile
import unittest
import warnings

from pathlib import Path
from unittest import mock

import requests

from datasets18xx.io import database


def add_file(tf: tarfile.TarFile, name: str, data: bytes = b'data') -> None:
    info = tarfile.TarInfo(name)
    info.size = len(data)
    tf.addfile(info, io.BytesIO(data))


def add_symlink(tf: tarfile.TarFile, name: str, target: str) -> None:
    info = tarfile.TarInfo(name)
    info.type = tarfile.SYMTYPE
    info.linkname = target
    tf.addfile(info)


class TestExtract(unittest.TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.archive = self.tmp.joinpath('database.tar.gz')
        self.out = self.tmp.joinpath('db')

    def make_archive(self, *members) -> None:
        with tarfile.open(self.archive, 'w:gz') as tf:
            for add, *args in members:
                add(tf, *args)

    def assert_nothing_outside(self) -> None:
        names = {p.name for p in self.tmp.iterdir()}
        self.assertSetEqual({'database.tar.gz', 'db'}, names)

    def test_extract(self):
        self.make_archive(
            (add_file, '1830/1830_1/1830_1.txt', b'transcript'),
            (add_file, '1889/1889_2/1889_2.txt'),
        )
        database.extract(self.archive, self.out)
        self.assertEqual(
            b'transcript',
            self.out.joinpath('1830/1830_1/1830_1.txt').read_bytes()
        )
        self.assertTrue(self.out.joinpath('1889/1889_2/1889_2.txt').exists())

    def test_extract_keeps_processed_files(self):
        processed = self.out.joinpath('1830', 'context.csv')
        processed.parent.mkdir(parents=True)
        processed.write_text('keep')
        self.make_archive((add_file, '1830/1830_1/1830_1.txt'),)
        database.extract(self.archive, self.out)
        self.assertEqual('keep', processed.read_text())

    def test_refuses_parent_path(self):
        self.make_archive((add_file, '../evil.txt'),)
        with self.assertRaises(tarfile.TarError):
            database.extract(self.archive, self.out)
        self.assert_nothing_outside()

    def test_absolute_path_stays_inside(self):
        target = self.tmp.joinpath('evil.txt')
        self.make_archive((add_file, str(target)),)
        try:
            database.extract(self.archive, self.out)
        except tarfile.TarError:
            pass  # Refusing is fine as well.
        self.assertFalse(target.exists())
        self.assert_nothing_outside()

    def test_refuses_symlink_outside(self):
        self.make_archive((add_symlink, 'link', '../../etc'),)
        with self.assertRaises(tarfile.TarError):
            database.extract(self.archive, self.out)

    def test_fallback_without_data_filter(self):
        # Simulates Python < 3.11.4; newer versions warn about the missing
        # filter, which the fallback can't pass there.
        with mock.patch.object(database, '_HAS_DATA_FILTER', False), \
                warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            self.make_archive((add_file, '1830/1830_1/1830_1.txt'),)
            database.extract(self.archive, self.out)
            self.assertTrue(
                self.out.joinpath('1830/1830_1/1830_1.txt').exists()
            )
            for member in ((add_file, '../evil.txt'),
                           (add_file, str(self.tmp.joinpath('evil.txt'))),
                           (add_symlink, 'link', '../../etc')):
                with self.subTest(member=member[1:]):
                    self.make_archive(member)
                    with self.assertRaises(tarfile.TarError):
                        database.extract(self.archive, self.out)
            self.assert_nothing_outside()


class TestCreateUrl(unittest.TestCase):

    def test_latest_release(self):
        self.assertEqual(
            'https://github.com/codePascal/records18xx'
            '/releases/latest/download/database.tar.gz',
            database.create_url()
        )


class TestDownload(unittest.TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.file = Path(self._tmp.name).joinpath('database.tar.gz')

    @staticmethod
    def response(chunks, status=200):
        resp = mock.MagicMock()
        resp.__enter__.return_value = resp
        resp.headers = {'content-length': str(sum(map(len, chunks)))}
        resp.iter_content.return_value = iter(chunks)
        if status >= 400:
            resp.raise_for_status.side_effect = requests.HTTPError(status)
        return resp

    @mock.patch('datasets18xx.io.database.requests.get')
    def test_streams_to_file(self, get):
        get.return_value = self.response([b'abc', b'def'])
        result = database.download('https://example.com/db', self.file)
        self.assertEqual(self.file, result)
        self.assertEqual(b'abcdef', self.file.read_bytes())
        get.assert_called_once_with(
            'https://example.com/db', stream=True, timeout=database.TIMEOUT
        )

    @mock.patch('datasets18xx.io.database.requests.get')
    def test_http_error(self, get):
        get.return_value = self.response([], status=404)
        with self.assertRaises(requests.HTTPError):
            database.download('https://example.com/db', self.file)
        self.assertFalse(self.file.exists())

    def test_timeout_is_set(self):
        connect, read = database.TIMEOUT
        self.assertGreater(connect, 0)
        self.assertGreater(read, 0)


class TestDatabasePath(unittest.TestCase):

    def test_env_variable(self):
        with mock.patch.dict('os.environ', {'DATABASE': '/some/db'}):
            self.assertEqual(Path('/some/db'), database.database())

    def test_default(self):
        with mock.patch.dict('os.environ', {}, clear=True):
            self.assertEqual(
                database.default_database(), database.database()
            )
