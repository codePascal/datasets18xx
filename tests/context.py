#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Shared test helpers.

Tests that make, prune or subset a dataset work on a temporary copy of the
test database, so the checked-in resources stay untouched.
"""
import shutil
import tempfile

from collections.abc import Callable
from pathlib import Path

from datasets18xx.core import dataset, config

RESOURCES = Path(__file__).parent.joinpath('resources')


def mocked_database() -> Path:
    """The checked-in test database. Only read from it in tests."""
    return RESOURCES


def copy_database(target: Path) -> Path:
    """Copy the test database to target.

    Generated files (context and metadata of the dataset) are left out, the
    raw transcripts and their parsed results are copied.

    Returns:
        The target, i.e. the root of the copied database.
    """
    shutil.copytree(
        RESOURCES.joinpath('1830'), target.joinpath('1830'),
        ignore=shutil.ignore_patterns('context.csv', 'metadata.json')
    )
    return target


def temporary_database(add_cleanup: Callable) -> Path:
    """Copy the test database to a new temporary directory.

    Args:
        add_cleanup: Registers the removal of the directory, e.g. a test's
            `self.addCleanup` or a test class' `cls.addClassCleanup`.

    Returns:
        The root of the copied database.
    """
    tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
    add_cleanup(tmp.cleanup)
    return copy_database(Path(tmp.name))


def mocked_dataset(db: Path) -> dataset.Dataset18xx:
    """The full 1830 dataset of the database at db."""
    return dataset.Dataset18xx(
        db, dataset.trx.Games.G1830, config.DefaultDatasetConfig()
    )
