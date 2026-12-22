# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased] - yyyy-mm-dd

### Added

- `CONTRIBUTING.md` and a pull request template. Changes should be discussed
  in an issue before opening a pull request.
- `SECURITY.md` with the supported versions and how to report a vulnerability
  privately.
- Dependabot version updates for the Python dependencies and GitHub Actions.

### Changed

- CI runs on pushes and pull requests, tests Python 3.11 to 3.13 with the
  locked pandas and pandas 3, reports coverage, runs pylint with a required
  score of 10 and checks that the installed wheel's `dsx` command makes and
  inspects a dataset. GitHub Actions are pinned to full commit SHAs (#29).
- Code quality: the remaining pylint messages are resolved or explicitly
  justified.
- README and installation docs: install URLs in the standard form
  (`git+https://github.com/...`), which also works with pip, a pip install
  command, the supported Python version, `make_dataset` in the example
  instead of `Dataset18xx` without database, and the default database path
  `~/.database18xx` in the example output (#17).
- `make` without `--force` also parses transcripts that are not part of the
  context yet, e.g. new records after `dsx download-db` (#6).

### Removed

### Fixed

- `dsx download-db` no longer crashes with a `TypeError`; added option
  `-o/--out` to choose the target directory (#5).
- `make` now updates `context.csv` with the results of re-parsed transcripts,
  so `inspect`, `subset` and `load` no longer use stale results (#6).
- `make_dataset` called without a config now uses a `DefaultDatasetConfig`
  instance instead of the class, which raised a `TypeError` (#7).
- Filtering the context with a config without filters returns all
  transcripts instead of raising a `ValueError` (#8).

## [1.0.1] - 2025-12-10

### Fixed

- Fixed format of database return value to `Path`.

## [1.0.0] - 2025-11-17

### Added

- Initial version of datasets18xx.
