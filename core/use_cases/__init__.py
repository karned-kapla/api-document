"""Use cases package.

This package contains all the application use cases, each in its own file.
Each use case encapsulates a specific business operation.

Use cases are organized as follows:
- document_create.py: Creating new documents
- document_get.py: Retrieving documents
- document_list.py: Listing all documents
- document.py: Service facade coordinating all use cases
"""

from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase

__all__ = [
    'DocumentUseCases',
    'CreateDocumentUseCase',
    'GetDocumentUseCase',
    'ListDocumentsUseCase',
]
