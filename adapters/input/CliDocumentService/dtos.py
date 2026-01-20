"""
Data Transfer Objects (DTOs) for the CLI adapter.

This module contains all data models used by the CLI.
"""

from dataclasses import dataclass

from adapters.common.response_models import DataclassStandardResponse


@dataclass
class CliCommand:
    """Base class for CLI commands."""
    pass


@dataclass
class CreateDocumentCommand(CliCommand):
    """Command for creating an document."""
    name: str | None = None


@dataclass
class GetDocumentCommand(CliCommand):
    """Command for getting an document by name."""
    name: str | None = None


@dataclass
class ListDocumentsCommand(CliCommand):
    """Command for listing all documents."""
    pass


# Type alias for backward compatibility with CLI context
CliResponse = DataclassStandardResponse
