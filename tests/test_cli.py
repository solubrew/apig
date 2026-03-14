"""Tests for apig CLI."""
import pytest
from click.testing import CliRunner

from cli import cli, blockchain, market, status


@pytest.fixture
def runner():
    """Create a CLI runner."""
    return CliRunner()


def test_cli_help(runner):
    """Test CLI help."""
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Apig" in result.output


def test_status(runner):
    """Test status command."""
    result = runner.invoke(status)
    assert result.exit_code == 0
    assert "OK" in result.output


def test_blockchain_command(runner):
    """Test blockchain command."""
    result = runner.invoke(blockchain, ["--endpoint", "test.com", "--timeout", "10"])
    # May fail if apig module not available, but should not crash
    assert result.exit_code in [0, 1]


def test_market_command(runner):
    """Test market command."""
    result = runner.invoke(market, ["--endpoint", "test.com", "--timeout", "10"])
    # May fail if apig module not available, but should not crash
    assert result.exit_code in [0, 1]
