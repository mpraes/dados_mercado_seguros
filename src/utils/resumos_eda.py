"""Resumos numéricos em tabela, com a origem de cada estatística."""

from __future__ import annotations

import math

import pandas as pd

from utils.acumulado_numerico import AcumuladoNumerico
from utils.eda import resumo_numerico


def quadro_resumo(serie: pd.Series) -> pd.DataFrame:
    """Converte uma série de estatísticas em duas colunas.

    Exemplo: quadro_resumo(pd.Series({'media': 1.0})).columns.tolist().
    O nome da estatística fica no índice antes de reset_index().
    """
    quadro = serie.rename("valor")
    quadro.index.name = "estatistica"
    return quadro.reset_index()


def resumos_de_serie(recorte: str, medida: str, serie: pd.Series) -> pd.DataFrame:
    """Calcula o resumo exato de uma medida.

    Exemplo: resumos_de_serie('202609', 'PREMIO', serie).
    """
    quadro = quadro_resumo(resumo_numerico(serie.dropna()))
    quadro.insert(0, "medida", medida)
    quadro.insert(0, "recorte", recorte)
    quadro["origem"] = "exato"
    return quadro


def resumos_quadro(
    recorte: str,
    quadro: pd.DataFrame,
    medidas: tuple[str, ...],
) -> pd.DataFrame:
    """Reúne o resumo de cada medida presente no quadro.

    Exemplo: resumos_quadro('historico', quadro, ('PREMIO',)).
    """
    partes = [
        resumos_de_serie(recorte, medida, quadro[medida])
        for medida in medidas
        if medida in quadro.columns and quadro[medida].notna().any()
    ]
    if not partes:
        return _vazio()
    return pd.concat(partes, ignore_index=True)


def resumo_acumulado(
    recorte: str, medida: str, acumulado: AcumuladoNumerico
) -> pd.DataFrame:
    """Monta resumo com soma exata e percentis da amostra.

    Exemplo: resumo_acumulado('historico', 'valor', acumulado).
    """
    linhas = _linhas_exatas(recorte, medida, acumulado)
    linhas.extend(_linhas_amostra(recorte, medida, acumulado))
    if not linhas:
        return _vazio()
    return pd.DataFrame(linhas)


def _vazio() -> pd.DataFrame:
    colunas = ["recorte", "medida", "estatistica", "valor", "origem"]
    return pd.DataFrame(columns=colunas)


def _linhas_exatas(
    recorte: str,
    medida: str,
    acumulado: AcumuladoNumerico,
) -> list[dict[str, object]]:
    media = _media(acumulado)
    return [
        _linha(recorte, medida, "quantidade", float(acumulado.quantidade), "exato"),
        _linha(recorte, medida, "media", media, "exato"),
        _linha(recorte, medida, "desvio_padrao", _desvio(acumulado, media), "exato"),
        _linha(recorte, medida, "minimo", _finito(acumulado.minimo), "exato"),
        _linha(recorte, medida, "maximo", _finito(acumulado.maximo), "exato"),
    ]


def _linhas_amostra(
    recorte: str,
    medida: str,
    acumulado: AcumuladoNumerico,
) -> list[dict[str, object]]:
    amostra = pd.Series(acumulado.amostra, dtype="float64")
    linhas = _quantis(recorte, medida, amostra)
    linhas.append(
        _linha(recorte, medida, "assimetria", _assimetria(amostra), "amostra")
    )
    linhas.append(_linha(recorte, medida, "curtose", _curtose(amostra), "amostra"))
    return linhas


def _quantis(recorte: str, medida: str, amostra: pd.Series) -> list[dict[str, object]]:
    probabilidades = {
        "mediana": 0.50,
        "q1": 0.25,
        "q2": 0.50,
        "q3": 0.75,
        "p90": 0.90,
        "p95": 0.95,
        "p99": 0.99,
    }
    return [
        _linha(recorte, medida, nome, _quantil(amostra, valor), "amostra")
        for nome, valor in probabilidades.items()
    ]


def _linha(
    recorte: str,
    medida: str,
    estatistica: str,
    valor: float,
    origem: str,
) -> dict[str, object]:
    return {
        "recorte": recorte,
        "medida": medida,
        "estatistica": estatistica,
        "valor": valor,
        "origem": origem,
    }


def _media(acumulado: AcumuladoNumerico) -> float:
    if acumulado.quantidade == 0:
        return float("nan")
    return acumulado.soma / acumulado.quantidade


def _desvio(acumulado: AcumuladoNumerico, media: float) -> float:
    if acumulado.quantidade < 2 or math.isnan(media):
        return float("nan")
    variancia = acumulado.soma_quadrados - acumulado.quantidade * media**2
    variancia = variancia / (acumulado.quantidade - 1)
    return math.sqrt(max(variancia, 0.0))


def _finito(valor: float) -> float:
    if math.isfinite(valor):
        return valor
    return float("nan")


def _quantil(amostra: pd.Series, probabilidade: float) -> float:
    if amostra.empty:
        return float("nan")
    return float(amostra.quantile(probabilidade))


def _assimetria(amostra: pd.Series) -> float:
    if len(amostra) < 3:
        return float("nan")
    return float(amostra.skew())


def _curtose(amostra: pd.Series) -> float:
    if len(amostra) < 4:
        return float("nan")
    return float(amostra.kurtosis())
