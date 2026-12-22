#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Multiprocessing file handler

Source: https://gist.github.com/JesseBuesking/10674086
"""
import multiprocessing
import threading
import logging
import sys
import traceback

from logging.handlers import RotatingFileHandler


class MultiProcessingFileHandler(logging.Handler):
    """MultiProcessingFileHandler

    Logging handler that sends records from several processes through a
    queue to one rotating file handler. Currently unused, see BACKLOG.md.

    Args:
        name: The log file.
        mode: The file mode.
        maxsize: The maximum file size in bytes before rotating.
        rotate: The number of rotated files to keep.
    """

    def __init__(self, name, mode, maxsize, rotate):
        logging.Handler.__init__(self)

        self._handler = RotatingFileHandler(name, mode, maxsize, rotate)
        self.queue = multiprocessing.Queue(-1)

        t = threading.Thread(target=self._receive, name=name)
        t.daemon = True
        t.start()

    def setFormatter(self, fmt):
        logging.Handler.setFormatter(self, fmt)
        self._handler.setFormatter(fmt)

    def _receive(self):
        while True:
            try:
                record = self.queue.get()
                self._handler.emit(record)
            except (EOFError, OSError):
                break
            except Exception:  # pylint: disable=broad-exception-caught
                # The receiver thread must keep running for other records.
                traceback.print_exc(file=sys.stderr)

    def _format_record(self, record):
        # Ensure that exc_info and args have been stringified. Removes any
        # chance of un-pickleable things inside and possibly reduces message
        # size sent over the pipe.
        if record.args:
            record.msg = record.msg % record.args
            record.args = None
        if record.exc_info:
            dummy = self.format(record)
            record.exc_info = None
        return record

    def _send(self, s):
        self.queue.put_nowait(s)

    def emit(self, record):
        try:
            s = self._format_record(record)
            self._send(s)
        except Exception:  # pylint: disable=broad-exception-caught
            # Logging must not raise, see logging.Handler.handleError.
            self.handleError(record)

    def close(self):
        self._handler.close()
        logging.Handler.close(self)
