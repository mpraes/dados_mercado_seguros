"""Atributos históricos do prêmio direto, por empresa, grupo e ramo.

Cada linha continua sendo a competência a prever. Defasagem, média móvel
e histórico usam só meses anteriores. Mês ausente não vira zero.
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

COLUNAS = ("damesano", "coenti", "cogrupo", "coramo", "premio_direto")
CHAVE = ("damesano", "coenti", "cogrupo", "coramo")
CODIGOS = ("coenti", "cogrupo", "coramo")
DEFASAGENS = (1, 2, 3, 6, 12)
JANELAS = (3, 6, 12)

RAIZ = Path(__file__).resolve().parents[2]
ORIGEM = RAIZ / "storage" / "silver" / "ses_seguros_premio_direto.parquet"
DESTINO = RAIZ / "storage" / "silver" / "ses_seguros_premio_direto_atributos.parquet"


def ler(caminho: Path = ORIGEM) -> pd.DataFrame:
    """Lê o prêmio direto já limpo."""
    if not caminho.is_file():
        raise FileNotFoundError(caminho)
    return pd.read_parquet(caminho, columns=list(COLUNAS))


def construir(quadro: pd.DataFrame) -> pd.DataFrame:
    """Monta lags, médias, calendário e histórico sem o prêmio do mês previsto."""
    base = _validar(quadro)
    tabela, mes_idx = _tabela_premio(base)
    atributos = base.copy()

    for meses in DEFASAGENS:
        atributos[f"premio_lag_{meses}"] = _buscar(tabela, base, mes_idx, meses)
    for janela in JANELAS:
        atributos[f"media_movel_{janela}"] = _media_movel(tabela, base, mes_idx, janela)

    atributos = atributos.join(_calendario(base["damesano"]))
    atributos = atributos.join(_historico(base))
    logger.info("Atributos construídos: %s linhas", len(atributos))
    return atributos


def gravar(quadro: pd.DataFrame, destino: Path = DESTINO) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    quadro.to_parquet(destino, index=False)
    return destino


def _validar(quadro: pd.DataFrame) -> pd.DataFrame:
    faltam = [coluna for coluna in COLUNAS if coluna not in quadro.columns]
    if faltam:
        raise ValueError(f"Colunas ausentes: {faltam}")
    if not pd.api.types.is_datetime64_any_dtype(quadro["damesano"]):
        raise ValueError("damesano precisa estar em data.")
    if quadro["premio_direto"].isna().any():
        raise ValueError("premio_direto contém valor vazio.")

    base = quadro.loc[:, COLUNAS].sort_values(list(CHAVE), kind="mergesort")
    base = base.reset_index(drop=True)
    if base.duplicated(list(CHAVE)).any():
        raise ValueError("chave repetida em damesano, coenti, cogrupo e coramo")
    return base


def _tabela_premio(quadro: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    mes_idx = _indice_mensal(quadro["damesano"])
    indice = pd.MultiIndex.from_arrays(
        [quadro[coluna] for coluna in CODIGOS] + [mes_idx],
        names=[*CODIGOS, "mes_idx"],
    )
    tabela = pd.Series(quadro["premio_direto"].to_numpy(), index=indice)
    return tabela, mes_idx


def _buscar(
    tabela: pd.Series,
    quadro: pd.DataFrame,
    mes_idx: pd.Series,
    meses: int,
) -> pd.Series:
    consulta = pd.MultiIndex.from_arrays(
        [quadro[coluna] for coluna in CODIGOS] + [mes_idx - meses],
        names=[*CODIGOS, "mes_idx"],
    )
    return pd.Series(tabela.reindex(consulta).to_numpy(), index=quadro.index)


def _media_movel(
    tabela: pd.Series,
    quadro: pd.DataFrame,
    mes_idx: pd.Series,
    janela: int,
) -> pd.Series:
    meses = [_buscar(tabela, quadro, mes_idx, k) for k in range(1, janela + 1)]
    return pd.concat(meses, axis=1).mean(axis=1, skipna=True)


def _calendario(datas: pd.Series) -> pd.DataFrame:
    mes = datas.dt.month.astype("int64")
    angulo = 2 * np.pi * mes / 12
    return pd.DataFrame(
        {
            "mes": mes,
            "ano": datas.dt.year.astype("int64"),
            "trimestre": datas.dt.quarter.astype("int64"),
            "sazonalidade_sin": np.sin(angulo),
            "sazonalidade_cos": np.cos(angulo),
        },
        index=datas.index,
    )


def _historico(quadro: pd.DataFrame) -> pd.DataFrame:
    chaves = list(CODIGOS)
    premio = quadro["premio_direto"]
    grupo = quadro.groupby(chaves, sort=False)
    anteriores = grupo.cumcount()
    denominador = anteriores.mask(anteriores.eq(0))
    soma = grupo["premio_direto"].cumsum() - premio
    grupos = [quadro[coluna] for coluna in chaves]
    quadrado = premio * premio
    soma_quad = quadrado.groupby(grupos, sort=False).cumsum() - quadrado
    graus = (anteriores - 1).mask(anteriores.lt(2))
    variancia = (soma_quad - (soma**2) / denominador) / graus

    positivo = premio.gt(0)
    zerado = premio.eq(0)
    ultimo = premio.where(positivo).groupby(grupos, sort=False).ffill()
    ultimo = ultimo.groupby(grupos, sort=False).shift(1)

    return pd.DataFrame(
        {
            "meses_premio_positivo": _contagem_anterior(positivo, grupos),
            "meses_premio_zero": _contagem_anterior(zerado, grupos),
            "ultimo_premio_positivo": ultimo,
            "media_historica": soma / denominador,
            "desvio_padrao_historico": variancia.clip(lower=0).pow(0.5),
        },
        index=quadro.index,
    )


def _contagem_anterior(marca: pd.Series, grupos: list[pd.Series]) -> pd.Series:
    acumulado = marca.groupby(grupos, sort=False).cumsum()
    return (acumulado - marca).astype("int64")


def _indice_mensal(datas: pd.Series) -> pd.Series:
    return datas.dt.year * 12 + datas.dt.month


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    atributos = construir(ler())
    print(gravar(atributos))
    print(
        f"linhas={len(atributos)} sem_mes_anterior={int(atributos['premio_lag_1'].isna().sum())}"
    )
