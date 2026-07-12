"""Command line utilities.

usage: kaw [-h] {validate-config,validate-context} ...

KaW command line utilities.

options:
  -h, --help            show this help message and exit

subcommands:
  {validate-config,validate-context}
    validate-config     Validate a config file against the specification.
    validate-context    Validate an API context file against the specification.
"""

import argparse
import logging
from enum import StrEnum

import pydantic

from kaw.config import (
    AccountConfigJSON,
    AuthContextYAML,
)

logger = logging.getLogger(__name__)


class Command(StrEnum):
    """CLI commands."""

    VALIDATE_CONFIG = "validate-config"
    VALIDATE_CONTEXT = "validate-context"


class Arg(StrEnum):
    """CLI arguments."""

    CONFIG_FILE = "config_file"
    CONTEXT_FILE = "context_file"


def initialize_parser() -> argparse.ArgumentParser:
    """Initialize the argument parser.

    Initializes the parser with two subcommands:
        - validate-context
        - validate-config.

    These commands forward the specified file to the 'validate' methods on the
    Context and Config objects, respectively.
    """
    parser = argparse.ArgumentParser(
        prog="kaw",
        description="KaW command line utilities.",
    )
    subparsers = parser.add_subparsers(title="subcommands", dest="subcommand")
    parser_config = subparsers.add_parser(
        name=Command.VALIDATE_CONFIG.value,
        help="Validate a config file against the specification.",
    )
    parser_config.set_defaults(func=validate_config)
    parser_context = subparsers.add_parser(
        name=Command.VALIDATE_CONTEXT.value,
        help="Validate an API context file against the specification.",
    )
    parser_context.set_defaults(func=validate_context)
    parser_config.add_argument("config_file", help="The config file to validate.")
    parser_context.add_argument("context_file", help="The context file to validate.")
    return parser


def validate_config(args: argparse.Namespace) -> None:
    """Validate the configuration file.

    Args:
        args: The arguments received by the parser.
    """
    filepath = getattr(args, Arg.CONFIG_FILE)
    try:
        AccountConfigJSON(path=filepath)
    except (pydantic.ValidationError, FileNotFoundError) as e:
        logger.info("%s failed validation: %s", filepath, e)
    else:
        logger.info("%s successfully validated.", filepath)


def validate_context(args: argparse.Namespace) -> None:
    """Validate the API context file."""
    filepath = getattr(args, Arg.CONTEXT_FILE)
    try:
        AuthContextYAML(path=filepath).load()
    except (pydantic.ValidationError, FileNotFoundError) as e:
        logger.info("%s failed validation: %s", filepath, e)
    else:
        logger.info("%s successfully validated.", filepath)


def main() -> None:
    """Execute the CLI."""
    parser = initialize_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
