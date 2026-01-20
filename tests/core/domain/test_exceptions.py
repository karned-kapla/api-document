"""Tests for domain exceptions."""

import pytest

from core.domain.exceptions import DomainError


def test_domain_error_can_be_instantiated():
    """Test that DomainError can be instantiated."""
    error = DomainError("Test error message")
    assert str(error) == "Test error message"


def test_domain_error_can_be_raised():
    """Test that DomainError can be raised."""
    with pytest.raises(DomainError) as exc_info:
        raise DomainError("Something went wrong")

    assert "Something went wrong" in str(exc_info.value)


def test_domain_error_is_exception():
    """Test that DomainError is an Exception."""
    error = DomainError("Test")
    assert isinstance(error, Exception)

