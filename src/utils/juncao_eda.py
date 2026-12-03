"""Anexa rótulo de cadastro quando a documentação indica a chave."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from utils.configuracao_eda import ConfiguracaoRelatorio
from utils.leitura_landing import exigir_csv, ler_quadro
from utils.registro_json import log_evento


def corrigir_cp1252(valor: object) -> str:
    """Recupera travessão de arquivo SUSEP lido como latin1.

    Exemplo: corrigir_cp1252('A') devolve 'A'.
    O byte do travessão só volta ao texto depois de decodificar cp1252.
    """
    if valor is None or pd.isna(valor):
        return ""
    texto = str(valor)
    try:
        return texto.encode("latin1").decode("cp1252")
    except UnicodeError:
        return texto


def carregar_auxiliar(
    pasta: Path,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame | None:
    """Lê a tabela auxiliar declarada na junção.

    Exemplo: carregar_auxiliar(pasta, config) devolve None sem junção.
    """
    if config.juncao_arquivo is None:
        return None
    caminho = exigir_csv(pasta, config.juncao_arquivo)
    return ler_quadro(caminho, _config_auxiliar(config))


def anexar_rotulo(
    quadro: pd.DataFrame,
    config: ConfiguracaoRelatorio,
    auxiliar: pd.DataFrame | None,
) -> pd.DataFrame:
    """Faz o left join e preserva as linhas do quadro principal.

    Exemplo: anexar_rotulo(quadro, config, ramos) acrescenta noramo.
    """
    if auxiliar is None or config.juncao_direita is None:
        return quadro
    tabela = _tabela_rotulo(auxiliar, config)
    return quadro.merge(
        tabela,
        how="left",
        left_on=config.juncao_esquerda,
        right_on=config.juncao_direita,
    )


def _config_auxiliar(config: ConfiguracaoRelatorio) -> ConfiguracaoRelatorio:
    return ConfiguracaoRelatorio(
        arquivo=config.juncao_arquivo or "",
        titulo=config.titulo,
        pasta=config.pasta,
    )


def _tabela_rotulo(
    auxiliar: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    direita = config.juncao_direita or ""
    rotulo = config.juncao_rotulo or ""
    _exigir_auxiliar(auxiliar, config.juncao_arquivo or "", direita, rotulo)
    tabela = auxiliar[[direita, rotulo]].copy()
    tabela[direita] = tabela[direita].astype("string").str.strip()
    tabela[rotulo] = tabela[rotulo].map(corrigir_cp1252)
    repetidos = int(tabela[direita].duplicated().sum())
    log_evento("juncao", f"{config.juncao_arquivo} repetidos={repetidos}")
    return tabela.drop_duplicates(direita)


def _exigir_auxiliar(
    auxiliar: pd.DataFrame,
    arquivo: str,
    direita: str,
    rotulo: str,
) -> None:
    ausentes = [
        coluna for coluna in (direita, rotulo) if coluna not in auxiliar.columns
    ]
    if not ausentes:
        return
    raise ValueError(
        f"Colunas {ausentes} ausentes em {arquivo}. "
        f"Encontradas: {list(auxiliar.columns)}."
    )
