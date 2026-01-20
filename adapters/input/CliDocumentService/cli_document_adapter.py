"""
CLI adapter for the Document microservice.

This is a primary adapter that exposes the document use cases
through a command-line interface.
"""

import argparse
import sys
from typing import cast

from core.ports.output.logger import LogLevel

from .commands import CommandRegistry
from .handlers import DocumentCommandHandler


class CliDocumentAdapter:
    """
    CLI adapter for document management.

    This adapter orchestrates the CLI application lifecycle
    and coordinates command parsing and execution.
    """

    VERSION = "2.0.0"
    PROGRAM_NAME = "document-document"
    DESCRIPTION = "Work seamlessly with document management from the command line"

    def __init__(self, logger, handler: DocumentCommandHandler):
        """
        Initialize the CLI adapter.

        Args:
            container: Dependency injection container with all required services
        """
        self.json_output: bool = False
        self.logger = logger
        self.handler = handler
        self.command_registry = CommandRegistry(self.handler, self.PROGRAM_NAME)

    def print_custom_help(self):
        """Print custom help message in gh style."""
        help_text = f"""{self.DESCRIPTION}

USAGE
  {self.PROGRAM_NAME} [flags] <command> [command-flags]

CORE COMMANDS
  create:      Create a new document
  get:         Get an document by name
  list:        List all documents

GLOBAL FLAGS
  --help       Show help for command
  --version    Show {self.PROGRAM_NAME} version
  --json       Output in standardized JSON format

EXAMPLES
  # Standard console output
  $ {self.PROGRAM_NAME} create --name "Tomato"
  $ {self.PROGRAM_NAME} get --name "Carrot"
  $ {self.PROGRAM_NAME} list

  # JSON output (standardized response format)
  $ {self.PROGRAM_NAME} --json list
  $ {self.PROGRAM_NAME} --json create --name "Tomato"
  $ {self.PROGRAM_NAME} --json get --name "Carrot"

LEARN MORE
  Use `{self.PROGRAM_NAME} <command> --help` for more information about a command.
  
NOTE
  The --json flag must be placed before the command (e.g., --json list, not list --json)
"""
        print(help_text)

    def create_argument_parser(self) -> argparse.ArgumentParser:
        """
        Create and configure the argument parser.

        Returns:
            Configured ArgumentParser instance
        """
        parser = argparse.ArgumentParser(
            prog = self.PROGRAM_NAME,
            description = self.DESCRIPTION,
            formatter_class = argparse.RawDescriptionHelpFormatter,
            add_help = False  # We'll handle help ourselves
        )

        parser.add_argument(
            "--version",
            action = "version",
            version = f"{self.PROGRAM_NAME} version {self.VERSION}"
        )

        parser.add_argument(
            "--help",
            action = "store_true",
            help = "Show help for command"
        )

        parser.add_argument(
            "--json",
            action = "store_true",
            help = "Output in JSON format (standardized response)"
        )

        return parser

    def run(self, argv: list[str] | None = None) -> int:
        """
        Main entry point for the CLI adapter.

        Args:
            argv: Command-line arguments (defaults to sys.argv[1:])

        Returns:
            Exit code (0 for success, non-zero for error)
        """
        # If no arguments provided, show custom help
        if argv is None:
            argv = sys.argv[1:]

        if len(argv) == 0:
            self.print_custom_help()
            return 0

        # Check for --json flag manually
        self.json_output = '--json' in argv

        # Initialize handler with json_output setting
        self.handler.to_json_output(self.json_output)

        # Now create the full parser with subcommands
        parser = self.create_argument_parser()
        subparsers = parser.add_subparsers(
            dest = "command",
            metavar = "<command>"
        )
        self.command_registry.register_all_commands(subparsers)

        # Parse arguments
        try:
            args = parser.parse_args(argv)
        except SystemExit as e:
            return e.code if isinstance(e.code, int) else 1

        # Handle --help flag
        if hasattr(args, 'help') and args.help:
            if not args.command:
                self.print_custom_help()
            else:
                # Re-parse with --help to show subcommand help
                parser.parse_args([args.command, '--help'])
            return 0

        # Log only when executing actual commands (not for help) and not in JSON mode
        if args.command and not self.json_output:
            self.logger.log(LogLevel.INFO, f"🚀 Executing command: {args.command}")

        # Dispatch to appropriate handler via the registered function
        if hasattr(args, 'func'):
            return cast(int, args.func(args))
        else:
            # No command specified, show help
            self.print_custom_help()
            return 0
