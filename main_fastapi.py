#!/usr/bin/env python3
from adapters.common.dependency_container import DependencyContainer
from adapters.input.FastapiDocumentService import FastapiDocumentAdapter

container = DependencyContainer()
container.config.use_colors.from_value(True)
container.config.include_timestamp.from_value(True)

adapter = FastapiDocumentAdapter(
    handler=container.document_request_handler(),
    logger=container.console_logger(),
)
app = adapter.get_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main_fastapi:app",
        host = "0.0.0.0",
        port = 8002,
        reload = True,
        log_level = "info"
    )