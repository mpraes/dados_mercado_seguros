"""Leitura dos CSV do landing, inteira ou em blocos."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pandas as pd

from utils.configuracao_eda import ConfiguracaoRelatorio

LIMITE_MEMORIA_BYTES = 80 * 1024 * 1024


def exigir_csv(pasta: Path, nome: str) -> Path:
    """Localiza um CSV e exige que o arquivo exista.

    Exemplo: exigir_csv(Path('landing'), 'Ses_ramos.csv').
    """
    destino = pasta / nome
    if destino.is_file():
        return destino
    raise FileNotFoundError(
        f"Arquivo {nome} ausente em {pasta}. Esperado um CSV existente."
    )


def linhas_iniciais_vazias(caminho: Path) -> int:
    """Conta uma linha em branco antes do cabeçalho.

    Exemplo: LISTAEMPRESAS.csv começa com uma linha vazia.
    """
    inicio = caminho.read_bytes()[:4]
    if inicio.startswith(b"\r\n") or inicio.startswith(b"\n"):
        return 1
    return 0


def ler_quadro(caminho: Path, config: ConfiguracaoRelatorio) -> pd.DataFrame:
    """Lê o CSV inteiro como texto, com separador ';' e latin1.

    Exemplo: ler_quadro(caminho, config) preserva códigos com zero à esquerda.
    """
    return pd.read_csv(caminho, **_parametros(caminho, config))


def iterar_blocos(
    caminho: Path,
    config: ConfiguracaoRelatorio,
    tamanho: int,
) -> Iterator[pd.DataFrame]:
    """Percorre o CSV em blocos do tamanho pedido.

    Exemplo: iterar_blocos(caminho, config, 1000) para arquivo grande.
    """
    leitor = pd.read_csv(caminho, chunksize=tamanho, **_parametros(caminho, config))
    yield from leitor


def cabe_em_memoria(caminho: Path, limite: int = LIMITE_MEMORIA_BYTES) -> bool:
    """Diz se o arquivo fica abaixo do limite de leitura inteira.

    Exemplo: cabe_em_memoria(caminho, 80 * 1024 * 1024).
    """
    return caminho.stat().st_size <= limite


def _parametros(caminho: Path, config: ConfiguracaoRelatorio) -> dict[str, object]:
    # dict interno exigido pelo pandas.read_csv.
    parametros: dict[str, object] = {
        "sep": ";",
        "encoding": "latin1",
        "dtype": "string",
        "skiprows": linhas_iniciais_vazias(caminho),
    }
    if not config.sem_cabecalho:
        return parametros
    parametros["header"] = None
    parametros["names"] = list(config.nomes_colunas)
    return parametros
