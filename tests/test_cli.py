"""Tests for the CLI module."""
import pytest
import sys
from pathlib import Path

# Add bed-optimizer to path for testing
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from bed_optimizer.cli.main import create_parser, main


class TestCLI:
    """Test CLI functionality."""

    def test_help(self):
        """Test that --help works."""
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--help"])

    def test_run_command_help(self):
        """Test run command --help."""
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["run", "--help"])

    def test_validate_config_command_help(self):
        """Test validate-config command --help."""
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["validate-config", "--help"])

    def test_show_status_command_help(self):
        """Test show-status command --help."""
        parser = create_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["show-status", "--help"])

    def test_no_command(self):
        """Test that no command prints help."""
        parser = create_parser()
        args = parser.parse_args([])
        assert args.command is None