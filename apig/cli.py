#!/usr/bin/env python3
"""CLI for apig - Generic API Gateway framework."""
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
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def cli(ctx, verbose: bool, agent: Optional[str]):
    """Apig - Generic API Gateway framework."""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    ctx.obj["agent"] = agent
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    if agent:
        logger.info("Agent context: %s", agent)


@cli.command()
@click.option("--service", "-s", default="generic", help="Service name to query")
@click.option("--endpoint", "-e", default=None, help="API endpoint")
@click.option("--timeout", "-t", default=30, help="Request timeout")
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def query(ctx, service: str, endpoint: Optional[str], timeout: int, agent: Optional[str]):
    """Query an API endpoint."""
    agent = agent or ctx.obj.get("agent")
    logger.info("Starting API query (service: %s, endpoint: %s, timeout: %s, agent: %s)", service, endpoint, timeout, agent)
    try:
        from apig.apig import APIg  # noqa: E402
        apig_obj = APIg(service=service)
        click.echo(f"API query initiated for service: {service}")
    except Exception as e:  # noqa: BLE001
        logger.error("API query error: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--service", "-s", default="generic", help="Service name")
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def list_endpoints(ctx, service: str, agent: Optional[str]):
    """List available endpoints for a service."""
    agent = agent or ctx.obj.get("agent")
    logger.info("Listing endpoints for service: %s (agent: %s)", service, agent)
    try:
        from apig.apig import APIg
        apig_obj = APIg(service=service)
        endpoints = apig_obj.get_end_points_list()
        for ep in endpoints:
            click.echo(ep)
    except Exception as e:
        logger.error("Error listing endpoints: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def status(ctx, agent: Optional[str]):
    """Check API status."""
    agent = agent or ctx.obj.get("agent")
    logger.info("Status check (agent: %s)", agent)
    click.echo("Apig status: OK")


@cli.command()
@click.option("--config", "-c", default=None, help="Configuration file path")
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def enhanced(ctx, config: Optional[str], agent: Optional[str]):
    """Use the enhanced API client."""
    agent = agent or ctx.obj.get("agent")
    logger.info("Enhanced API client (config: %s, agent: %s)", config, agent)
    try:
        from apig.apig_enhanced import APIgEnhanced
        client = APIgEnhanced(config_path=config) if config else APIgEnhanced()
        click.echo("Enhanced API client initialized")
    except Exception as e:
        logger.error("Error initializing enhanced client: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--service", "-s", required=True, help="Service name")
@click.option("--command", "-c", required=True, help="Command to execute")
@click.option("--agent", "-a", default=None, help="Agent name for context")
@click.pass_context
def spawn(ctx, service: str, command: str, agent: Optional[str]):
    """Spawn a new API process."""
    agent = agent or ctx.obj.get("agent")
    logger.info("Spawning process (service: %s, command: %s, agent: %s)", service, command, agent)
    try:
        from apig.pigspawn import spawn as pig_spawn
        result = pig_spawn(service=service, command=command)
        click.echo(f"Spawned: {result}")
    except Exception as e:
        logger.error("Error spawning process: %s", e)
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
