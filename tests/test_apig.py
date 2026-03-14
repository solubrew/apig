"""Tests for apig package."""
import pytest


def test_import_apig():
    """Test that apig can be imported."""
    import apig
    assert apig is not None


def test_import_apig_enhanced():
    """Test that apig_enhanced can be imported."""
    from apig import apig_enhanced
    assert apig_enhanced is not None


def test_import_pigspawn():
    """Test that pigspawn can be imported."""
    from apig import pigspawn
    assert pigspawn is not None
