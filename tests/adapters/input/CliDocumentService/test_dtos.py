"""
Tests for CLI DTOs.
"""

import pytest

from adapters.input.CliDocumentService.dtos import (
    CliCommand,
    CreateDocumentCommand,
    GetDocumentCommand,
    ListDocumentsCommand,
    CliResponse
)
from adapters.common.response_models import DataclassStandardResponse


class TestCliCommand:
    """Test suite for CliCommand base class."""

    def test_cli_command_is_base_class(self):
        """Test that CliCommand is a base class."""
        command = CliCommand()
        assert isinstance(command, CliCommand)


class TestCreateDocumentCommand:
    """Test suite for CreateDocumentCommand."""

    def test_create_command_without_name(self):
        """Test creating command without name."""
        command = CreateDocumentCommand()

        assert isinstance(command, CliCommand)
        assert command.name is None

    def test_create_command_with_name(self):
        """Test creating command with name."""
        command = CreateDocumentCommand(name="Tomate")

        assert isinstance(command, CliCommand)
        assert command.name == "Tomate"

    def test_create_command_is_dataclass(self):
        """Test that CreateDocumentCommand is a dataclass."""
        command = CreateDocumentCommand(name="Carotte")

        assert hasattr(command, '__dataclass_fields__')

    def test_create_command_name_can_be_updated(self):
        """Test that command name can be updated."""
        command = CreateDocumentCommand()
        command.name = "Oignon"

        assert command.name == "Oignon"


class TestGetDocumentCommand:
    """Test suite for GetDocumentCommand."""

    def test_get_command_without_name(self):
        """Test creating get command without name."""
        command = GetDocumentCommand()

        assert isinstance(command, CliCommand)
        assert command.name is None

    def test_get_command_with_name(self):
        """Test creating get command with name."""
        command = GetDocumentCommand(name="Carotte")

        assert isinstance(command, CliCommand)
        assert command.name == "Carotte"

    def test_get_command_is_dataclass(self):
        """Test that GetDocumentCommand is a dataclass."""
        command = GetDocumentCommand(name="Tomate")

        assert hasattr(command, '__dataclass_fields__')

    def test_get_command_name_can_be_updated(self):
        """Test that command name can be updated."""
        command = GetDocumentCommand()
        command.name = "Poivron"

        assert command.name == "Poivron"


class TestListDocumentsCommand:
    """Test suite for ListDocumentsCommand."""

    def test_list_command_creation(self):
        """Test creating list command."""
        command = ListDocumentsCommand()

        assert isinstance(command, CliCommand)

    def test_list_command_is_dataclass(self):
        """Test that ListDocumentsCommand is a dataclass."""
        command = ListDocumentsCommand()

        assert hasattr(command, '__dataclass_fields__')

    def test_list_command_has_no_parameters(self):
        """Test that list command has no parameters."""
        command = ListDocumentsCommand()

        fields = command.__dataclass_fields__
        assert len(fields) == 0


class TestCliResponse:
    """Test suite for CliResponse type alias."""

    def test_cli_response_is_alias_for_standard_response(self):
        """Test that CliResponse is an alias for DataclassStandardResponse."""
        assert CliResponse is DataclassStandardResponse

    def test_cli_response_can_be_used_to_create_success_response(self):
        """Test using CliResponse to create success response."""
        response = CliResponse.success(
            data={"name": "Tomate", "uuid": "123"},
            version="2.0.0"
        )

        assert response.status == "success"
        assert response.data == {"name": "Tomate", "uuid": "123"}

    def test_cli_response_can_be_used_to_create_error_response(self):
        """Test using CliResponse to create error response."""
        response = CliResponse.create_error(
            code="NOT_FOUND",
            message="Not found",
            detail="Document not found",
            version="2.0.0"
        )

        assert response.status == "error"
        assert response.error.code == "NOT_FOUND"

