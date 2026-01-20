"""
Tests for CLI Document Handler.
"""

import sys
import json
from io import StringIO

from adapters.input.CliDocumentService.handlers import DocumentCommandHandler
from adapters.input.CliDocumentService.dtos import (
    CreateDocumentCommand,
    GetDocumentCommand,
    ListDocumentsCommand
)
from adapters.common.response_models import ErrorCode
from core.domain.document_entity import DocumentEntity
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase
from tests.test_helpers import InMemoryDocumentRepository, TestLogger


class TestDocumentCommandHandler:
    """Test suite for DocumentCommandHandler."""

    def setup_method(self):
        """Setup test dependencies for each test."""
        self.repository = InMemoryDocumentRepository()
        self.logger = TestLogger()

        # Create use cases
        create_usecase = CreateDocumentUseCase(self.repository, self.logger)
        get_usecase = GetDocumentUseCase(self.repository, self.logger)
        list_usecase = ListDocumentsUseCase(self.repository, self.logger)

        # Create service
        self.service = DocumentUseCases(
            create_usecase=create_usecase,
            get_usecase=get_usecase,
            list_usecase=list_usecase,
            logger=self.logger
        )

        # Create handler
        self.handler = DocumentCommandHandler(
            logger=self.logger,
            document_service=self.service,
            json_output=False
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    # ==================== CREATE INGREDIENT TESTS ====================

    def test_handle_create_document_success(self):
        """Test successful document creation."""
        command = CreateDocumentCommand(name="Tomate")

        response = self.handler.handle_create_document(command)

        assert response.status == "success"
        assert response.data["name"] == "Tomate"
        assert "uuid" in response.data
        assert response.error is None
        assert self.repository.count() == 1

    def test_handle_create_document_with_console_output(self):
        """Test document creation prints to console."""
        command = CreateDocumentCommand(name="Carotte")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.handler.handle_create_document(command)
            output = sys.stdout.getvalue()

            # Should print UUID and name
            assert "Carotte" in output
        finally:
            sys.stdout = old_stdout

    def test_handle_create_document_with_json_output(self):
        """Test document creation with JSON output."""
        self.handler.json_output = True
        command = CreateDocumentCommand(name="Oignon")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            response = self.handler.handle_create_document(command)
            output = sys.stdout.getvalue()

            # Verify JSON output
            json_data = json.loads(output)
            assert json_data["status"] == "success"
            assert json_data["data"]["name"] == "Oignon"
        finally:
            sys.stdout = old_stdout

    def test_handle_create_document_empty_name_error(self):
        """Test creating document with empty name returns validation error."""
        command = CreateDocumentCommand(name="")

        response = self.handler.handle_create_document(command)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR
        assert "vide" in response.error.detail.lower()
        assert self.repository.count() == 0

    def test_handle_create_document_too_long_name_error(self):
        """Test creating document with too long name returns validation error."""
        long_name = "A" * 201
        command = CreateDocumentCommand(name=long_name)

        response = self.handler.handle_create_document(command)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR
        assert "200" in response.error.detail
        assert self.repository.count() == 0

    def test_handle_create_document_whitespace_name_error(self):
        """Test creating document with whitespace only returns validation error."""
        command = CreateDocumentCommand(name="   ")

        response = self.handler.handle_create_document(command)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR
        assert self.repository.count() == 0

    def test_handle_create_document_idempotent(self):
        """Test creating duplicate document returns existing one."""
        # Create first time
        command1 = CreateDocumentCommand(name="Ail")
        response1 = self.handler.handle_create_document(command1)
        uuid1 = response1.data["uuid"]

        # Create again
        command2 = CreateDocumentCommand(name="Ail")
        response2 = self.handler.handle_create_document(command2)
        uuid2 = response2.data["uuid"]

        assert response2.status == "success"
        assert uuid1 == uuid2
        assert self.repository.count() == 1

    def test_handle_create_document_logs_info(self):
        """Test that creation logs info messages."""
        command = CreateDocumentCommand(name="Basilic")

        self.handler.handle_create_document(command)

        assert self.logger.has_log_containing("Creating document")
        assert self.logger.has_log_containing("Basilic")

    def test_handle_create_document_error_with_json_output(self):
        """Test that errors are output as JSON when json_output is True."""
        self.handler.json_output = True
        command = CreateDocumentCommand(name="")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            response = self.handler.handle_create_document(command)
            output = sys.stdout.getvalue()

            # Verify JSON error output
            json_data = json.loads(output)
            assert json_data["status"] == "error"
            assert json_data["error"]["code"] == ErrorCode.VALIDATION_ERROR
        finally:
            sys.stdout = old_stdout

    def test_handle_create_document_with_special_characters(self):
        """Test creating document with special characters."""
        command = CreateDocumentCommand(name="Piment d'Espelette")

        response = self.handler.handle_create_document(command)

        assert response.status == "success"
        assert response.data["name"] == "Piment d'Espelette"

    def test_handle_create_document_with_unicode(self):
        """Test creating document with unicode characters."""
        command = CreateDocumentCommand(name="Café ☕")

        response = self.handler.handle_create_document(command)

        assert response.status == "success"
        assert response.data["name"] == "Café ☕"

    def test_handle_create_document_trims_whitespace(self):
        """Test that document name is trimmed."""
        command = CreateDocumentCommand(name="  Thym  ")

        response = self.handler.handle_create_document(command)

        assert response.status == "success"
        assert response.data["name"] == "Thym"

    # ==================== GET INGREDIENT TESTS ====================

    def test_handle_get_document_found(self):
        """Test getting an existing document."""
        # Create document first
        document = DocumentEntity(name="Romarin")
        self.repository.save(document)

        command = GetDocumentCommand(name="Romarin")
        response = self.handler.handle_get_document(command)

        assert response.status == "success"
        assert response.data["name"] == "Romarin"
        assert response.data["uuid"] == str(document.uuid)

    def test_handle_get_document_not_found(self):
        """Test getting non-existent document returns error."""
        command = GetDocumentCommand(name="Inexistant")

        response = self.handler.handle_get_document(command)

        assert response.status == "error"
        assert response.error.code == ErrorCode.NOT_FOUND
        assert "Inexistant" in response.error.detail

    def test_handle_get_document_with_console_output(self):
        """Test get document prints to console."""
        document = DocumentEntity(name="Persil")
        self.repository.save(document)

        command = GetDocumentCommand(name="Persil")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.handler.handle_get_document(command)
            output = sys.stdout.getvalue()

            assert "Persil" in output
        finally:
            sys.stdout = old_stdout

    def test_handle_get_document_with_json_output(self):
        """Test get document with JSON output."""
        document = DocumentEntity(name="Menthe")
        self.repository.save(document)

        self.handler.json_output = True
        command = GetDocumentCommand(name="Menthe")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            response = self.handler.handle_get_document(command)
            output = sys.stdout.getvalue()

            json_data = json.loads(output)
            assert json_data["status"] == "success"
            assert json_data["data"]["name"] == "Menthe"
        finally:
            sys.stdout = old_stdout

    def test_handle_get_document_logs_info(self):
        """Test that get logs appropriate messages."""
        document = DocumentEntity(name="Coriandre")
        self.repository.save(document)

        command = GetDocumentCommand(name="Coriandre")
        self.handler.handle_get_document(command)

        assert self.logger.has_log_containing("Searching for document")
        assert self.logger.has_log_containing("Coriandre")

    def test_handle_get_document_not_found_with_json_output(self):
        """Test not found error with JSON output."""
        self.handler.json_output = True
        command = GetDocumentCommand(name="NotFound")

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            response = self.handler.handle_get_document(command)
            output = sys.stdout.getvalue()

            json_data = json.loads(output)
            assert json_data["status"] == "error"
            assert json_data["error"]["code"] == ErrorCode.NOT_FOUND
        finally:
            sys.stdout = old_stdout

    def test_handle_get_document_case_insensitive(self):
        """Test that get is case insensitive (via repository)."""
        document = DocumentEntity(name="Tomate")
        self.repository.save(document)

        # Repository is case insensitive, so this will find it
        command = GetDocumentCommand(name="tomate")
        response = self.handler.handle_get_document(command)

        # This should work because repository is case insensitive
        assert response.status == "success"
        assert response.data["name"] == "Tomate"  # Original name preserved

    # ==================== LIST INGREDIENTS TESTS ====================

    def test_handle_list_documents_empty(self):
        """Test listing when no documents exist."""
        command = ListDocumentsCommand()

        response = self.handler.handle_list_documents(command)

        assert response.status == "success"
        assert response.data["count"] == 0
        assert response.data["documents"] == []

    def test_handle_list_documents_with_data(self):
        """Test listing with multiple documents."""
        self.repository.save(DocumentEntity(name="Pomme"))
        self.repository.save(DocumentEntity(name="Poire"))
        self.repository.save(DocumentEntity(name="Banane"))

        command = ListDocumentsCommand()
        response = self.handler.handle_list_documents(command)

        assert response.status == "success"
        assert response.data["count"] == 3
        assert len(response.data["documents"]) == 3

        names = [ing["name"] for ing in response.data["documents"]]
        assert "Pomme" in names
        assert "Poire" in names
        assert "Banane" in names

    def test_handle_list_documents_with_console_output(self):
        """Test list prints to console."""
        self.repository.save(DocumentEntity(name="Test1"))
        self.repository.save(DocumentEntity(name="Test2"))

        command = ListDocumentsCommand()

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.handler.handle_list_documents(command)
            output = sys.stdout.getvalue()

            assert "Test1" in output
            assert "Test2" in output
            assert "Total:" in output or "Total" in output.lower()
        finally:
            sys.stdout = old_stdout

    def test_handle_list_documents_with_json_output(self):
        """Test list with JSON output."""
        self.repository.save(DocumentEntity(name="Item1"))
        self.repository.save(DocumentEntity(name="Item2"))

        self.handler.json_output = True
        command = ListDocumentsCommand()

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            response = self.handler.handle_list_documents(command)
            output = sys.stdout.getvalue()

            json_data = json.loads(output)
            assert json_data["status"] == "success"
            assert json_data["data"]["count"] == 2
            assert len(json_data["data"]["documents"]) == 2
        finally:
            sys.stdout = old_stdout

    def test_handle_list_documents_includes_uuids(self):
        """Test that list includes UUIDs for each document."""
        ing1 = DocumentEntity(name="Test1")
        ing2 = DocumentEntity(name="Test2")
        self.repository.save(ing1)
        self.repository.save(ing2)

        command = ListDocumentsCommand()
        response = self.handler.handle_list_documents(command)

        for document in response.data["documents"]:
            assert "uuid" in document
            assert "name" in document

    def test_handle_list_documents_logs_info(self):
        """Test that list logs appropriate messages."""
        self.repository.save(DocumentEntity(name="Test"))

        command = ListDocumentsCommand()
        self.handler.handle_list_documents(command)

        assert self.logger.has_log_containing("Listing documents")

    def test_handle_list_documents_empty_console_output(self):
        """Test list empty prints appropriate message."""
        command = ListDocumentsCommand()

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.handler.handle_list_documents(command)
            output = sys.stdout.getvalue()

            assert "No documents" in output or "no documents" in output.lower()
        finally:
            sys.stdout = old_stdout

    # ==================== VERSION AND CONFIGURATION TESTS ====================

    def test_handler_version(self):
        """Test that handler has correct version."""
        assert self.handler.VERSION == "2.0.0"

    def test_handler_to_json_output(self):
        """Test changing json_output mode."""
        assert self.handler.json_output is False

        self.handler.to_json_output(True)
        assert self.handler.json_output is True

        self.handler.to_json_output(False)
        assert self.handler.json_output is False

    def test_handler_to_json_output_returns_self(self):
        """Test that to_json_output returns handler for chaining."""
        result = self.handler.to_json_output(True)

        assert result is self.handler

    # ==================== RESPONSE STRUCTURE TESTS ====================

    def test_create_response_has_meta(self):
        """Test that create response includes metadata."""
        command = CreateDocumentCommand(name="Test")

        response = self.handler.handle_create_document(command)

        assert response.meta is not None
        assert response.meta.version == "2.0.0"
        assert response.meta.timestamp is not None

    def test_get_response_has_meta(self):
        """Test that get response includes metadata."""
        self.repository.save(DocumentEntity(name="Test"))
        command = GetDocumentCommand(name="Test")

        response = self.handler.handle_get_document(command)

        assert response.meta is not None
        assert response.meta.version == "2.0.0"

    def test_list_response_has_meta(self):
        """Test that list response includes metadata."""
        command = ListDocumentsCommand()

        response = self.handler.handle_list_documents(command)

        assert response.meta is not None
        assert response.meta.version == "2.0.0"

    # ==================== INTEGRATION TESTS ====================

    def test_full_workflow_create_get_list(self):
        """Test complete workflow: create, get, list."""
        # Create
        create_cmd = CreateDocumentCommand(name="Workflow")
        create_response = self.handler.handle_create_document(create_cmd)
        assert create_response.status == "success"
        created_uuid = create_response.data["uuid"]

        # Get
        get_cmd = GetDocumentCommand(name="Workflow")
        get_response = self.handler.handle_get_document(get_cmd)
        assert get_response.status == "success"
        assert get_response.data["uuid"] == created_uuid

        # List
        list_cmd = ListDocumentsCommand()
        list_response = self.handler.handle_list_documents(list_cmd)
        assert list_response.status == "success"
        assert list_response.data["count"] == 1
        assert list_response.data["documents"][0]["name"] == "Workflow"

    def test_multiple_operations_in_sequence(self):
        """Test multiple operations work correctly in sequence."""
        # Create multiple
        self.handler.handle_create_document(CreateDocumentCommand(name="First"))
        self.handler.handle_create_document(CreateDocumentCommand(name="Second"))
        self.handler.handle_create_document(CreateDocumentCommand(name="Third"))

        # List all
        list_response = self.handler.handle_list_documents(ListDocumentsCommand())
        assert list_response.data["count"] == 3

        # Get each one
        get1 = self.handler.handle_get_document(GetDocumentCommand(name="First"))
        get2 = self.handler.handle_get_document(GetDocumentCommand(name="Second"))
        get3 = self.handler.handle_get_document(GetDocumentCommand(name="Third"))

        assert get1.status == "success"
        assert get2.status == "success"
        assert get3.status == "success"

    def test_json_mode_consistency_across_operations(self):
        """Test that JSON mode works consistently for all operations."""
        self.handler.json_output = True
        self.repository.save(DocumentEntity(name="Test"))

        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            # Create
            self.handler.handle_create_document(CreateDocumentCommand(name="JSON1"))
            output1 = sys.stdout.getvalue()
            json.loads(output1)  # Should not raise

            # Get
            sys.stdout = StringIO()
            self.handler.handle_get_document(GetDocumentCommand(name="Test"))
            output2 = sys.stdout.getvalue()
            json.loads(output2)  # Should not raise

            # List
            sys.stdout = StringIO()
            self.handler.handle_list_documents(ListDocumentsCommand())
            output3 = sys.stdout.getvalue()
            json.loads(output3)  # Should not raise
        finally:
            sys.stdout = old_stdout




class TestCliDTOs:
    """Test suite for CLI DTOs."""

    def test_create_document_command_with_name(self):
        """Test CreateDocumentCommand with name."""
        command = CreateDocumentCommand(name="Test")

        assert command.name == "Test"

    def test_create_document_command_without_name(self):
        """Test CreateDocumentCommand without name (None)."""
        command = CreateDocumentCommand()

        assert command.name is None

    def test_get_document_command_with_name(self):
        """Test GetDocumentCommand with name."""
        command = GetDocumentCommand(name="Test")

        assert command.name == "Test"

    def test_get_document_command_without_name(self):
        """Test GetDocumentCommand without name."""
        command = GetDocumentCommand()

        assert command.name is None

    def test_list_documents_command(self):
        """Test ListDocumentsCommand has no parameters."""
        command = ListDocumentsCommand()

        # Should be instantiable with no args
        assert command is not None

    def test_all_commands_are_dataclasses(self):
        """Test that all command DTOs are dataclasses."""
        from dataclasses import is_dataclass

        assert is_dataclass(CreateDocumentCommand)
        assert is_dataclass(GetDocumentCommand)
        assert is_dataclass(ListDocumentsCommand)

