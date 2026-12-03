"""Maiores e menores valores do recorte, sem remover linhas."""

from __future__ import annotations

import pandas as pd

from utils.configuracao_eda import ConfiguracaoRelatorio, colunas_medidas


def montar_extremos(
    recorte: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    limite: int = 5,
) -> pd.DataFrame:
    """Reúne extremos das primeiras medidas do recorte.

    Exemplo: montar_extremos(recorte, config) devolve posicao maior e menor.
    """
    medidas = [
        coluna for coluna in colunas_medidas(config) if coluna in recorte.columns
    ]
    partes = [
        extremos_medida(recorte, medida, config, limite) for medida in medidas[:3]
    ]
    partes = [parte for parte in partes if not parte.empty]
    if not partes:
        return pd.DataFrame()
    return pd.concat(partes, ignore_index=True)


def extremos_medida(
    recorte: pd.DataFrame,
    medida: str,
    config: ConfiguracaoRelatorio,
    limite: int,
) -> pd.DataFrame:
    """Cinco maiores e cinco menores de uma medida.

    Exemplo: extremos_medida(recorte, 'PREMIO', config, 5).
    """
    serie = recorte.dropna(subset=[medida])
    if serie.empty:
        return pd.DataFrame()
    contexto = _contexto(serie, config)
    maior = _marcar(serie.nlargest(limite, medida), medida, contexto, "maior")
    menor = _marcar(serie.nsmallest(limite, medida), medida, contexto, "menor")
    return pd.concat([maior, menor], ignore_index=True)


def _contexto(quadro: pd.DataFrame, config: ConfiguracaoRelatorio) -> list[str]:
    candidatas: list[str] = []
    if config.competencia:
        candidatas.append(config.competencia)
    candidatas.extend(config.identificadores[:2])
    candidatas.extend(config.dimensoes[:2])
    return [coluna for coluna in candidatas if coluna in quadro.columns]


def _marcar(
    quadro: pd.DataFrame,
    medida: str,
    contexto: list[str],
    posicao: str,
) -> pd.DataFrame:
    recorte = quadro[contexto].copy()
    recorte.insert(0, "posicao", posicao)
    recorte.insert(0, "valor", quadro[medida].to_numpy())
    recorte.insert(0, "medida", medida)
    return recorte
