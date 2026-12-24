#!/usr/bin/env python
"""Check that requirements.txt matches an export of poetry.lock.

Usage: check_requirements.py EXPORTED COMMITTED

Both files are compared as requirements, not as text: the same pin can be
exported with differently written but equivalent environment markers, so
markers are compared by evaluating them for every supported Python version.
"""
import sys

from pathlib import Path

from packaging.requirements import Requirement

PYTHON_VERSIONS = ('3.11', '3.12', '3.13', '3.14')


def requirements(path: Path) -> dict:
    """Map each requirement name to its pin and where its marker holds."""
    result = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        req = Requirement(line)
        applies = tuple(
            req.marker is None or req.marker.evaluate(
                {'python_version': v, 'python_full_version': v + '.0'}
            )
            for v in PYTHON_VERSIONS
        )
        result[req.name.lower()] = (str(req.specifier), req.url, applies)
    return result


def main() -> int:
    """Compare the files and print the differences."""
    exported, committed = (requirements(Path(p)) for p in sys.argv[1:3])
    differ = sorted(
        name for name in exported.keys() | committed.keys()
        if exported.get(name) != committed.get(name)
    )
    for name in differ:
        print(f'{name}: poetry.lock has {exported.get(name)}, '
              f'requirements.txt has {committed.get(name)}')
    if differ:
        print('requirements.txt is out of date: export it again from '
              'poetry.lock, see CONTRIBUTING.md.')
        return 1
    print('requirements.txt matches poetry.lock.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
