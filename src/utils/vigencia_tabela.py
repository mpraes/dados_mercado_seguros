"""Indicadores de vigência para cadastros com início e fim."""

from __future__ import annotations

import pandas as pd

from utils.configuracao_eda import ConfiguracaoRelatorio
from utils.resumos_eda import resumos_de_serie
from utils.vigencia_eda import meses_entre


def montar_vigencia(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    referencia: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Conta vigentes e resume a duração dos encerrados.

    Exemplo: montar_vigencia(quadro, config, '202609').
    O fim 210001 fica de fora da duração porque não é encerramento observado.
    """
    if not _aplicavel(quadro, config, referencia):
        return _indicadores_vazios(), pd.DataFrame()
    inicio = config.coluna_inicio or ""
    fim = config.coluna_fim or ""
    indicadores = _indicadores(quadro, inicio, fim, config.sentinela_fim, referencia)
    duracao = _duracao(quadro, inicio, fim, config.sentinela_fim, referencia)
    return indicadores, duracao


def _aplicavel(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    referencia: str,
) -> bool:
    if not config.coluna_inicio or not config.coluna_fim or not referencia:
        return False
    return (
        config.coluna_inicio in quadro.columns and config.coluna_fim in quadro.columns
    )


def _indicadores(
    quadro: pd.DataFrame,
    inicio: str,
    fim: str,
    sentinela: str | None,
    referencia: str,
) -> pd.DataFrame:
    vigentes = quadro[inicio].le(referencia) & quadro[fim].ge(referencia)
    encerrados = quadro[fim].lt(referencia)
    linhas = [
        ("vigentes", int(vigentes.sum())),
        ("encerrados", int(encerrados.sum())),
    ]
    if sentinela:
        linhas.append(("fim_sentinela", int(quadro[fim].eq(sentinela).sum())))
    return pd.DataFrame(linhas, columns=["indicador", "valor"])


def _duracao(
    quadro: pd.DataFrame,
    inicio: str,
    fim: str,
    sentinela: str | None,
    referencia: str,
) -> pd.DataFrame:
    mascara = quadro[fim].lt(referencia)
    if sentinela:
        mascara = mascara & quadro[fim].ne(sentinela)
    encerrados = quadro.loc[mascara]
    if encerrados.empty:
        return pd.DataFrame()
    meses = meses_entre(encerrados[inicio], encerrados[fim])
    return resumos_de_serie("encerrados", "duracao_meses", meses)


def _indicadores_vazios() -> pd.DataFrame:
    return pd.DataFrame(columns=["indicador", "valor"])
