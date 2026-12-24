#!/usr/bin/env python
# -*- coding: utf-8 -*-
import shutil
import tempfile
import unittest

from pathlib import Path, PurePosixPath

import pandas as pd

from datasets18xx.core import context_manager

from tests import context

VALID_ID = 179003


class TestRelativeContextPaths(unittest.TestCase):
    """context.csv stores paths relative to the dataset root (#3)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.db = context.temporary_database(cls.addClassCleanup)
        cls.ds = context.mocked_dataset(cls.db)
        cls.ds.make(force=True)

    def stored(self, root: Path) -> pd.DataFrame:
        return pd.read_csv(root.joinpath('context.csv'))

    def test_stored_relative(self):
        df = self.stored(self.ds.root)
        for col in context_manager.PATH_COLUMNS:
            with self.subTest(col=col):
                for path in df[col]:
                    self.assertFalse(PurePosixPath(path).is_absolute(), path)
        row = df[df.game_id == VALID_ID].iloc[0]
        self.assertEqual('1830_179003/1830_179003.txt', row.raw)
        self.assertEqual(
            '1830_179003/1830_179003_metadata.json', row.meta_path
        )

    def test_in_memory_absolute(self):
        df = context.mocked_dataset(self.db).context()
        for path in df.raw:
            self.assertTrue(Path(path).exists(), path)
            self.assertTrue(Path(path).is_relative_to(self.ds.root), path)

    def test_moved_dataset_loads(self):
        with tempfile.TemporaryDirectory() as tmp:
            moved_db = Path(tmp).joinpath('elsewhere')
            shutil.copytree(self.db, moved_db)
            moved = context.mocked_dataset(moved_db)

            ctx = moved.load(VALID_ID)
            self.assertEqual(moved.root, ctx.raw.parent.parent)
            self.assertFalse(ctx.result().empty)

            for path in moved.context().raw:
                self.assertTrue(Path(path).is_relative_to(moved.root), path)
            self.assertEqual(15, moved.inspect()['valid'])

    def test_absolute_paths_still_read(self):
        # Context files written by older versions hold absolute paths.
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp)
            shutil.copytree(self.db.joinpath('1830'), db.joinpath('1830'))
            path = db.joinpath('1830', 'context.csv')
            df = pd.read_csv(path)
            for col in context_manager.PATH_COLUMNS:
                df[col] = [
                    db.joinpath('1830', p).as_posix() for p in df[col]
                ]
            df.to_csv(path, index=False)

            ds = context.mocked_dataset(db)
            self.assertListEqual(df.raw.tolist(), ds.context().raw.tolist())
            self.assertFalse(ds.load(VALID_ID).result().empty)

            # Writing the context again stores relative paths.
            ds.make()
            self.assertEqual(
                '1830_179003/1830_179003.txt',
                self.stored(ds.root).query(f'game_id == {VALID_ID}').raw.iloc[0]
            )
