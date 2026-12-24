#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Multiprocessing pool executor

Module implements functionality to run a pool executor.
"""
import functools
import logging
import multiprocessing as mp
import os

from tqdm import tqdm

logger = logging.getLogger(__name__)


def default_processes() -> int:
    """Number of worker processes used by default.

    Returns:
        The number of CPUs available to this process minus one, at least one.
    """
    count_cpus = getattr(os, 'process_cpu_count', os.cpu_count)
    return max(1, (count_cpus() or 1) - 1)


def _indexed(target, indexed_item: tuple) -> tuple:
    # Call target on an item and return the result with the item's index,
    # so results that arrive in completion order can be put back in order.
    index, item = indexed_item
    return index, target(item)


def _mp_context():
    # Use the forkserver start method where available. Forking the
    # (possibly multi-threaded) parent directly may deadlock the children,
    # and Python warns about it since 3.12. Windows only supports spawn.
    methods = mp.get_all_start_methods()
    return mp.get_context('forkserver' if 'forkserver' in methods else 'spawn')


class PoolRunner:
    """PoolRunner

    Class implements a pool executor to run a function on a given list of items.

    Note that this is not race-condition proof. Hence, calling a function that
    writes to a common object, this method will fail.

    The target and the items are sent to the worker processes, so they must
    be picklable: use module-level functions (or `functools.partial` of
    them), not bound methods of large objects or lambdas. Workers start in
    fresh processes, so scripts using this must guard their entry point with
    `if __name__ == '__main__':`.

    Args:
        target: The function to be executed.
        items: The arguments to invoke the function.
        processes: Number of worker processes, see `default_processes`.
    """

    def __init__(self, target, items, processes: int | None = None):
        self.target = target
        self.items = items
        self.processes = processes or default_processes()

    def run(self) -> list:
        """Run the pool executor.

        The progress bar counts finished items in any order, so a slow item
        does not hold it back while the others complete. The worker processes
        are terminated when this returns, also if the target raises; the
        exception is then re-raised.

        Returns:
            The results gathered from the processes, in order of the items.
        """
        if not self.items:
            return []
        processes = min(self.processes, len(self.items))
        results = [None] * len(self.items)
        call = functools.partial(_indexed, self.target)
        with _mp_context().Pool(processes=processes) as pool, \
                tqdm(total=len(self.items)) as pbar:
            for index, res in pool.imap_unordered(call, enumerate(self.items)):
                results[index] = res
                pbar.update()
        return results
