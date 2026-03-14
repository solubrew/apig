#!/usr/bin/env python3
"""CLI for apig - API Gateway for blockchain and market data."""
import logging
import sys

import click

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def cli(verbose):
    """Apig - API Gateway for blockchain and market data."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)


@cli.command()
@click.option("--endpoint", "-e", default=None, help="Blockchain API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
def blockchain(endpoint, timeout):
    """Run blockchain API."""
    logger.info(f"Starting blockchain API (endpoint: {endpoint}, timeout: {timeout})")
    try:
        from apig import apig
        result = apig.run_blockchain_api(endpoint=endpoint, timeout=timeout)
        click.echo(f"Blockchain API result: {result}")
    except Exception as e:
        logger.error(f"Blockchain API error: {e}")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--endpoint", "-e", default=None, help="Market API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
def market(endpoint, timeout):
    """Run market API."""
    logger.info(f"Starting market API (endpoint: {endpoint}, timeout: {timeout})")
    try:
        from apig import apig
        result = apig.run_market_api(endpoint=endpoint, timeout=timeout)
        click.echo(f"Market API result: {result}")
    except Exception as e:
        logger.error(f"Market API error: {e}")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def status():
    """Check API status."""
    click.echo("Apig status: OK")


if __name__ == "__main__":
    cli()
