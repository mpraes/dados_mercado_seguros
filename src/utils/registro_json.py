"""Log de diagnóstico em JSON. O resumo ao usuário fica em texto puro."""

from __future__ import annotations

import json
import logging

logger = logging.getLogger("eda.landing")


def configurar_log() -> None:
    """Envia o log já serializado para a saída padrão.

    Exemplo: configurar_log() antes de publicar um relatório.
    """
    if logging.getLogger().handlers:
        return
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def log_evento(evento: str, detalhe: str) -> None:
    """Registra um passo do relatório em uma linha JSON.

    Exemplo: log_evento('inicio', 'Ses_ramos.csv').
    """
    logger.info(json.dumps({"evento": evento, "detalhe": detalhe}, ensure_ascii=False))
