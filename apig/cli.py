#!/usr/bin/env python3
"""CLI for apig - API Gateway for blockchain and market data."""
import logging
import sys
from typing import Optional

import click

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
@click.pass_context
def cli(ctx, verbose):
    """Apig - API Gateway for blockchain and market data."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)


@cli.command()
@click.option("--endpoint", "-e", default=None, help="Blockchain API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
@click.pass_context
def blockchain(ctx, endpoint, timeout):
    """Run blockchain API."""
    logger.info("Starting blockchain API (endpoint: %s, timeout: %s)", endpoint, timeout)
    try:
        from apig.apig import APIg  # noqa: E402
        result = APIg.run_blockchain_api(endpoint=endpoint, timeout=timeout)
        click.echo(f"Blockchain API result: {result}")
    except Exception as e:  # noqa: BLE001
        logger.error("Blockchain API error: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--endpoint", "-e", default=None, help="Market API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
@click.pass_context
def market(ctx, endpoint, timeout):
    """Run market API."""
    logger.info("Starting market API (endpoint: %s, timeout: %s)", endpoint, timeout)
    try:
        from apig.apig import APIg  # noqa: E402
        result = APIg.run_market_api(endpoint=endpoint, timeout=timeout)
        click.echo(f"Market API result: {result}")
    except Exception as e:  # noqa: BLE001
        logger.error("Market API error: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def status():
    """Check API status."""
    click.echo("Apig status: OK")


if __name__ == "__main__":
    cli()
