from dataclasses import dataclass, field

from uuid6 import UUID, uuid7


@dataclass
class DocumentEntity:
    """Domain entity representing an document.

    Attributes:
        name: The name of the document.
        uuid: Unique identifier for the document, auto-generated using UUID v7 if not provided.
    """
    name: str
    uuid: UUID = field(default_factory = uuid7)
