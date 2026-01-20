"""
Dependency Injection Container for the Document microservice.

This container manages the lifecycle and wiring of all dependencies
following the Hexagonal Architecture pattern.
"""

from dependency_injector import containers, providers

from adapters.input.CliDocumentService.handlers import DocumentCommandHandler
from adapters.input.FastapiDocumentService.handlers import DocumentRequestHandler
from adapters.input.RabbitmqDocumentService.config import RabbitmqConfig
from adapters.output.ConsoleLogger.console_logger import ConsoleLogger
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class DependencyContainer(containers.DeclarativeContainer):

    """
    Container for managing application dependencies.

    This class follows the Dependency Injection pattern and provides
    centralized configuration and instantiation of all components.
    """

    config = providers.Configuration()

    console_logger: providers.Provider[Logger] = providers.Singleton(
        ConsoleLogger,
        use_colors=config.use_colors,
        include_timestamp=config.include_timestamp,
    )

    document_repository: providers.Provider[DocumentRepository] = providers.Singleton(
        DocumentRepository,
        logger=console_logger
    )

    create_document_use_case = providers.Factory(
        CreateDocumentUseCase,
        document_repository=document_repository,
        logger=console_logger,
    )
    get_document_use_case = providers.Factory(
        GetDocumentUseCase,
        document_repository=document_repository,
        logger=console_logger,
    )
    list_document_use_case = providers.Factory(
        ListDocumentsUseCase,
        document_repository=document_repository,
        logger=console_logger,
    )

    document_usecases: providers.Provider[DocumentUseCases] = providers.Singleton(
        DocumentUseCases,
        logger=console_logger,
        create_usecase=create_document_use_case,
        get_usecase=get_document_use_case,
        list_usecase=list_document_use_case,
    )

    document_command_handler : providers.Provider[DocumentCommandHandler] = providers.Factory(
        DocumentCommandHandler,
        document_service=document_usecases,
        logger=console_logger,
    )

    document_request_handler : providers.Provider[DocumentRequestHandler] = providers.Factory(
        DocumentRequestHandler,
        document_service=document_usecases,
        logger=console_logger,
    )

    rabbitmq_config : providers.Provider[RabbitmqConfig] = providers.Singleton(
        RabbitmqConfig.from_env
    )  

