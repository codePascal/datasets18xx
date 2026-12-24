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
- Dependabot version and security updates for the Python dependencies and
  GitHub Actions, grouped into one pull request per month and ecosystem.

### Changed

- CI (`.github/workflows/ci.yml`, following the template of
  `codePascal/infra`) runs on pull requests and on pushes to `main`. It tests
  Python 3.11 to 3.13 with the locked pandas and pandas 3, reports coverage,
  runs pylint with a required score of 10, checks that `poetry.lock` and
  `requirements.txt` are up to date, and checks that the installed wheel's
  `dsx` command makes and inspects a dataset. The tools are installed from
  `poetry.lock`, GitHub Actions are pinned to full commit SHAs, and a final
  `ci-ok` job is the only check the branch protection requires (#29).
- Code quality: the remaining pylint messages are resolved or explicitly
  justified.
- README and installation docs: install URLs in the standard form
  (`git+https://github.com/...`), which also works with pip, a pip install
  command, the supported Python version, `make_dataset` in the example
  instead of `Dataset18xx` without database, and the default database path
  `~/.database18xx` in the example output (#17).
- `make` without `--force` also parses transcripts that are not part of the
  context yet, e.g. new records after `dsx download-db` (#6).
- `DatasetConfig` raises `TypeError` instead of `AttributeError` or
  `ValueError` for filters of the wrong type (#9).
- `DefaultDatasetConfig` takes no arguments. Whether a config describes the
  full dataset is checked with the new `DatasetConfig.is_default()`, so a
  `DatasetConfig()` without filters is accepted as full dataset too (#10).
- `subset` raises `ValueError` for a config without filters (#10).
- `database.download(url, file)` writes to a file and returns it,
  `database.extract(archive, out)` takes the file (#11).
- Worker processes start with the `forkserver` method (`spawn` on Windows)
  instead of `fork`. Scripts calling `make`, `inspect` or `subset` must guard
  their entry point with `if __name__ == '__main__':` (#13).
- Documentation requirements: the documentation tools are pinned to the
  versions in `poetry.lock`, and the runtime dependencies are included from
  `requirements.txt` instead of being repeated (#18).
- `context.csv` stores the paths `raw`, `meta_path` and `result_path`
  relative to the dataset root, so a dataset can be moved or copied to
  another machine. `Dataset18xx.context()` still returns absolute paths, and
  context files with absolute paths are still read. Tools that read
  `context.csv` directly must resolve the paths against its folder (#3).

### Removed

### Fixed

- The progress bar of `make` counts finished transcripts in any order, so a
  slow transcript no longer looks like a stalled run; the results keep the
  order of the transcripts (#25).
- The documentation builds without warnings: removed the missing `_static`
  folder from the Sphinx config and render docstring attributes as fields, so
  dataclass fields are not documented twice (#18).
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
- `DatasetConfig.query()` treats empty sets as no filter (#10).
- `dsx download-db` refuses archive members outside the target directory,
  links pointing outside of it and special files, sets a timeout, streams the
  download to a temporary file instead of memory, shows a progress bar and
  exits with an error message on failures (#11).
- `io.serialize` no longer runs plain strings through `Path`, which turned
  `''` into `'.'`, collapsed `//` and dropped trailing slashes, also in the
  `unprocessed_lines` of the context (#12).
- Parsing no longer fails on machines with a single CPU, worker processes are
  stopped when parsing raises, and only the transcript path and game are sent
  to the workers instead of the whole dataset object (#13).
- `Dataset18xx.from_db` finds the game by matching the dataset folder name
  against the known games, so game names that are not 4 characters long work;
  an unknown game raises a `ValueError` naming the folder (#14).
- Game endings in dataset folder names are sorted by their `GameEnding`
  value instead of relying on set iteration order. Existing names stay the
  same (#15).

## [1.0.1] - 2025-12-10

### Fixed

- Fixed format of database return value to `Path`.

## [1.0.0] - 2025-11-17

### Added

- Initial version of datasets18xx.
