#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path

from tests import context

VALID_ID = 179003
INVALID_ID = 179295  # Fails to parse: "No players found".


class TestMakeOutput(unittest.TestCase):
    """Check the console output of `dsx make`.

    Runs the command in a separate process: the parser logs in the worker
    processes, whose output `CliRunner` does not capture.
    """

    def make(self, *game_ids: int) -> subprocess.CompletedProcess:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for game_id in game_ids:
            name = f'1830_{game_id}'
            target = Path(tmp.name).joinpath('1830', name)
            target.mkdir(parents=True)
            shutil.copy(
                context.RESOURCES.joinpath('1830', name, f'{name}.txt'), target
            )
        return subprocess.run(
            [sys.executable, '-m', 'datasets18xx.cli', 'make', '-g', 'G1830'],
            cwd=context.RESOURCES.parents[1],
            env={**os.environ, 'DATABASE': tmp.name},
            capture_output=True, encoding='utf-8', check=True
        )

    def test_failed_transcripts_are_summarized(self):
        result = self.make(VALID_ID, INVALID_ID)
        self.assertEqual(
            '1 of 2 transcripts failed to parse, see `dsx inspect`.',
            result.stdout.splitlines()[-1]
        )
        self.assertIn('2/2', result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertNotIn('Failed to parse', result.stderr)

    def test_no_summary_without_failures(self):
        result = self.make(VALID_ID)
        self.assertNotIn('failed to parse', result.stdout)


if __name__ == '__main__':
    unittest.main()
