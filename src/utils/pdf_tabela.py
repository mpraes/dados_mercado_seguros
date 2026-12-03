"""Tabela do ReportLab com poucas linhas."""

from __future__ import annotations

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import Table, TableStyle


def tabela_pdf(quadro: pd.DataFrame, limite: int = 20) -> Table:
    """Converte as primeiras linhas de um quadro em tabela.

    Exemplo: tabela_pdf(pd.DataFrame({'a': [1]})).
    """
    visivel = quadro.head(limite).fillna("").astype(str)
    dados = [list(visivel.columns)] + visivel.values.tolist()
    tabela = Table(dados, repeatRows=1)
    tabela.setStyle(_estilo(len(visivel.columns)))
    return tabela


def _estilo(colunas: int) -> TableStyle:
    return TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (colunas - 1, -1), 0.25, colors.grey),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]
    )


def largura_util() -> float:
    """Largura útil da página A4 com margens de 1,6 cm.

    Exemplo: largura_util() cabe numa tabela de página inteira.
    """
    from reportlab.lib.pagesizes import A4

    return A4[0] - 3.2 * cm
