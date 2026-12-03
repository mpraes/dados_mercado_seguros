"""Rankings por dimensão. Média e limite não são somados."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from utils.configuracao_eda import (
    ConfiguracaoRelatorio,
    colunas_fluxo,
)
from utils.eda import ordenar


@dataclass(frozen=True)
class RankingPronto:
    """Ranking já agregado para tabela e gráfico.

    Exemplo: RankingPronto('UF', quadro, 'rotulo', 'valor', True).
    """

    titulo: str
    quadro: pd.DataFrame
    coluna_rotulo: str
    coluna_valor: str
    monetario: bool


def rankings_referencia(
    recorte: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> tuple[RankingPronto, ...]:
    """Ranqueia cada dimensão no recorte da competência.

    Exemplo: rankings_referencia(recorte, config) usa soma só em fluxo.
    """
    metrica, funcao, monetario = metrica_recorte(config)
    return tuple(
        ranking_de(recorte, dimensao, metrica, funcao, monetario, config, "recorte")
        for dimensao in config.dimensoes
        if dimensao in recorte.columns
    )


def ranking_historico(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> RankingPronto | None:
    """Soma o primeiro fluxo no histórico da primeira dimensão.

    Exemplo: ranking_historico(quadro, config) ignora média e limite.
    """
    fluxos = [coluna for coluna in colunas_fluxo(config) if coluna in quadro.columns]
    if not fluxos or not config.dimensoes:
        return None
    dimensao = config.dimensoes[0]
    if dimensao not in quadro.columns:
        return None
    monetario = fluxos[0] in config.monetarias
    return ranking_de(
        quadro, dimensao, fluxos[0], "sum", monetario, config, "historico"
    )


def metrica_recorte(config: ConfiguracaoRelatorio) -> tuple[str, str, bool]:
    """Escolhe a agregação do recorte conforme o papel da coluna.

    Exemplo: metrica_recorte(config) devolve max para limite.
    """
    if config.monetarias:
        return config.monetarias[0], "sum", True
    if config.quantidades:
        return config.quantidades[0], "sum", False
    if config.niveis:
        return config.niveis[0], "sum", False
    if config.limites:
        return config.limites[0], "max", True
    if config.medias:
        return config.medias[0], "median", False
    return "", "size", False


def ranking_de(
    quadro: pd.DataFrame,
    dimensao: str,
    metrica: str,
    funcao: str,
    monetario: bool,
    config: ConfiguracaoRelatorio,
    recorte: str,
) -> RankingPronto:
    """Agrega uma dimensão e ordena do maior para o menor.

    Exemplo: ranking_de(quadro, 'UF', 'PREMIO', 'sum', True, config, 'recorte').
    """
    base = _base_distinta(quadro, config)
    agregado = _agregar(base, dimensao, metrica, funcao, config)
    titulo = f"{dimensao} por {metrica or 'registros'} ({recorte})"
    return RankingPronto(titulo, agregado, "rotulo", "valor", monetario)


def _base_distinta(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    if not config.usar_distintos or not config.chave:
        return quadro
    colunas = [coluna for coluna in config.chave if coluna in quadro.columns]
    if not colunas:
        return quadro
    return quadro.drop_duplicates(colunas)


def _agregar(
    quadro: pd.DataFrame,
    dimensao: str,
    metrica: str,
    funcao: str,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    if quadro.empty or dimensao not in quadro.columns:
        return pd.DataFrame(columns=["rotulo", "valor"])
    trabalho = quadro.copy()
    trabalho["rotulo"] = _rotulo(trabalho, dimensao, config)
    if not metrica:
        return _agregar_contagem(trabalho, dimensao)
    agregado = trabalho.groupby(dimensao, as_index=False, dropna=False).agg(
        rotulo=("rotulo", "first"),
        valor=(metrica, funcao),
    )
    return ordenar(agregado, "valor")


def _agregar_contagem(trabalho: pd.DataFrame, dimensao: str) -> pd.DataFrame:
    agregado = trabalho.groupby(dimensao, as_index=False, dropna=False).agg(
        rotulo=("rotulo", "first"),
        valor=("rotulo", "size"),
    )
    return ordenar(agregado, "valor")


def _rotulo(
    quadro: pd.DataFrame,
    dimensao: str,
    config: ConfiguracaoRelatorio,
) -> pd.Series:
    if config.juncao_esquerda != dimensao or not config.juncao_rotulo:
        return quadro[dimensao].astype("string")
    if config.juncao_rotulo not in quadro.columns:
        return quadro[dimensao].astype("string")
    rotulo = quadro[config.juncao_rotulo].replace("", pd.NA)
    return rotulo.fillna(quadro[dimensao]).astype("string")
