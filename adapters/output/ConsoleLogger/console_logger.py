import json
import sys
from datetime import datetime
from typing import Any

from core.ports.output.logger import Logger, LogLevel


class ConsoleLogger(Logger):
    """Adapter pour logger vers la console (stdout/stderr).

    Implémente le logging vers la console avec formatage coloré
    et support des métadonnées JSON.
    """

    # Codes de couleur ANSI
    COLORS = {
        LogLevel.DEBUG: "\033[36m",      # Cyan
        LogLevel.INFO: "\033[32m",       # Vert
        LogLevel.WARNING: "\033[33m",    # Jaune
        LogLevel.ERROR: "\033[31m",      # Rouge
        LogLevel.CRITICAL: "\033[35m",   # Magenta
    }
    RESET = "\033[0m"

    def __init__(self, use_colors: bool = True, include_timestamp: bool = True):
        """Initialise le logger console.

        Args:
            use_colors: Activer les couleurs ANSI (défaut: True)
            include_timestamp: Inclure le timestamp dans les logs (défaut: True)
        """
        self.use_colors = use_colors
        self.include_timestamp = include_timestamp

    def log(
        self,
        level: LogLevel,
        message: str,
        metadata: dict[str, Any] | None = None
    ) -> None:
        """Enregistre un message de log sur la console.

        Args:
            level: Niveau de log
            message: Message à logger
            metadata: Métadonnées optionnelles
        """
        # Construire le message formaté
        log_parts = []

        # Timestamp
        if self.include_timestamp:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_parts.append(f"[{timestamp}]")

        # Niveau (avec couleur si activé)
        level_str = f"[{level.value}]"
        if self.use_colors:
            color = self.COLORS.get(level, "")
            level_str = f"{color}{level_str}{self.RESET}"
        log_parts.append(level_str)

        # Message
        log_parts.append(message)

        # Construire le message complet
        log_message = " ".join(log_parts)

        # Ajouter les métadonnées si présentes et non vides
        if metadata:
            metadata_str = json.dumps(metadata, indent=2)
            log_message += f"\n  Metadata: {metadata_str}"

        # Écrire sur stdout pour INFO/DEBUG, stderr pour WARNING/ERROR/CRITICAL
        stream = sys.stderr if level in [LogLevel.WARNING, LogLevel.ERROR, LogLevel.CRITICAL] else sys.stdout
        print(log_message, file=stream)

