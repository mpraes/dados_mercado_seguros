"""Configuração tipada de um relatório de tabela do landing."""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ConfiguracaoRelatorio:
    """Papéis das colunas de um CSV, copiados da documentação.

    Exemplo: ConfiguracaoRelatorio('Ses_ramos.csv', 'Ramos', 'ramos').
    """

    arquivo: str
    titulo: str
    pasta: str
    identificadores: tuple[str, ...] = ()
    competencia: str | None = None
    dimensoes: tuple[str, ...] = ()
    monetarias: tuple[str, ...] = ()
    quantidades: tuple[str, ...] = ()
    medias: tuple[str, ...] = ()
    niveis: tuple[str, ...] = ()
    limites: tuple[str, ...] = ()
    textos: tuple[str, ...] = ()
    sem_cabecalho: bool = False
    nomes_colunas: tuple[str, ...] = ()
    referencia: str = "202609"
    chave: tuple[str, ...] = ()
    usar_distintos: bool = False
    sentinela_fim: str | None = None
    coluna_inicio: str | None = None
    coluna_fim: str | None = None
    uniformizar: tuple[str, ...] = ()
    completar_numericas: bool = False
    notas: tuple[str, ...] = ()
    juncao_arquivo: str | None = None
    juncao_esquerda: str | None = None
    juncao_direita: str | None = None
    juncao_rotulo: str | None = None


def colunas_declaradas(config: ConfiguracaoRelatorio) -> tuple[str, ...]:
    """Lista as colunas que o relatório espera encontrar.

    Exemplo: colunas_declaradas(config) inclui a competência, se houver.
    """
    opcionais = (
        config.competencia,
        config.coluna_inicio,
        config.coluna_fim,
    )
    presentes = tuple(coluna for coluna in opcionais if coluna)
    return presentes + _grupos(config)


def _grupos(config: ConfiguracaoRelatorio) -> tuple[str, ...]:
    return (
        config.identificadores
        + config.dimensoes
        + config.textos
        + config.monetarias
        + config.quantidades
        + config.medias
        + config.niveis
        + config.limites
    )


def colunas_medidas(config: ConfiguracaoRelatorio) -> tuple[str, ...]:
    """Medidas numéricas descritas no relatório.

    Exemplo: colunas_medidas(config) reúne monetárias e médias.
    """
    return (
        config.monetarias
        + config.quantidades
        + config.medias
        + config.niveis
        + config.limites
    )


def colunas_fluxo(config: ConfiguracaoRelatorio) -> tuple[str, ...]:
    """Medidas que podem ser somadas ao longo dos meses.

    Exemplo: prêmios entram; médias e limites não.
    """
    return config.monetarias + config.quantidades


def colunas_serie(config: ConfiguracaoRelatorio) -> tuple[str, ...]:
    """Medidas do gráfico mensal, um ponto por competência.

    Exemplo: estoque entra no mês, porque o ponto não cruza meses.
    """
    return colunas_fluxo(config) + config.niveis


def com_monetarias(
    config: ConfiguracaoRelatorio,
    novas: tuple[str, ...],
) -> ConfiguracaoRelatorio:
    """Inclui colunas numéricas ainda sem papel.

    Exemplo: com_monetarias(config, ('premio',)).
    """
    return replace(config, monetarias=config.monetarias + novas)
