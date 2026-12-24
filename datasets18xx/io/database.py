#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Database module

Module implements functions to download the database and provides a default
entry point to it.
"""
import os.path
import tarfile

from pathlib import Path

import requests

from tqdm import tqdm

TIMEOUT = (10, 300)
"""Connect and read timeout in seconds for the download."""

CHUNK_SIZE = 1024 * 1024
"""Size of the chunks the download is written in, in bytes."""

# tarfile extraction filters exist from Python 3.11.4 on.
_HAS_DATA_FILTER = hasattr(tarfile, 'data_filter')


def database() -> Path:
    """Read database exported as environment variable `DATABASE`.

    Returns:
        The exported database, or default is env variable is not set.
    """
    env = os.environ.get('DATABASE')
    return Path(env) if env else default_database()


def default_database() -> Path:
    """The default location of the database.

    Returns:
        The default location of the database.
    """
    return Path(os.path.expanduser('~')).joinpath('.database18xx')


def create_url() -> str:
    """Creates the URL to download database.

    The database is published as an asset of each records18xx release, the
    URL always points to the latest one.

    Returns:
        The url to the database of the latest records18xx release.
    """
    domain = 'github.com'
    user = 'codePascal'
    repo = 'records18xx'
    file = 'database.tar.gz'
    return f'https://{domain}/{user}/{repo}/releases/latest/download/{file}'


def download(url: str, file: Path, timeout=TIMEOUT) -> Path:
    """Download the database tarball to a file.

    The response is streamed to the file in chunks, so the tarball is never
    held in memory as a whole.

    Args:
        url: The URL from which to download the file.
        file: The file to write the tarball to.
        timeout: Connect and read timeout in seconds, see `requests.get`.

    Returns:
        The file the tarball was written to.

    Raises:
        requests.RequestException: If the download fails or times out.
    """
    with requests.get(url, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        total = int(response.headers.get('content-length', 0)) or None
        with open(file, 'wb') as f, tqdm(
                total=total, unit='B', unit_scale=True, unit_divisor=1024,
                desc=file.name
        ) as pbar:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                f.write(chunk)
                pbar.update(len(chunk))
    return file


def extract(archive: Path, out: Path) -> None:
    """Extract the database tarball to the target path.

    Extracting the database will overwrite existing files with the same name,
    processed data however will remain untouched. Members that would end up
    outside the target path, links pointing outside of it and special files
    are refused.

    Args:
        archive: The downloaded database tarball.
        out: The folder to extract database to.

    Raises:
        tarfile.TarError: If the archive is invalid or holds unsafe members.
    """
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, mode='r:gz') as tf:
        if _HAS_DATA_FILTER:
            tf.extractall(out, filter='data')
        else:
            _check_members(tf, out)
            tf.extractall(out)


def _check_members(tf: tarfile.TarFile, out: Path) -> None:
    # Fallback for Python versions without extraction filters: refuse
    # members outside the target, links and special files.
    root = out.resolve()
    for member in tf.getmembers():
        target = root.joinpath(member.name).resolve()
        if os.path.isabs(member.name) or not target.is_relative_to(root):
            raise tarfile.TarError(f'Unsafe path in archive: {member.name}')
        if not (member.isfile() or member.isdir()):
            raise tarfile.TarError(f'Unsupported member: {member.name}')
