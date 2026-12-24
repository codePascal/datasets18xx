#!/usr/bin/env python
# -*- coding: utf-8 -*-
import multiprocessing as mp
import os
import unittest

from unittest import mock

from datasets18xx.utils import pooling


def square(x: int) -> int:
    return x * x


def fail_on_three(x: int) -> int:
    if x == 3:
        raise ValueError('three')
    return x


def worker_pid(_) -> int:
    return os.getpid()


class TestDefaultProcesses(unittest.TestCase):

    def test_single_cpu(self):
        with mock.patch.object(pooling.os, 'process_cpu_count',
                               return_value=1, create=True), \
                mock.patch.object(pooling.os, 'cpu_count', return_value=1):
            self.assertEqual(1, pooling.default_processes())

    def test_unknown_cpu_count(self):
        with mock.patch.object(pooling.os, 'process_cpu_count',
                               return_value=None, create=True), \
                mock.patch.object(pooling.os, 'cpu_count', return_value=None):
            self.assertEqual(1, pooling.default_processes())

    def test_many_cpus(self):
        with mock.patch.object(pooling.os, 'process_cpu_count',
                               return_value=8, create=True), \
                mock.patch.object(pooling.os, 'cpu_count', return_value=8):
            self.assertEqual(7, pooling.default_processes())


class TestPoolRunner(unittest.TestCase):

    def tearDown(self) -> None:
        self.assertListEqual([], mp.active_children())

    def test_results_in_order(self):
        runner = pooling.PoolRunner(square, list(range(10)))
        self.assertListEqual([x * x for x in range(10)], runner.run())

    def test_single_cpu(self):
        with mock.patch.object(pooling, 'default_processes', return_value=1):
            runner = pooling.PoolRunner(worker_pid, list(range(4)))
            self.assertEqual(1, runner.processes)
            self.assertEqual(1, len(set(runner.run())))

    def test_processes_limited_to_items(self):
        runner = pooling.PoolRunner(worker_pid, [1], processes=4)
        self.assertEqual(1, len(runner.run()))

    def test_empty(self):
        self.assertListEqual([], pooling.PoolRunner(square, []).run())

    def test_exception_is_raised_and_workers_stop(self):
        runner = pooling.PoolRunner(fail_on_three, list(range(6)))
        with self.assertRaises(ValueError):
            runner.run()
        # tearDown checks that no worker process is left.

    def test_workers_are_separate_processes(self):
        pids = pooling.PoolRunner(worker_pid, list(range(4))).run()
        self.assertNotIn(os.getpid(), pids)
