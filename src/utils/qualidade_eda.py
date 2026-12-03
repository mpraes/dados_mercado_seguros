"""Indicadores de qualidade sem exclusão de linhas."""

from __future__ import annotations

import pandas as pd

from utils.acumulado_numerico import AcumuladoNumerico
from utils.configuracao_eda import ConfiguracaoRelatorio, colunas_medidas
from utils.preparar_quadro import contar_maiusculas, exemplo_maiuscula


def qualidade_memoria(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    linhas: int,
) -> pd.DataFrame:
    """Monta a qualidade de um quadro já carregado.

    Exemplo: qualidade_memoria(quadro, config, len(quadro)).
    """
    linhas_tabela = [("Linhas", str(linhas))]
    linhas_tabela.append(("Duplicatas integrais", str(int(quadro.duplicated().sum()))))
    linhas_tabela.extend(_nulos(quadro))
    linhas_tabela.extend(_sinais(quadro, config))
    linhas_tabela.extend(_cardinalidade(quadro, config))
    return pd.DataFrame(linhas_tabela, columns=["indicador", "valor"])


def qualidade_blocos(
    config: ConfiguracaoRelatorio,
    linhas: int,
    duplicatas_bloco: int,
    nulos: pd.Series | None,
    acumulados: dict[str, AcumuladoNumerico],
    recorte: pd.DataFrame,
) -> pd.DataFrame:
    """Monta a qualidade quando o histórico veio em blocos.

    Exemplo: qualidade_blocos(config, 10, 0, nulos, {}, recorte).
    """
    linhas_tabela = _cabecalho_blocos(linhas, duplicatas_bloco, recorte)
    if nulos is not None:
        linhas_tabela.extend(_nulos_serie(nulos))
    linhas_tabela.extend(_sinais_acumulados(acumulados, config))
    return pd.DataFrame(linhas_tabela, columns=["indicador", "valor"])


def _cabecalho_blocos(
    linhas: int,
    duplicatas_bloco: int,
    recorte: pd.DataFrame,
) -> list[tuple[str, str]]:
    duplicatas = 0 if recorte.empty else int(recorte.duplicated().sum())
    return [
        ("Linhas", str(linhas)),
        ("Duplicatas dentro dos blocos (mínimo)", str(duplicatas_bloco)),
        ("Duplicatas no recorte", str(duplicatas)),
    ]


def _nulos(quadro: pd.DataFrame) -> list[tuple[str, str]]:
    nulos = quadro.isna().sum()
    return _nulos_serie(nulos)


def _nulos_serie(nulos: pd.Series) -> list[tuple[str, str]]:
    return [
        (f"Nulos em {coluna}", str(int(quantidade)))
        for coluna, quantidade in nulos.items()
        if int(quantidade) > 0
    ]


def _sinais(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> list[tuple[str, str]]:
    linhas: list[tuple[str, str]] = []
    for medida in colunas_medidas(config):
        if medida not in quadro.columns:
            continue
        serie = pd.to_numeric(quadro[medida], errors="coerce")
        linhas.append((f"Negativos em {medida}", str(int((serie < 0).sum()))))
        linhas.append((f"Zeros em {medida}", str(int((serie == 0).sum()))))
        linhas.append((f"Não convertidos em {medida}", str(int(serie.isna().sum()))))
    return linhas


def _sinais_acumulados(
    acumulados: dict[str, AcumuladoNumerico],
    config: ConfiguracaoRelatorio,
) -> list[tuple[str, str]]:
    linhas: list[tuple[str, str]] = []
    for medida in colunas_medidas(config):
        acumulado = acumulados.get(medida)
        if acumulado is None:
            continue
        linhas.append((f"Negativos em {medida}", str(acumulado.negativos)))
        linhas.append((f"Zeros em {medida}", str(acumulado.zeros)))
        linhas.append((f"Não convertidos em {medida}", str(acumulado.invalidos)))
    return linhas


def linhas_grafia(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> list[tuple[str, str]]:
    """Registra a grafia antes de uniformizar a coluna.

    Exemplo: linhas_grafia(quadro, config) pode citar 'Am'.
    """
    total = contar_maiusculas(quadro, config.uniformizar)
    if total == 0:
        return []
    exemplo = ""
    if config.uniformizar:
        exemplo = exemplo_maiuscula(quadro, config.uniformizar[0])
    return [
        ("Valores alterados pela maiúscula", str(total)),
        ("Exemplo de grafia", exemplo),
    ]


def _cardinalidade(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> list[tuple[str, str]]:
    colunas = config.identificadores + config.dimensoes
    return [
        (f"Distintos em {coluna}", str(int(quadro[coluna].nunique(dropna=True))))
        for coluna in colunas
        if coluna in quadro.columns
    ]
