#!/usr/bin/env python3
"""
Document Document CLI - Command-line interface for document management.

This is the main entry point for the CLI application.
"""
import sys

from adapters.common.dependency_container import DependencyContainer
from adapters.input.CliDocumentService import CliDocumentAdapter


def main() -> int:

    container = DependencyContainer()
    container.config.use_colors.from_value(True)
    container.config.include_timestamp.from_value(True)
    
    # exemple:
    # container.config.include_timestamp.from_env("INCLUDE_TIMESTAMP", cast=bool, default=True)
    
    cli_adapter = CliDocumentAdapter(
        logger=container.console_logger(),
        handler=container.document_command_handler(),
        )
    
    return cli_adapter.run()


if __name__ == "__main__":
    sys.exit(main())