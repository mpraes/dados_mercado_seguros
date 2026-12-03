"""Dispara um relatório usando as pastas reais do projeto."""

from __future__ import annotations

from pathlib import Path

from utils.configuracao_eda import ConfiguracaoRelatorio
from utils.publicar_relatorio_landing import publicar_relatorio_landing
from utils.registro_json import configurar_log

RAIZ = Path(__file__).resolve().parents[2]


def disparar(config: ConfiguracaoRelatorio) -> Path:
    """Publica o relatório nas pastas landing e reports do projeto.

    Exemplo: disparar(CONFIGURACAO) grava o PDF e imprime EDA FINALIZADA.
    """
    configurar_log()
    pdf = publicar_relatorio_landing(
        config,
        RAIZ / "storage" / "landing",
        RAIZ / "reports",
    )
    print("EDA FINALIZADA")
    print(pdf)
    return pdf
