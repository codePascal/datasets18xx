# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [unreleased] - yyyy-mm-dd

### Added

### Changed

- `make` without `--force` also parses transcripts that are not part of the
  context yet, e.g. new records after `dsx download-db` (#6).
- `DatasetConfig` raises `TypeError` instead of `AttributeError` or
  `ValueError` for filters of the wrong type (#9).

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
- `DatasetConfig` rejects sets that mix valid and invalid values, and numbers
  of players outside 2 to 6; `dsx -n` checks the range too (#9).

## [1.0.1] - 2025-12-10

### Fixed

- Fixed format of database return value to `Path`.

## [1.0.0] - 2025-11-17

### Added

- Initial version of datasets18xx.
