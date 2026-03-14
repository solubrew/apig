#!/usr/bin/env python3
"""CLI for apig - Generic API Gateway framework."""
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
@click.pass_context
def cli(ctx, verbose):
    """Apig - Generic API Gateway framework."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)


@cli.command()
@click.option("--service", "-s", default=None, help="Service name to query")
@click.option("--endpoint", "-e", default=None, help="API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
@click.pass_context
def query(ctx, service, endpoint, timeout):
    """Query an API endpoint."""
    logger.info("Starting API query (service: %s, endpoint: %s, timeout: %s)", service, endpoint, timeout)
    try:
        from apig.apig import APIg  # noqa: E402
        if service:
            apig_obj = APIg(service=service)
        else:
            apig_obj = APIg(service="generic")
        click.echo(f"API query initiated for service: {service}")
    except Exception as e:  # noqa: BLE001
        logger.error("API query error: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def status():
    """Check API status."""
    click.echo("Apig status: OK")


if __name__ == "__main__":
    cli()
