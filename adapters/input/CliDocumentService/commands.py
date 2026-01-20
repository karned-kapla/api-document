"""
Command configuration for the CLI adapter.

This module defines all available CLI commands and their arguments.
"""

import argparse

from .dtos import CreateDocumentCommand, GetDocumentCommand, ListDocumentsCommand
from .handlers import DocumentCommandHandler


class CommandRegistry:
    """Registry for CLI commands and their configurations."""

    def __init__(self, handler: DocumentCommandHandler, program_name: str):
        """
        Initialize the command registry.

        Args:
            handler: Command handler instance
            program_name: Name of the CLI program
        """
        self.handler = handler
        self.program_name = program_name

    def create_create_command_parser(self, subparsers) -> argparse.ArgumentParser:
        """
        Create the 'create' command parser.

        Args:
            subparsers: Subparser action from parent parser

        Returns:
            Configured parser for create command
        """
        create_parser: argparse.ArgumentParser = subparsers.add_parser(
            "create",
            help = "Create a new document",
            description = "Create a new document or return existing if already exists",
            formatter_class = argparse.RawDescriptionHelpFormatter,
            epilog = f"""EXAMPLES
  # Interactive mode (prompts for name)
  $ {self.program_name} create
  
  # Direct mode (provide name directly)
  $ {self.program_name} create --name "Tomato"
  $ {self.program_name} create -n "Carrot"
"""
        )
        create_parser.add_argument(
            "-n", "--name",
            required = False,
            type = str,
            metavar = "<name>",
            help = "Name of the document (omit for interactive mode)"
        )
        create_parser.set_defaults(func = self._execute_create)
        return create_parser

    def create_get_command_parser(self, subparsers) -> argparse.ArgumentParser:
        """
        Create the 'get' command parser.

        Args:
            subparsers: Subparser action from parent parser

        Returns:
            Configured parser for get command
        """
        get_parser: argparse.ArgumentParser = subparsers.add_parser(
            "get",
            help = "Get an document by name",
            description = "Search and display an existing document",
            formatter_class = argparse.RawDescriptionHelpFormatter,
            epilog = f"""EXAMPLES
  # Interactive mode (prompts for name)
  $ {self.program_name} get
  
  # Direct mode (provide name directly)
  $ {self.program_name} get --name "Tomato"
  $ {self.program_name} get -n "Carrot"
"""
        )
        get_parser.add_argument(
            "-n", "--name",
            required = False,
            type = str,
            metavar = "<name>",
            help = "Name of the document to search (omit for interactive mode)"
        )
        get_parser.set_defaults(func = self._execute_get)
        return get_parser

    def create_list_command_parser(self, subparsers) -> argparse.ArgumentParser:
        """
        Create the 'list' command parser.

        Args:
            subparsers: Subparser action from parent parser

        Returns:
            Configured parser for list command
        """
        list_parser: argparse.ArgumentParser = subparsers.add_parser(
            "list",
            help = "List all documents",
            description = "Display a list of all registered documents",
            formatter_class = argparse.RawDescriptionHelpFormatter,
            epilog = f"""EXAMPLES
  $ {self.program_name} list
"""
        )
        list_parser.set_defaults(func = self._execute_list)
        return list_parser

    def _execute_create(self, args: argparse.Namespace) -> int:
        """Execute create command."""
        command = CreateDocumentCommand(name = args.name if hasattr(args, 'name') else None)
        response = self.handler.handle_create_document(command)
        # Return 0 for success, 1 for error
        return 0 if response.status == "success" else 1

    def _execute_get(self, args: argparse.Namespace) -> int:
        """Execute get command."""
        command = GetDocumentCommand(name = args.name if hasattr(args, 'name') else None)
        response = self.handler.handle_get_document(command)
        # Return 0 for success, 1 for error
        return 0 if response.status == "success" else 1

    def _execute_list(self, args: argparse.Namespace) -> int:
        """Execute list command."""
        command = ListDocumentsCommand()
        response = self.handler.handle_list_documents(command)
        # Return 0 for success, 1 for error
        return 0 if response.status == "success" else 1

    def register_all_commands(self, subparsers) -> None:
        """
        Register all available commands.

        Args:
            subparsers: Subparser action from parent parser
        """
        self.create_create_command_parser(subparsers)
        self.create_get_command_parser(subparsers)
        self.create_list_command_parser(subparsers)
