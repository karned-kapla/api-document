"""
Tests for CLI Document Adapter.
"""

import pytest
import sys
from io import StringIO
from unittest.mock import Mock, patch

from adapters.input.CliDocumentService.cli_document_adapter import CliDocumentAdapter
from adapters.input.CliDocumentService.handlers import DocumentCommandHandler
from adapters.input.CliDocumentService.commands import CommandRegistry
from core.domain.document_entity import DocumentEntity
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestCliDocumentAdapter:
    """Test suite for CliDocumentAdapter."""

    def setup_method(self):
        """Setup test dependencies for each test."""
        self.repository = InMemoryDocumentRepository()
        self.logger = TestLogger()

        create_usecase = CreateDocumentUseCase(self.repository, self.logger)
        get_usecase = GetDocumentUseCase(self.repository, self.logger)
        list_usecase = ListDocumentsUseCase(self.repository, self.logger)

        self.service = DocumentUseCases(
            create_usecase=create_usecase,
            get_usecase=get_usecase,
            list_usecase=list_usecase,
            logger=self.logger
        )

        self.handler = DocumentCommandHandler(
            logger=self.logger,
            document_service=self.service,
            json_output=False
        )

        self.adapter = CliDocumentAdapter(
            logger=self.logger,
            handler=self.handler
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_adapter_initialization(self):
        """Test that adapter is properly initialized."""
        assert self.adapter.logger == self.logger
        assert self.adapter.handler == self.handler
        assert isinstance(self.adapter.command_registry, CommandRegistry)
        assert self.adapter.json_output is False

    def test_adapter_version(self):
        """Test adapter version constant."""
        assert self.adapter.VERSION == "2.0.0"

    def test_adapter_program_name(self):
        """Test adapter program name constant."""
        assert self.adapter.PROGRAM_NAME == "document-document"

    def test_adapter_description(self):
        """Test adapter description constant."""
        assert "document" in self.adapter.DESCRIPTION.lower()

    def test_print_custom_help(self):
        """Test custom help message printing."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.adapter.print_custom_help()
            output = sys.stdout.getvalue()

            assert "USAGE" in output
            assert "CORE COMMANDS" in output
            assert "create" in output
            assert "get" in output
            assert "list" in output
            assert "GLOBAL FLAGS" in output
            assert "--json" in output
            assert "EXAMPLES" in output
        finally:
            sys.stdout = old_stdout

    def test_create_argument_parser(self):
        """Test argument parser creation."""
        parser = self.adapter.create_argument_parser()

        assert parser is not None
        assert parser.prog == "document-document"

    def test_run_without_arguments_shows_help(self):
        """Test that running without arguments shows help."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run([])
            output = sys.stdout.getvalue()

            assert exit_code == 0
            assert "USAGE" in output
        finally:
            sys.stdout = old_stdout

    def test_run_with_help_flag(self):
        """Test running with --help flag."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run(["--help"])
            output = sys.stdout.getvalue()

            assert exit_code == 0
            assert "USAGE" in output
        finally:
            sys.stdout = old_stdout

    def test_run_with_version_flag(self):
        """Test running with --version flag."""
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            # Version flag triggers SystemExit via argparse
            exit_code = self.adapter.run(["--version"])
            # If it doesn't exit, check output
            output = sys.stdout.getvalue()
            assert "2.0.0" in output or exit_code == 0
        except SystemExit as e:
            # This is expected - argparse exits with 0 for --version
            assert e.code == 0
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    def test_run_create_command_success(self):
        """Test running create command successfully."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run(["create", "--name", "Tomate"])

            assert exit_code == 0
            assert self.repository.count() == 1
        finally:
            sys.stdout = old_stdout

    def test_run_get_command_success(self):
        """Test running get command successfully."""
        self.repository.save(DocumentEntity(name="Carotte"))

        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run(["get", "--name", "Carotte"])
            output = sys.stdout.getvalue()

            assert exit_code == 0
            assert "Carotte" in output
        finally:
            sys.stdout = old_stdout

    def test_run_list_command_success(self):
        """Test running list command successfully."""
        self.repository.save(DocumentEntity(name="Tomate"))
        self.repository.save(DocumentEntity(name="Carotte"))

        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run(["list"])
            output = sys.stdout.getvalue()

            assert exit_code == 0
            assert "Tomate" in output
            assert "Carotte" in output
        finally:
            sys.stdout = old_stdout

    def test_run_with_json_flag(self):
        """Test running with --json flag."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exit_code = self.adapter.run(["--json", "create", "--name", "Tomate"])
            output = sys.stdout.getvalue()

            assert exit_code == 0
            assert '"status"' in output
            assert '"success"' in output
        finally:
            sys.stdout = old_stdout

    def test_run_json_flag_sets_handler_json_output(self):
        """Test that --json flag updates handler's json_output."""
        self.adapter.run(["--json", "list"])

        assert self.adapter.json_output is True
        assert self.handler.json_output is True

    def test_run_unknown_command_shows_help(self):
        """Test that unknown command shows help."""
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            exit_code = self.adapter.run(["unknown"])

            assert exit_code != 0
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    def test_run_create_without_name_prompts_interactive(self):
        """Test create without name enters interactive mode."""
        with patch('builtins.input', return_value='Tomate'):
            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                exit_code = self.adapter.run(["create"])

                assert exit_code == 0
                assert self.repository.count() == 1
            finally:
                sys.stdout = old_stdout

    def test_run_get_without_name_prompts_interactive(self):
        """Test get without name enters interactive mode."""
        self.repository.save(DocumentEntity(name="Carotte"))

        with patch('builtins.input', return_value='Carotte'):
            old_stdout = sys.stdout
            sys.stdout = StringIO()

            try:
                exit_code = self.adapter.run(["get"])
                output = sys.stdout.getvalue()

                assert exit_code == 0
                assert "Carotte" in output
            finally:
                sys.stdout = old_stdout

    def test_run_logs_command_execution_without_json(self):
        """Test that command execution is logged when not in JSON mode."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.adapter.run(["create", "--name", "Tomate"])

            assert self.logger.has_log_containing("create")
        finally:
            sys.stdout = old_stdout

    def test_run_does_not_log_command_in_json_mode(self):
        """Test that command execution is not logged in JSON mode."""
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            self.adapter.run(["--json", "create", "--name", "Tomate"])

            assert not self.logger.has_log_containing("Executing command")
        finally:
            sys.stdout = old_stdout

    def test_run_with_subcommand_help(self):
        """Test running help for a specific subcommand."""
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            # Help flag triggers SystemExit via argparse
            exit_code = self.adapter.run(["create", "--help"])
            output = sys.stdout.getvalue()
            # Either exits cleanly or shows help text
            assert exit_code == 0 or "create" in output.lower()
        except SystemExit as e:
            # This is expected - argparse exits with 0 for --help
            assert e.code == 0
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

