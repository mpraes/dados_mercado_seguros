"""Série por competência. Cada ponto soma só o próprio mês."""

from __future__ import annotations

import pandas as pd

from utils.configuracao_eda import ConfiguracaoRelatorio, colunas_serie


def somas_mensais(quadro: pd.DataFrame, config: ConfiguracaoRelatorio) -> pd.DataFrame:
    """Soma fluxos e níveis dentro de cada competência.

    Exemplo: somas_mensais(quadro, config) não soma média nem limite.
    """
    if config.competencia is None or quadro.empty:
        return pd.DataFrame()
    if config.competencia not in quadro.columns:
        return pd.DataFrame()
    registros = quadro.groupby(config.competencia).size().rename("registros")
    colunas = [coluna for coluna in colunas_serie(config) if coluna in quadro.columns]
    if not colunas:
        return registros.reset_index()
    somas = quadro.groupby(config.competencia, as_index=False)[colunas].sum()
    return somas.merge(registros.reset_index(), on=config.competencia)


def somar_parciais(
    atual: pd.DataFrame,
    parcial: pd.DataFrame,
    competencia: str,
) -> pd.DataFrame:
    """Soma blocos já agregados por competência.

    Exemplo: somar_parciais(atual, parcial, 'DAMESANO').
    """
    junto = pd.concat([atual, parcial], ignore_index=True)
    colunas = [coluna for coluna in junto.columns if coluna != competencia]
    return junto.groupby(competencia, as_index=False)[colunas].sum()


def recorte_referencia(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> tuple[pd.DataFrame, str]:
    """Separa a competência pedida ou a última disponível.

    Exemplo: recorte_referencia(quadro, config) devolve o par quadro e AAAAMM.
    """
    if config.competencia is None or config.competencia not in quadro.columns:
        return quadro, ""
    coluna = config.competencia
    if (quadro[coluna] == config.referencia).any():
        return quadro.loc[quadro[coluna] == config.referencia].copy(), config.referencia
    referencia = str(quadro[coluna].dropna().max())
    return quadro.loc[quadro[coluna] == referencia].copy(), referencia
