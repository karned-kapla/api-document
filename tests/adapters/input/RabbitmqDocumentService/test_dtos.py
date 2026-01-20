"""
Tests for RabbitMQ DTOs.
"""

import pytest

from adapters.input.RabbitmqDocumentService.dtos import (
    RabbitmqMessage,
    CreateDocumentMessage,
    GetDocumentMessage,
    ListDocumentsMessage,
    DocumentData,
    RabbitmqResponse,
    CreateDocumentResponse,
    GetDocumentResponse,
    ListDocumentsResponse
)
from adapters.common.response_models import DataclassStandardResponse


class TestRabbitmqMessage:
    """Test suite for RabbitmqMessage."""

    def test_rabbitmq_message_creation(self):
        """Test creating RabbitMQ message."""
        message = RabbitmqMessage(
            command="create",
            data={"name": "Tomate"}
        )

        assert message.command == "create"
        assert message.data == {"name": "Tomate"}

    def test_rabbitmq_message_is_dataclass(self):
        """Test that RabbitmqMessage is a dataclass."""
        message = RabbitmqMessage(command="test", data={})

        assert hasattr(message, '__dataclass_fields__')


class TestCreateDocumentMessage:
    """Test suite for CreateDocumentMessage."""

    def test_create_document_message_creation(self):
        """Test creating create document message."""
        message = CreateDocumentMessage(name="Tomate")

        assert message.name == "Tomate"

    def test_create_document_message_from_dict(self):
        """Test creating message from dictionary."""
        data = {"name": "Carotte"}
        message = CreateDocumentMessage.from_dict(data)

        assert message.name == "Carotte"

    def test_create_document_message_from_dict_missing_name(self):
        """Test creating message from dict without name."""
        data = {}
        message = CreateDocumentMessage.from_dict(data)

        assert message.name == ""

    def test_create_document_message_is_dataclass(self):
        """Test that CreateDocumentMessage is a dataclass."""
        message = CreateDocumentMessage(name="Test")

        assert hasattr(message, '__dataclass_fields__')


class TestGetDocumentMessage:
    """Test suite for GetDocumentMessage."""

    def test_get_document_message_creation(self):
        """Test creating get document message."""
        message = GetDocumentMessage(name="Tomate")

        assert message.name == "Tomate"

    def test_get_document_message_from_dict(self):
        """Test creating message from dictionary."""
        data = {"name": "Carotte"}
        message = GetDocumentMessage.from_dict(data)

        assert message.name == "Carotte"

    def test_get_document_message_from_dict_missing_name(self):
        """Test creating message from dict without name."""
        data = {}
        message = GetDocumentMessage.from_dict(data)

        assert message.name == ""

    def test_get_document_message_is_dataclass(self):
        """Test that GetDocumentMessage is a dataclass."""
        message = GetDocumentMessage(name="Test")

        assert hasattr(message, '__dataclass_fields__')


class TestListDocumentsMessage:
    """Test suite for ListDocumentsMessage."""

    def test_list_documents_message_creation(self):
        """Test creating list documents message."""
        message = ListDocumentsMessage()

        assert isinstance(message, ListDocumentsMessage)

    def test_list_documents_message_from_dict(self):
        """Test creating message from dictionary."""
        data = {}
        message = ListDocumentsMessage.from_dict(data)

        assert isinstance(message, ListDocumentsMessage)

    def test_list_documents_message_from_dict_with_data(self):
        """Test creating message from dict with extra data."""
        data = {"extra": "value"}
        message = ListDocumentsMessage.from_dict(data)

        assert isinstance(message, ListDocumentsMessage)

    def test_list_documents_message_is_dataclass(self):
        """Test that ListDocumentsMessage is a dataclass."""
        message = ListDocumentsMessage()

        assert hasattr(message, '__dataclass_fields__')


class TestDocumentData:
    """Test suite for DocumentData."""

    def test_document_data_creation(self):
        """Test creating document data."""
        data = DocumentData(uuid="123-456", name="Tomate")

        assert data.uuid == "123-456"
        assert data.name == "Tomate"

    def test_document_data_to_dict(self):
        """Test converting document data to dictionary."""
        data = DocumentData(uuid="123-456", name="Carotte")

        result = data.to_dict()

        assert result == {"uuid": "123-456", "name": "Carotte"}
        assert isinstance(result, dict)

    def test_document_data_is_dataclass(self):
        """Test that DocumentData is a dataclass."""
        data = DocumentData(uuid="123", name="Test")

        assert hasattr(data, '__dataclass_fields__')


class TestRabbitmqResponse:
    """Test suite for RabbitmqResponse type alias."""

    def test_rabbitmq_response_is_alias(self):
        """Test that RabbitmqResponse is an alias for DataclassStandardResponse."""
        assert RabbitmqResponse is DataclassStandardResponse

    def test_rabbitmq_response_can_create_success(self):
        """Test using RabbitmqResponse to create success response."""
        response = RabbitmqResponse.success(
            data={"uuid": "123", "name": "Tomate"},
            version="2.0.0"
        )

        assert response.status == "success"
        assert response.data == {"uuid": "123", "name": "Tomate"}

    def test_rabbitmq_response_can_create_error(self):
        """Test using RabbitmqResponse to create error response."""
        response = RabbitmqResponse.create_error(
            code="NOT_FOUND",
            message="Not found",
            detail="Document not found",
            version="2.0.0"
        )

        assert response.status == "error"
        assert response.error.code == "NOT_FOUND"


class TestCreateDocumentResponse:
    """Test suite for CreateDocumentResponse."""

    def test_create_document_response_is_standard_response(self):
        """Test that CreateDocumentResponse extends DataclassStandardResponse."""
        response = CreateDocumentResponse.success(
            data={"name": "Tomate"},
            version="2.0.0"
        )

        assert isinstance(response, DataclassStandardResponse)
        assert response.status == "success"


class TestGetDocumentResponse:
    """Test suite for GetDocumentResponse."""

    def test_get_document_response_is_standard_response(self):
        """Test that GetDocumentResponse extends DataclassStandardResponse."""
        response = GetDocumentResponse.success(
            data={"name": "Carotte"},
            version="2.0.0"
        )

        assert isinstance(response, DataclassStandardResponse)
        assert response.status == "success"


class TestListDocumentsResponse:
    """Test suite for ListDocumentsResponse."""

    def test_list_documents_response_is_standard_response(self):
        """Test that ListDocumentsResponse extends DataclassStandardResponse."""
        response = ListDocumentsResponse.success(
            data={"documents": [], "count": 0},
            version="2.0.0"
        )

        assert isinstance(response, DataclassStandardResponse)
        assert response.status == "success"

