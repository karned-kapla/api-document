from abc import ABC, abstractmethod
from enum import Enum
from typing import Any


class LogLevel(Enum):
    """Niveaux de log disponibles."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Logger(ABC):
    """Port de sortie pour le logging.

    Ce port abstrait le mécanisme et la destination du logging.
    Les adapters concrets peuvent logger vers différentes destinations :
    console, fichiers, services externes (Sentry, CloudWatch, etc.).
    """

    @abstractmethod
    def log(
        self,
        level: LogLevel,
        message: str,
        metadata: dict[str, Any] | None = None
    ) -> None:
        """Enregistre un message de log.

        Args:
            level: Niveau de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            message: Message à logger
            metadata: Métadonnées optionnelles (contexte, identifiants, etc.)
        """
        raise NotImplementedError

    def debug(self, message: str, metadata: dict[str, Any] | None = None) -> None:
        """Enregistre un message de niveau DEBUG."""
        self.log(LogLevel.DEBUG, message, metadata)

    def info(self, message: str, metadata: dict[str, Any] | None = None) -> None:
        """Enregistre un message de niveau INFO."""
        self.log(LogLevel.INFO, message, metadata)

    def warning(self, message: str, metadata: dict[str, Any] | None = None) -> None:
        """Enregistre un message de niveau WARNING."""
        self.log(LogLevel.WARNING, message, metadata)

    def error(self, message: str, metadata: dict[str, Any] | None = None) -> None:
        """Enregistre un message de niveau ERROR."""
        self.log(LogLevel.ERROR, message, metadata)

    def critical(self, message: str, metadata: dict[str, Any] | None = None) -> None:
        """Enregistre un message de niveau CRITICAL."""
        self.log(LogLevel.CRITICAL, message, metadata)

