Contributing
============

Thank you for your interest in contributing to datasets18xx! This guide
explains how to propose a change and what a pull request needs to be merged.

Before you start: talk to us first
----------------------------------

**Please comment on an existing issue, or open a new one, before you start
working on a change.** Wait for a reply before opening a pull request.

This helps to:

* avoid duplicate work, e.g. when someone is already working on the issue,
* agree on the approach before you invest time,
* keep pull requests small and focused.

Issues that are assigned to someone are already being worked on. Pull requests
without prior discussion may be closed, even if they are well done.

Small fixes such as typos in the documentation are welcome without an issue.

Changes to how transcripts are parsed belong to
[transcripts18xx](https://github.com/codePascal/transcripts18xx), which
datasets18xx uses.

Reporting bugs and requesting features
--------------------------------------

Use the [issue templates](https://github.com/codePascal/datasets18xx/issues/new/choose).
For bugs, please include a minimal example to reproduce the problem, e.g. the
dataset configuration, the game type and the command you ran.
Please remove or replace player names you do not want to share.

Development setup
-----------------

Python 3.11 or newer and [Poetry](https://python-poetry.org/) 2 are required.

```shell
git clone https://github.com/codePascal/datasets18xx.git
cd datasets18xx
poetry install
```

This installs the package with its development tools (pytest, coverage,
pylint and Sphinx) in the versions locked in `poetry.lock`.

Making a change
---------------

1. Fork the repository and create a branch from `main`.
2. Make your change and add or update tests for it.
3. Run the checks below.
4. Add an entry to `CHANGELOG.md` under `[unreleased]`, in the matching
   section (`Added`, `Changed`, `Removed` or `Fixed`), referencing the issue,
   e.g. `(#42)`. Entries within a section are not separated by empty lines.
5. Open a pull request against `main` and link the issue, e.g.
   `Fixes #42`.

### Checks

Run the tests:

```shell
poetry run pytest
```

Run the tests with a coverage report:

```shell
poetry run python run_all_tests.py --coverage
```

Lint the code; the score must be 10/10:

```shell
poetry run pylint datasets18xx --fail-under=10
```

If you changed the documentation, build it and check for warnings:

```shell
poetry run sphinx-build -W docs/source docs/build
```

The tests only read `tests/resources`; tests that make a dataset work on a
temporary copy of it.

### Updating dependencies

`requirements.txt` is generated from `poetry.lock` by the
[poetry-auto-export](https://pypi.org/project/poetry-auto-export/) plugin,
on every `poetry lock`, `add`, `remove` and `update`. Install the plugin once,
in the version CI uses:

```shell
poetry self add poetry-auto-export==0.4.4 poetry-plugin-export==1.10.2
```

Then change `pyproject.toml` and update the lock file, and commit
`pyproject.toml`, `poetry.lock` and `requirements.txt` together:

```shell
poetry lock
```

CI runs `poetry lock` again and fails if `poetry.lock` or `requirements.txt`
changes, i.e. if one of them is out of date.

The documentation tools in `docs/requirements.txt` are pinned to the same
versions as in `poetry.lock`; update them together.

### Pull request requirements

`main` is protected. A pull request can only be merged when:

* the `ci-ok` check passes. It succeeds only if all CI jobs succeed: tests
  on Python 3.11 to 3.13 with the locked pandas version and with pandas 3,
  pylint with a score of 10, checks that `poetry.lock` and
  `requirements.txt` are up to date, and a check that the built package
  installs and makes a dataset with `dsx`,
* the branch is up to date with `main`.

Please describe any change to the datasets (context, metadata, folder names),
the Python API or the command line interface in the pull request.

Code style
----------

* Follow the existing style: [PEP 8](https://peps.python.org/pep-0008/),
  lines of preferably at most 79 characters (pylint allows up to 100), type
  hints and Google style docstrings for public classes and functions.
* Keep player names anonymized in all output.

License
-------

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE) of this project.
