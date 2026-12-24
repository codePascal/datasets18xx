#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Command-line interface

Module implements a command-line interface for dataset access, manipulation and
handling.
"""
import json
import tarfile
import tempfile

from pathlib import Path

import click
import requests
import transcripts18xx as trx

from .io import io, database
from . import pipeline
from .core.config import PLAYERS


@click.group()
def app():
    """CLI for 18xx datasets."""


@app.command()
@click.option(
    '-g', '--game',
    type=click.Choice(trx.Games),
    default=trx.Games.G1830,
    help='Game variant (e.g., -g G1830)'
)
@click.option(
    '-n', '--num_players',
    multiple=True,
    type=click.IntRange(PLAYERS.start, PLAYERS.stop - 1),
    default=None,
    help='Number(s) of players (e.g., -n 3 -n 4), defaults to None'
)
@click.option(
    '-e', '--game_ending',
    multiple=True,
    type=click.Choice(pipeline.GameEnding),
    default=None,
    help='Type(s) of game endings (e.g., -e BankBroke), defaults to None'
)
@click.option(
    '-f', '--force',
    is_flag=True,
    default=False,
    help='Force re-processing of valid transcripts, default to False'
)
def make(game, num_players, game_ending, force):
    """Process a dataset."""
    try:
        conf = pipeline.make_config(num_players, game_ending)
        ds = pipeline.make_dataset(game, conf)
        ctx = ds.make(force=force)
        click.echo(ctx.head())
        failed = int((ctx.parse_result != 'SUCCESS').sum())
        if failed:
            click.echo(
                f'{failed} of {len(ctx)} transcripts failed to parse, '
                'see `dsx inspect`.'
            )
    except IOError as exc:
        print(exc)
    except KeyboardInterrupt:
        print('Interrupted by user')


@app.command()
@click.option(
    '-g', '--game',
    type=click.Choice(trx.Games),
    default=trx.Games.G1830,
    help='Game variant (e.g., -g G1830)'
)
@click.option(
    '-n', '--num_players',
    multiple=True,
    type=click.IntRange(PLAYERS.start, PLAYERS.stop - 1),
    default=None,
    help='Number(s) of players (e.g., -n 3 -n 4), defaults to None'
)
@click.option(
    '-e', '--game_ending',
    multiple=True,
    type=click.Choice(pipeline.GameEnding),
    default=None,
    help='Type(s) of game endings (e.g., -e BankBroke), defaults to None'
)
def inspect(game, num_players, game_ending):
    """Inspect a dataset."""
    try:
        conf = pipeline.make_config(num_players, game_ending)
        ds = pipeline.make_dataset(game, conf)
        snapshot = ds.inspect()
        click.echo(json.dumps(snapshot, indent=2))
    except IOError as exc:
        print(exc)
    except KeyboardInterrupt:
        print('Interrupted by user')


@app.command()
@click.option(
    '-g', '--game',
    type=click.Choice(trx.Games),
    default=trx.Games.G1830,
    help='Game variant (e.g., -g G1830)'
)
@click.option(
    '-n', '--num_players',
    multiple=True,
    type=click.IntRange(PLAYERS.start, PLAYERS.stop - 1),
    default=None,
    help='Number(s) of players (e.g., -n 3 -n 4), defaults to None'
)
@click.option(
    '-e', '--game_ending',
    multiple=True,
    type=click.Choice(pipeline.GameEnding),
    default=None,
    help='Type(s) of game endings (e.g., -e BankBroke), defaults to None'
)
def subset(game, num_players, game_ending):
    """Create subset of default dataset."""
    try:
        ds = pipeline.make_dataset(game, pipeline.DefaultDatasetConfig())
        conf = pipeline.make_config(num_players, game_ending)
        new_ds = ds.subset(conf)
        click.echo(json.dumps(new_ds.inspect(), indent=2))
    except IOError as exc:
        print(exc)
    except KeyboardInterrupt:
        print('Interrupted by user')


@app.command()
@click.option(
    '-g', '--game',
    type=click.Choice(trx.Games),
    default=trx.Games.G1830,
    help='Game variant (e.g., -g G1830)'
)
@click.option(
    '-n', '--num_players',
    multiple=True,
    type=click.IntRange(PLAYERS.start, PLAYERS.stop - 1),
    default=None,
    help='Number(s) of players (e.g., -n 3 -n 4), defaults to None'
)
@click.option(
    '-e', '--game_ending',
    multiple=True,
    type=click.Choice(pipeline.GameEnding),
    default=None,
    help='Type(s) of game endings (e.g., -e BankBroke), defaults to None'
)
@click.option(
    '-i', '--game_id',
    type=int,
    default=None,
    help='Game ID to load processed data (e.g., 123456)'
)
def load(game, num_players, game_ending, game_id):
    """Load a processed data snippet of the dataset."""
    try:
        conf = pipeline.make_config(num_players, game_ending)
        ds = pipeline.make_dataset(game, conf)
        ctx = ds.load(game_id)
        ctx_d = io.serialize(ctx.__dict__)
        click.echo(json.dumps(ctx_d, indent=2))
        click.echo(ctx.result().head())
    except (IOError, ValueError) as exc:
        print(exc)
    except KeyboardInterrupt:
        print('Interrupted by user')


@app.command()
@click.option(
    '-o', '--out',
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help='Target directory, defaults to $DATABASE or ~/.database18xx'
)
def download_db(out):
    """Download the database to the local disk."""
    out_dir = out if out is not None else database.database()
    url = database.create_url()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            click.echo(f'Downloading {url}')
            archive = database.download(
                url, Path(tmp).joinpath('database.tar.gz')
            )
            click.echo(f'Extracting database to {io.unix_path(out_dir)}')
            database.extract(archive, out_dir)
        except requests.RequestException as exc:
            raise click.ClickException(f'Download failed: {exc}') from exc
        except tarfile.TarError as exc:
            raise click.ClickException(f'Extraction failed: {exc}') from exc
    click.echo('All done, Captain!')


if __name__ == '__main__':
    app()
