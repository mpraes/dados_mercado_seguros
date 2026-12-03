"""Tabelas prontas para CSV, TXT e PDF."""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from utils.rankings_eda import RankingPronto


@dataclass
class TabelasRelatorio:
    """Resultado agregado de uma tabela do landing.

    Exemplo: TabelasRelatorio(..., linhas=10, arquivo='a.csv').
    """

    amostra: pd.DataFrame = field(default_factory=pd.DataFrame)
    qualidade: pd.DataFrame = field(default_factory=pd.DataFrame)
    resumos: pd.DataFrame = field(default_factory=pd.DataFrame)
    por_competencia: pd.DataFrame = field(default_factory=pd.DataFrame)
    rankings: tuple[RankingPronto, ...] = ()
    extremos: pd.DataFrame = field(default_factory=pd.DataFrame)
    vigencia: pd.DataFrame = field(default_factory=pd.DataFrame)
    distribuicao: pd.Series = field(default_factory=lambda: pd.Series(dtype="float64"))
    medida_grafico: str = ""
    grafico_monetario: bool = False
    leitura_em_blocos: bool = False
    percentis_amostrais: bool = False
    referencia: str = ""
    linhas: int = 0
    arquivo: str = ""
    titulo: str = ""
    pasta: str = ""
    notas: tuple[str, ...] = ()
    avisos: tuple[str, ...] = ()
