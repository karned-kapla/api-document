"""
Pytest fixtures shared across core module tests.
"""

import pytest

from tests.test_helpers import InMemoryDocumentRepository, TestLogger


@pytest.fixture
def repository():
    """Provide a fresh in-memory document repository for each test."""
    return InMemoryDocumentRepository()


@pytest.fixture
def logger():
    """Provide a fresh test logger for each test."""
    return TestLogger()

