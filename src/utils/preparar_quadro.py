"""Limpa texto, converte medidas e completa papéis numéricos."""

from __future__ import annotations

import pandas as pd

from utils.configuracao_eda import (
    ConfiguracaoRelatorio,
    colunas_declaradas,
    colunas_medidas,
    com_monetarias,
)
from utils.eda import para_numerico
from utils.juncao_eda import anexar_rotulo


def aparar_colunas(quadro: pd.DataFrame) -> pd.DataFrame:
    """Remove espaços nas extremidades de todas as colunas.

    Exemplo: aparar_colunas(quadro) não apaga linhas.
    """
    aparado = quadro.copy()
    for coluna in aparado.columns:
        aparado[coluna] = aparado[coluna].astype("string").str.strip()
    return aparado


def exigir_colunas(quadro: pd.DataFrame, config: ConfiguracaoRelatorio) -> None:
    """Exige as colunas declaradas e cita as que foram encontradas.

    Exemplo: exigir_colunas(quadro, config) não faz nada se estiver completo.
    """
    ausentes = [
        coluna for coluna in colunas_declaradas(config) if coluna not in quadro.columns
    ]
    if not ausentes:
        return
    raise ValueError(
        f"Colunas {ausentes} ausentes em {config.arquivo}. "
        f"Encontradas: {list(quadro.columns)}."
    )


def coluna_numerica(serie: pd.Series) -> bool:
    """Diz se pelo menos 90% dos valores viram número.

    Exemplo: coluna_numerica(pd.Series(['1,5', '2'])) é True.
    """
    convertido = para_numerico(serie.head(2000))
    if convertido.empty:
        return False
    return float(convertido.notna().mean()) >= 0.9


def com_numericas(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> ConfiguracaoRelatorio:
    """Marca como monetária a coluna numérica sem outro papel.

    Exemplo: com_numericas(quadro, config) devolve a mesma config se o flag estiver desligado.
    """
    if not config.completar_numericas:
        return config
    ocupadas = set(colunas_declaradas(config))
    novas = tuple(
        coluna
        for coluna in quadro.columns
        if coluna not in ocupadas and coluna_numerica(quadro[coluna])
    )
    return com_monetarias(config, novas)


def uniformizar(quadro: pd.DataFrame, config: ConfiguracaoRelatorio) -> pd.DataFrame:
    """Passa para maiúsculas as colunas pedidas, sem apagar a linha.

    Exemplo: uniformizar(quadro, config) reúne 'Am' e 'AM' quando UF está na lista.
    """
    ajustado = quadro.copy()
    for coluna in config.uniformizar:
        if coluna in ajustado.columns:
            ajustado[coluna] = ajustado[coluna].astype("string").str.upper()
    return ajustado


def converter_medidas(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    """Converte as medidas com vírgula decimal.

    Exemplo: converter_medidas(quadro, config) mantém o texto das dimensões.
    """
    convertido = quadro.copy()
    for coluna in colunas_medidas(config):
        if coluna in convertido.columns:
            convertido[coluna] = para_numerico(convertido[coluna])
    return convertido


def preparar_com(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    auxiliar: pd.DataFrame | None,
) -> pd.DataFrame:
    """Apara, anexa rótulo, uniformiza e converte.

    Exemplo: preparar_com(bloco, config, None) num bloco já validado.
    """
    ajustado = normalizar_competencia(quadro, config)
    ligado = anexar_rotulo(ajustado, config, auxiliar)
    return converter_medidas(uniformizar(ligado, config), config)


def normalizar_competencia(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    """Converte a competência M/D/AAAA para AAAAMM.

    Exemplo: normalizar_competencia(quadro, config) troca '12/1/2013' por '201312'.
    Sem isso, o máximo alfabético de '9/1/2013' vence dezembro.
    """
    coluna = config.competencia
    if coluna is None or coluna not in quadro.columns:
        return quadro
    ajustado = quadro.copy()
    ajustado[coluna] = _aaaamm(ajustado[coluna])
    return ajustado


def _aaaamm(serie: pd.Series) -> pd.Series:
    texto = serie.astype("string").str.strip()
    datas = pd.to_datetime(texto, format="%m/%d/%Y", errors="coerce")
    convertido = datas.dt.strftime("%Y%m")
    return texto.mask(datas.notna(), convertido)


def contar_maiusculas(quadro: pd.DataFrame, colunas: tuple[str, ...]) -> int:
    """Conta valores que mudam ao serem postos em maiúsculas.

    Exemplo: contar_maiusculas(quadro, ('UF',)).
    """
    total = 0
    for coluna in colunas:
        if coluna not in quadro.columns:
            continue
        serie = quadro[coluna].astype("string")
        total += int((serie.str.upper() != serie).fillna(False).sum())
    return total


def exemplo_maiuscula(quadro: pd.DataFrame, coluna: str) -> str:
    """Devolve o primeiro valor cuja maiúscula é diferente.

    Exemplo: exemplo_maiuscula(quadro, 'UF') pode devolver 'Am'.
    """
    if coluna not in quadro.columns:
        return ""
    serie = quadro[coluna].astype("string")
    diferentes = serie.loc[serie.str.upper() != serie]
    if diferentes.empty:
        return ""
    return str(diferentes.iloc[0])
