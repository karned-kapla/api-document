"""
Command handlers for the CLI adapter.

This module contains all business logic for handling CLI commands.
"""


from adapters.common.response_models import DataclassStandardResponse, ErrorCode
from core.ports.input.document_service import DocumentService
from core.ports.output.logger import LogLevel

from .dtos import CliResponse, CreateDocumentCommand, GetDocumentCommand, ListDocumentsCommand


def _print_document(document, prefix: str = "") -> None:
    """
    Print document information to console in a standardized format.

    Format: UUID on first line, name on second line.

    Args:
        document: Document entity to display
        prefix: Optional prefix to add before the output
    """
    if prefix:
        print(f"{prefix} {document.uuid} {document.name}")
    else:
        print(f"\n{document.uuid} {document.name}")


def _print_document_list(documents: list) -> None:
    """
    Print a list of documents to console in a standardized format.

    Args:
        documents: List of document entities to display
    """
    if not documents:
        print("\n📋 No documents registered.")
        return

    print("\n📋 Documents:")
    print("=" * 60)
    for idx, document in enumerate(documents, start = 1):
        _print_document(document, prefix = f"  {idx}.")
    print("=" * 60)
    print(f"✅ Total: {len(documents)} document(s)\n")


def _prompt_for_document_name() -> str | None:
    """
    Interactively prompt user for document name.

    Returns:
        Document name entered by user
    """
    print("\n✨ Create a new document")
    print("=" * 40)

    while True:
        name = input("\n? Document name: ").strip()

        if not name:
            print("❌ Document name cannot be empty. Please try again.")
            continue

        if len(name) > 200:
            print("❌ Document name is too long (max 200 characters). Please try again.")
            continue

        return name


def _prompt_for_search_name() -> str | None:
    """
    Interactively prompt user for document name to search.

    Returns:
        Document name entered by user
    """
    print("\n🔍 Search for an document")
    print("=" * 40)

    while True:
        name: str = input("\n? Document name to search: ").strip()

        if not name:
            print("❌ Document name cannot be empty. Please try again.")
            continue

        assert name is not None and isinstance(name, str)
        return name
class DocumentCommandHandler:
    """
    Handler for document-related CLI commands.

    This class contains the business logic for processing CLI commands
    and coordinating with the application core.
    """

    VERSION = "2.0.0"

    def __init__(self, logger, document_service: DocumentService, json_output: bool = False):
        """
        Initialize the command handler.

        Args:
            container: Dependency injection container
            json_output: Whether to output in JSON format
        """
        self.logger = logger
        self.document_service = document_service
        self.json_output = json_output

    def to_json_output(self, json_output: bool) -> "DocumentCommandHandler":
        self.json_output = json_output
        return self

    def handle_create_document(self, command: CreateDocumentCommand) -> CliResponse:
        """
        Handle document creation command.

        Args:
            command: Create document command

        Returns:
            Standardized CLI response with result
        """
        # If name is not provided, prompt interactively
        document_name: str
        if command.name is None:
            document_name = _prompt_for_document_name()
        else:
            document_name = command.name

        self.logger.log(LogLevel.INFO, f"🥕 Creating document: {document_name}")

        try:
            document = self.document_service.create_document(name = document_name)
            self.logger.log(
                LogLevel.INFO,
                f"✅ Document created/retrieved: {document.name} (UUID: {document.uuid})"
            )

            response = DataclassStandardResponse.success(
                data = {
                    "uuid": str(document.uuid),
                    "name": document.name
                },
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))
            else:
                _print_document(document)

            return response

        except ValueError as e:
            self.logger.log(LogLevel.ERROR, f"❌ Validation error: {str(e)}")
            response = DataclassStandardResponse.create_error(
                code = ErrorCode.VALIDATION_ERROR,
                message = "Validation error",
                detail = str(e),
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))

            return response

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            response = DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))

            return response

    def handle_get_document(self, command: GetDocumentCommand) -> CliResponse:
        """
        Handle get document by name command.

        Args:
            command: Get document command

        Returns:
            Standardized CLI response with result
        """
        # If name is not provided, prompt interactively
        document_name: str
        if command.name is None:
            document_name = _prompt_for_search_name()
        else:
            document_name = command.name

        self.logger.log(LogLevel.INFO, f"🔍 Searching for document: {document_name}")

        try:
            document = self.document_service.get_document_by_name(document_name)

            if document is None:
                self.logger.log(LogLevel.WARNING, f"⚠️  Document not found: {document_name}")
                response = DataclassStandardResponse.create_error(
                    code = ErrorCode.NOT_FOUND,
                    message = "Document not found",
                    detail = f"Document '{document_name}' does not exist",
                    version = self.VERSION
                )

                if self.json_output:
                    import json
                    print(json.dumps(response.to_dict(), indent = 2))

                return response

            self.logger.log(
                LogLevel.INFO,
                f"✅ Document found: {document.name} (UUID: {document.uuid})"
            )

            response = DataclassStandardResponse.success(
                data = {
                    "uuid": str(document.uuid),
                    "name": document.name
                },
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))
            else:
                _print_document(document)

            return response

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            response = DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))

            return response

    def handle_list_documents(self, command: ListDocumentsCommand) -> CliResponse:
        """
        Handle list all documents command.

        Args:
            command: List documents command

        Returns:
            Standardized CLI response with result
        """
        self.logger.log(LogLevel.INFO, "📋 Listing documents:")

        try:
            documents = self.document_service.list_all_documents()

            response = DataclassStandardResponse.success(
                data = {
                    "documents": [
                        {
                            "uuid": str(ing.uuid),
                            "name": ing.name
                        }
                        for ing in documents
                    ],
                    "count": len(documents)
                },
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))
            else:
                # Console output
                _print_document_list(documents)

            # Log output
            if not documents:
                self.logger.log(LogLevel.INFO, "   No documents registered.")
            else:
                for idx, document in enumerate(documents, start = 1):
                    self.logger.log(
                        LogLevel.INFO,
                        f"   {idx}. {document.name} (UUID: {document.uuid})"
                    )
                self.logger.log(LogLevel.INFO, f"✅ Total: {len(documents)} document(s)")

            return response

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            response = DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )

            if self.json_output:
                import json
                print(json.dumps(response.to_dict(), indent = 2))

            return response
