#!/usr/bin/env python
# -*- coding: utf-8 -*-
import shutil
import tempfile
import unittest

from pathlib import Path

import pandas as pd
import transcripts18xx as trx

from datasets18xx.core import dataset, config

from tests import context

VALID_ID = 179003


class TestMakeUpdatesContext(unittest.TestCase):
    """The context must reflect the latest parsing results after make."""

    @classmethod
    def setUpClass(cls) -> None:
        # Work on a copy so that the checked-in resources stay untouched.
        cls._tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls._tmp.name)
        src = context.mocked_database().joinpath('1830')
        shutil.copytree(
            src, cls.db.joinpath('1830'),
            ignore=shutil.ignore_patterns('context.csv', 'metadata.json')
        )
        cls.make_dataset().make(force=True)
        cls.baseline = pd.read_csv(cls.context_path())

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def tearDown(self) -> None:
        # Restore the baseline context for the next test.
        self.baseline.to_csv(self.context_path(), index=False)

    @classmethod
    def make_dataset(cls) -> dataset.Dataset18xx:
        return dataset.Dataset18xx(
            cls.db, trx.Games.G1830, config.DefaultDatasetConfig()
        )

    @classmethod
    def context_path(cls) -> Path:
        return cls.db.joinpath('1830', 'context.csv')

    def tamper(self, game_id: int, **values) -> None:
        # Overwrite context values of a transcript as if parsed earlier.
        df = pd.read_csv(self.context_path())
        for key, value in values.items():
            df.loc[df.game_id == game_id, key] = value
        df.to_csv(self.context_path(), index=False)

    def row(self, df: pd.DataFrame, game_id: int) -> pd.Series:
        rows = df[df.game_id == game_id]
        self.assertEqual(1, len(rows))
        return rows.iloc[0]

    def test_retry_of_failed_transcript_updates_its_row(self):
        self.tamper(
            VALID_ID, valid=False, parse_result='Some old error', winner='x'
        )
        df = self.make_dataset().make()
        row = self.row(df, VALID_ID)
        self.assertTrue(row.valid)
        self.assertEqual('SUCCESS', row.parse_result)
        self.assertEqual(self.row(self.baseline, VALID_ID).winner, row.winner)
        self.assertEqual(len(self.baseline), len(df))

    def test_retry_keeps_rows_of_other_transcripts(self):
        self.tamper(VALID_ID, valid=False, parse_result='Some old error')
        df = self.make_dataset().make()
        others = df[df.game_id != VALID_ID].reset_index(drop=True)
        expected = self.baseline[self.baseline.game_id != VALID_ID]
        self.assertListEqual(
            expected.game_id.tolist(), others.game_id.tolist()
        )
        self.assertListEqual(expected.valid.tolist(), others.valid.tolist())

    def test_force_rebuilds_context(self):
        # A valid transcript is not retried without force, so the stale
        # value survives; with force it must be replaced.
        self.tamper(VALID_ID, winner='stale')
        df = self.make_dataset().make()
        self.assertEqual('stale', self.row(df, VALID_ID).winner)

        df = self.make_dataset().make(force=True)
        self.assertEqual(
            self.row(self.baseline, VALID_ID).winner,
            self.row(df, VALID_ID).winner
        )
        on_disk = pd.read_csv(self.context_path())
        self.assertEqual(
            self.row(self.baseline, VALID_ID).winner,
            self.row(on_disk, VALID_ID).winner
        )

    def test_new_transcript_is_added(self):
        df = pd.read_csv(self.context_path())
        df[df.game_id != VALID_ID].to_csv(self.context_path(), index=False)

        df = self.make_dataset().make()
        self.assertEqual(len(self.baseline), len(df))
        self.assertTrue(self.row(df, VALID_ID).valid)
        self.assertListEqual(sorted(df.raw.tolist()), df.raw.tolist())

    def test_inspect_reflects_update(self):
        self.tamper(VALID_ID, valid=False, parse_result='Some old error')
        ds = self.make_dataset()
        self.assertEqual(13, ds.inspect()['valid'])
        ds.make()
        self.assertEqual(14, ds.inspect()['valid'])
