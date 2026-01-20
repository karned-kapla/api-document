"""
Tests for response models (DataclassStandardResponse, ResponseBuilder, ErrorCode).
"""

from datetime import datetime

from adapters.common.response_models import (
    DataclassStandardResponse,
    DataclassResponseMeta,
    DataclassErrorDetail,
    ResponseBuilder,
    ErrorCode
)


class TestDataclassResponseMeta:
    """Test suite for DataclassResponseMeta."""

    def test_create_response_meta(self):
        """Test creating response metadata."""
        meta = DataclassResponseMeta(
            timestamp="2025-12-31T10:00:00Z",
            version="2.0.0"
        )

        assert meta.timestamp == "2025-12-31T10:00:00Z"
        assert meta.version == "2.0.0"

    def test_response_meta_to_dict(self):
        """Test converting response metadata to dictionary."""
        meta = DataclassResponseMeta(
            timestamp="2025-12-31T10:00:00Z",
            version="2.0.0"
        )

        result = meta.to_dict()

        assert result == {
            "timestamp": "2025-12-31T10:00:00Z",
            "version": "2.0.0"
        }
        assert isinstance(result, dict)


class TestDataclassErrorDetail:
    """Test suite for DataclassErrorDetail."""

    def test_create_error_detail_without_detail(self):
        """Test creating error detail without additional detail."""
        error = DataclassErrorDetail(
            code="VALIDATION_ERROR",
            message="Invalid input"
        )

        assert error.code == "VALIDATION_ERROR"
        assert error.message == "Invalid input"
        assert error.detail is None

    def test_create_error_detail_with_detail(self):
        """Test creating error detail with additional detail."""
        error = DataclassErrorDetail(
            code="NOT_FOUND",
            message="Resource not found",
            detail="Document 'Tomate' does not exist"
        )

        assert error.code == "NOT_FOUND"
        assert error.message == "Resource not found"
        assert error.detail == "Document 'Tomate' does not exist"

    def test_error_detail_to_dict_without_detail(self):
        """Test converting error detail to dict without additional detail."""
        error = DataclassErrorDetail(
            code="INTERNAL_ERROR",
            message="Something went wrong"
        )

        result = error.to_dict()

        assert result == {
            "code": "INTERNAL_ERROR",
            "message": "Something went wrong"
        }
        assert "detail" not in result

    def test_error_detail_to_dict_with_detail(self):
        """Test converting error detail to dict with additional detail."""
        error = DataclassErrorDetail(
            code="VALIDATION_ERROR",
            message="Invalid data",
            detail="Name cannot be empty"
        )

        result = error.to_dict()

        assert result == {
            "code": "VALIDATION_ERROR",
            "message": "Invalid data",
            "detail": "Name cannot be empty"
        }


class TestDataclassStandardResponse:
    """Test suite for DataclassStandardResponse."""

    def test_create_success_response(self):
        """Test creating a success response using class method."""
        response = DataclassStandardResponse.success(
            data={"uuid": "123", "name": "Tomate"},
            version="2.0.0"
        )

        assert response.status == "success"
        assert response.data == {"uuid": "123", "name": "Tomate"}
        assert response.error is None
        assert response.meta is not None
        assert response.meta.version == "2.0.0"

    def test_create_error_response(self):
        """Test creating an error response using class method."""
        response = DataclassStandardResponse.create_error(
            code="NOT_FOUND",
            message="Resource not found",
            detail="Document not found",
            version="2.0.0"
        )

        assert response.status == "error"
        assert response.data is None
        assert response.error is not None
        assert response.error.code == "NOT_FOUND"
        assert response.error.message == "Resource not found"
        assert response.error.detail == "Document not found"
        assert response.meta.version == "2.0.0"

    def test_success_response_to_dict(self):
        """Test converting success response to dictionary."""
        response = DataclassStandardResponse.success(
            data={"uuid": "123", "name": "Carotte"},
            version="2.0.0"
        )

        result = response.to_dict()

        assert result["status"] == "success"
        assert result["data"] == {"uuid": "123", "name": "Carotte"}
        assert "error" not in result
        assert "meta" in result
        assert result["meta"]["version"] == "2.0.0"

    def test_error_response_to_dict(self):
        """Test converting error response to dictionary."""
        response = DataclassStandardResponse.create_error(
            code="VALIDATION_ERROR",
            message="Invalid input",
            detail="Name is required"
        )

        result = response.to_dict()

        assert result["status"] == "error"
        assert "data" not in result
        assert "error" in result
        assert result["error"]["code"] == "VALIDATION_ERROR"
        assert result["error"]["message"] == "Invalid input"
        assert result["error"]["detail"] == "Name is required"

    def test_success_response_includes_timestamp(self):
        """Test that success response includes timestamp."""
        response = DataclassStandardResponse.success(
            data={"test": "data"}
        )

        assert response.meta.timestamp is not None
        # Verify it's a valid ISO format timestamp
        assert "T" in response.meta.timestamp
        assert "Z" in response.meta.timestamp or "+" in response.meta.timestamp

    def test_error_response_includes_timestamp(self):
        """Test that error response includes timestamp."""
        response = DataclassStandardResponse.create_error(
            code="ERROR",
            message="Test error"
        )

        assert response.meta.timestamp is not None
        assert "T" in response.meta.timestamp

    def test_success_response_default_version(self):
        """Test that success response uses default version."""
        response = DataclassStandardResponse.success(data={"test": "data"})

        assert response.meta.version == "2.0.0"

    def test_error_response_default_version(self):
        """Test that error response uses default version."""
        response = DataclassStandardResponse.create_error(
            code="ERROR",
            message="Test"
        )

        assert response.meta.version == "2.0.0"

    def test_success_response_custom_version(self):
        """Test success response with custom version."""
        response = DataclassStandardResponse.success(
            data={"test": "data"},
            version="3.0.0"
        )

        assert response.meta.version == "3.0.0"

    def test_error_response_custom_version(self):
        """Test error response with custom version."""
        response = DataclassStandardResponse.create_error(
            code="ERROR",
            message="Test",
            version="3.0.0"
        )

        assert response.meta.version == "3.0.0"

    def test_error_response_without_detail(self):
        """Test error response without additional detail."""
        response = DataclassStandardResponse.create_error(
            code="ERROR",
            message="Simple error"
        )

        result = response.to_dict()

        assert result["error"]["code"] == "ERROR"
        assert result["error"]["message"] == "Simple error"
        # detail should not be in the dict if None
        assert "detail" not in result["error"]

    def test_manual_response_creation(self):
        """Test manually creating a response."""
        meta = DataclassResponseMeta(
            timestamp="2025-12-31T10:00:00Z",
            version="1.0.0"
        )

        response = DataclassStandardResponse(
            status="success",
            data={"manual": "creation"},
            meta=meta
        )

        assert response.status == "success"
        assert response.data == {"manual": "creation"}
        assert response.meta.version == "1.0.0"


class TestResponseBuilder:
    """Test suite for ResponseBuilder."""

    def test_create_builder_default_version(self):
        """Test creating builder with default version."""
        builder = ResponseBuilder()

        # Version should be accessible (it's stored internally)
        response = builder.success(data={"test": "data"})
        assert response["meta"]["version"] == "2.0.0"

    def test_create_builder_custom_version(self):
        """Test creating builder with custom version."""
        builder = ResponseBuilder(version="3.0.0")

        response = builder.success(data={"test": "data"})
        assert response["meta"]["version"] == "3.0.0"

    def test_builder_success_response(self):
        """Test building success response."""
        builder = ResponseBuilder()

        response = builder.success(data={"uuid": "123", "name": "Oignon"})

        assert response["status"] == "success"
        assert response["data"] == {"uuid": "123", "name": "Oignon"}
        assert "error" not in response
        assert "meta" in response
        assert "timestamp" in response["meta"]
        assert "version" in response["meta"]

    def test_builder_error_response_without_detail(self):
        """Test building error response without detail."""
        builder = ResponseBuilder()

        response = builder.build_error(
            code="NOT_FOUND",
            message="Resource not found"
        )

        assert response["status"] == "error"
        assert "data" not in response
        assert "error" in response
        assert response["error"]["code"] == "NOT_FOUND"
        assert response["error"]["message"] == "Resource not found"
        assert "detail" not in response["error"]

    def test_builder_error_response_with_detail(self):
        """Test building error response with detail."""
        builder = ResponseBuilder()

        response = builder.build_error(
            code="VALIDATION_ERROR",
            message="Invalid input",
            detail="Name must not be empty"
        )

        assert response["status"] == "error"
        assert response["error"]["code"] == "VALIDATION_ERROR"
        assert response["error"]["message"] == "Invalid input"
        assert response["error"]["detail"] == "Name must not be empty"

    def test_builder_includes_timestamp(self):
        """Test that builder includes timestamp in responses."""
        builder = ResponseBuilder()

        success = builder.success(data={"test": "data"})
        error = builder.build_error(code="ERROR", message="Test")

        assert "timestamp" in success["meta"]
        assert "timestamp" in error["meta"]

        # Verify ISO format
        assert "T" in success["meta"]["timestamp"]
        assert "T" in error["meta"]["timestamp"]

    def test_builder_multiple_responses(self):
        """Test creating multiple responses with same builder."""
        builder = ResponseBuilder(version="1.5.0")

        response1 = builder.success(data={"id": 1})
        response2 = builder.success(data={"id": 2})
        response3 = builder.build_error(code="ERROR", message="Test")

        assert response1["meta"]["version"] == "1.5.0"
        assert response2["meta"]["version"] == "1.5.0"
        assert response3["meta"]["version"] == "1.5.0"

        assert response1["data"] == {"id": 1}
        assert response2["data"] == {"id": 2}

    def test_builder_success_returns_dict(self):
        """Test that success method returns a dictionary."""
        builder = ResponseBuilder()

        response = builder.success(data={"test": "data"})

        assert isinstance(response, dict)

    def test_builder_error_returns_dict(self):
        """Test that build_error method returns a dictionary."""
        builder = ResponseBuilder()

        response = builder.build_error(code="ERROR", message="Test")

        assert isinstance(response, dict)

    def test_builder_success_with_complex_data(self):
        """Test builder with complex nested data."""
        builder = ResponseBuilder()

        complex_data = {
            "uuid": "123",
            "name": "Test",
            "metadata": {
                "created_at": "2025-12-31",
                "tags": ["tag1", "tag2"]
            }
        }

        response = builder.success(data=complex_data)

        assert response["data"] == complex_data
        assert response["data"]["metadata"]["tags"] == ["tag1", "tag2"]


class TestErrorCode:
    """Test suite for ErrorCode constants."""

    def test_validation_error_code(self):
        """Test VALIDATION_ERROR constant."""
        assert ErrorCode.VALIDATION_ERROR == "VALIDATION_ERROR"

    def test_not_found_code(self):
        """Test NOT_FOUND constant."""
        assert ErrorCode.NOT_FOUND == "NOT_FOUND"

    def test_already_exists_code(self):
        """Test ALREADY_EXISTS constant."""
        assert ErrorCode.ALREADY_EXISTS == "ALREADY_EXISTS"

    def test_internal_error_code(self):
        """Test INTERNAL_ERROR constant."""
        assert ErrorCode.INTERNAL_ERROR == "INTERNAL_ERROR"

    def test_invalid_input_code(self):
        """Test INVALID_INPUT constant."""
        assert ErrorCode.INVALID_INPUT == "INVALID_INPUT"

    def test_unauthorized_code(self):
        """Test UNAUTHORIZED constant."""
        assert ErrorCode.UNAUTHORIZED == "UNAUTHORIZED"

    def test_forbidden_code(self):
        """Test FORBIDDEN constant."""
        assert ErrorCode.FORBIDDEN == "FORBIDDEN"

    def test_error_codes_are_strings(self):
        """Test that all error codes are strings."""
        assert isinstance(ErrorCode.VALIDATION_ERROR, str)
        assert isinstance(ErrorCode.NOT_FOUND, str)
        assert isinstance(ErrorCode.ALREADY_EXISTS, str)
        assert isinstance(ErrorCode.INTERNAL_ERROR, str)
        assert isinstance(ErrorCode.INVALID_INPUT, str)
        assert isinstance(ErrorCode.UNAUTHORIZED, str)
        assert isinstance(ErrorCode.FORBIDDEN, str)

    def test_use_error_code_in_response(self):
        """Test using ErrorCode constants in response creation."""
        response = DataclassStandardResponse.create_error(
            code=ErrorCode.VALIDATION_ERROR,
            message="Test validation"
        )

        assert response.error.code == "VALIDATION_ERROR"

    def test_use_error_code_in_builder(self):
        """Test using ErrorCode constants with ResponseBuilder."""
        builder = ResponseBuilder()

        response = builder.build_error(
            code=ErrorCode.NOT_FOUND,
            message="Resource not found"
        )

        assert response["error"]["code"] == "NOT_FOUND"


class TestResponseIntegration:
    """Integration tests for response models working together."""

    def test_full_success_workflow(self):
        """Test complete success response workflow."""
        # Create response
        response = DataclassStandardResponse.success(
            data={"uuid": "123", "name": "Basilic"},
            version="2.0.0"
        )

        # Convert to dict
        result = response.to_dict()

        # Verify structure
        assert result["status"] == "success"
        assert result["data"]["name"] == "Basilic"
        assert result["meta"]["version"] == "2.0.0"
        assert "timestamp" in result["meta"]
        assert "error" not in result

    def test_full_error_workflow(self):
        """Test complete error response workflow."""
        # Create response
        response = DataclassStandardResponse.create_error(
            code=ErrorCode.NOT_FOUND,
            message="Document not found",
            detail="Document 'Unknown' does not exist",
            version="2.0.0"
        )

        # Convert to dict
        result = response.to_dict()

        # Verify structure
        assert result["status"] == "error"
        assert result["error"]["code"] == "NOT_FOUND"
        assert result["error"]["message"] == "Document not found"
        assert result["error"]["detail"] == "Document 'Unknown' does not exist"
        assert result["meta"]["version"] == "2.0.0"
        assert "data" not in result

    def test_builder_and_dataclass_consistency(self):
        """Test that Builder and Dataclass produce similar structures."""
        # Using Builder
        builder = ResponseBuilder(version="2.0.0")
        builder_success = builder.success(data={"id": 1})

        # Using Dataclass
        dataclass_success = DataclassStandardResponse.success(
            data={"id": 1},
            version="2.0.0"
        ).to_dict()

        # Both should have same structure
        assert builder_success["status"] == dataclass_success["status"]
        assert builder_success["data"] == dataclass_success["data"]
        assert builder_success["meta"]["version"] == dataclass_success["meta"]["version"]

    def test_multiple_error_codes_in_responses(self):
        """Test using different error codes in different responses."""
        responses = [
            DataclassStandardResponse.create_error(
                code=ErrorCode.VALIDATION_ERROR,
                message="Validation failed"
            ),
            DataclassStandardResponse.create_error(
                code=ErrorCode.NOT_FOUND,
                message="Not found"
            ),
            DataclassStandardResponse.create_error(
                code=ErrorCode.INTERNAL_ERROR,
                message="Internal error"
            )
        ]

        assert responses[0].error.code == "VALIDATION_ERROR"
        assert responses[1].error.code == "NOT_FOUND"
        assert responses[2].error.code == "INTERNAL_ERROR"

