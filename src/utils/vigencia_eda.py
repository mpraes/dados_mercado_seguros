"""Duração de vigência. O código 210001 não é um encerramento observado."""

from __future__ import annotations

import pandas as pd


def partes_data(valor: pd.Timestamp | pd.Series) -> tuple[object, object]:
    """Separa ano e mês de uma data ou de uma série.

    Exemplo: partes_data(pd.Timestamp('2026-09-01')) devolve (2026, 9).
    """
    if isinstance(valor, pd.Timestamp):
        return valor.year, valor.month
    return valor.dt.year, valor.dt.month


def meses_entre(inicio: pd.Series, fim: pd.Series | str) -> pd.Series:
    """Meses entre competências AAAAMM.

    Exemplo: meses_entre(pd.Series(['202001']), '202012').
    O fim pode ser uma competência única, não só uma coluna.
    """
    inicio_data = pd.to_datetime(inicio, format="%Y%m", errors="coerce")
    fim_data = pd.to_datetime(fim, format="%Y%m", errors="coerce")
    fim_ano, fim_mes = partes_data(fim_data)
    return (fim_ano - inicio_data.dt.year) * 12 + (fim_mes - inicio_data.dt.month)
