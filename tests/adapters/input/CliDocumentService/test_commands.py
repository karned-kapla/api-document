"""
Tests for CLI Command Registry.
"""

import pytest
import argparse
from unittest.mock import Mock, MagicMock

from adapters.input.CliDocumentService.commands import CommandRegistry
from adapters.input.CliDocumentService.handlers import DocumentCommandHandler
from adapters.input.CliDocumentService.dtos import (
    CreateDocumentCommand,
    GetDocumentCommand,
    ListDocumentsCommand
)
from adapters.common.response_models import DataclassStandardResponse
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestCommandRegistry:
    """Test suite for CommandRegistry."""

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

        self.registry = CommandRegistry(
            handler=self.handler,
            program_name="test-program"
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_registry_initialization(self):
        """Test that registry is properly initialized."""
        assert self.registry.handler == self.handler
        assert self.registry.program_name == "test-program"

    def test_create_create_command_parser(self):
        """Test create command parser creation."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        create_parser = self.registry.create_create_command_parser(subparsers)

        assert create_parser is not None

    def test_create_command_parser_has_name_argument(self):
        """Test that create command parser has name argument."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create", "--name", "Tomate"])
        assert args.name == "Tomate"

    def test_create_command_parser_name_is_optional(self):
        """Test that create command name argument is optional."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create"])
        assert not hasattr(args, 'name') or args.name is None

    def test_create_get_command_parser(self):
        """Test get command parser creation."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        get_parser = self.registry.create_get_command_parser(subparsers)

        assert get_parser is not None

    def test_get_command_parser_has_name_argument(self):
        """Test that get command parser has name argument."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get", "--name", "Carotte"])
        assert args.name == "Carotte"

    def test_get_command_parser_name_is_optional(self):
        """Test that get command name argument is optional."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get"])
        assert not hasattr(args, 'name') or args.name is None

    def test_create_list_command_parser(self):
        """Test list command parser creation."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers()

        list_parser = self.registry.create_list_command_parser(subparsers)

        assert list_parser is not None

    def test_list_command_parser_no_arguments(self):
        """Test that list command parser has no required arguments."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")

        self.registry.create_list_command_parser(subparsers)

        args = parser.parse_args(["list"])
        assert args.command == "list"

    def test_execute_create_success(self):
        """Test executing create command successfully."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create", "--name", "Tomate"])
        exit_code = args.func(args)

        assert exit_code == 0
        assert self.repository.count() == 1

    def test_execute_create_error_returns_non_zero(self):
        """Test executing create command with error returns non-zero."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create", "--name", ""])
        exit_code = args.func(args)

        assert exit_code == 1

    def test_execute_get_success(self):
        """Test executing get command successfully."""
        from core.domain.document_entity import DocumentEntity
        self.repository.save(DocumentEntity(name="Carotte"))

        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get", "--name", "Carotte"])
        exit_code = args.func(args)

        assert exit_code == 0

    def test_execute_get_not_found_returns_non_zero(self):
        """Test executing get command when not found returns non-zero."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get", "--name", "NonExistent"])
        exit_code = args.func(args)

        assert exit_code == 1

    def test_execute_list_success(self):
        """Test executing list command successfully."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_list_command_parser(subparsers)

        args = parser.parse_args(["list"])
        exit_code = args.func(args)

        assert exit_code == 0

    def test_register_all_commands(self):
        """Test registering all commands."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")

        self.registry.register_all_commands(subparsers)

        # Test that all commands can be parsed
        args_create = parser.parse_args(["create", "--name", "Test"])
        args_get = parser.parse_args(["get", "--name", "Test"])
        args_list = parser.parse_args(["list"])

        assert args_create.command == "create"
        assert args_get.command == "get"
        assert args_list.command == "list"

    def test_create_command_has_func_attribute(self):
        """Test that create command has func attribute set."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create", "--name", "Test"])

        assert hasattr(args, 'func')
        assert callable(args.func)

    def test_get_command_has_func_attribute(self):
        """Test that get command has func attribute set."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get", "--name", "Test"])

        assert hasattr(args, 'func')
        assert callable(args.func)

    def test_list_command_has_func_attribute(self):
        """Test that list command has func attribute set."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_list_command_parser(subparsers)

        args = parser.parse_args(["list"])

        assert hasattr(args, 'func')
        assert callable(args.func)

    def test_create_command_short_name_flag(self):
        """Test create command supports -n short flag."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_create_command_parser(subparsers)

        args = parser.parse_args(["create", "-n", "Tomate"])

        assert args.name == "Tomate"

    def test_get_command_short_name_flag(self):
        """Test get command supports -n short flag."""
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        self.registry.create_get_command_parser(subparsers)

        args = parser.parse_args(["get", "-n", "Carotte"])

        assert args.name == "Carotte"

