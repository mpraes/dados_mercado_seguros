"""Monta o relatório lendo o CSV em blocos."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from utils.acumulado_numerico import AcumuladoNumerico
from utils.avisos_eda import montar_avisos
from utils.configuracao_eda import ConfiguracaoRelatorio, colunas_medidas
from utils.extremos_eda import montar_extremos
from utils.juncao_eda import carregar_auxiliar
from utils.leitura_landing import exigir_csv, iterar_blocos
from utils.preparar_quadro import (
    aparar_colunas,
    com_numericas,
    exigir_colunas,
    preparar_com,
)
from utils.qualidade_eda import qualidade_blocos
from utils.rankings_eda import RankingPronto, rankings_referencia
from utils.resumos_eda import resumo_acumulado, resumos_quadro
from utils.serie_mensal import somar_parciais, somas_mensais
from utils.tabelas_relatorio import TabelasRelatorio


@dataclass
class EstadoBlocos:
    """Estado mutável da leitura em blocos.

    Exemplo: EstadoBlocos(config) começa sem linhas acumuladas.
    """

    config: ConfiguracaoRelatorio
    linhas: int = 0
    duplicatas: int = 0
    nulos: pd.Series | None = None
    acumulados: dict[str, AcumuladoNumerico] = field(default_factory=dict)
    somas: pd.DataFrame | None = None
    recortes: list[pd.DataFrame] = field(default_factory=list)
    maximo: str = ""
    fatia_max: pd.DataFrame | None = None
    amostra: pd.DataFrame | None = None


def tabelas_em_blocos(
    config: ConfiguracaoRelatorio,
    pasta_landing: Path,
    tamanho: int,
) -> TabelasRelatorio:
    """Agrega um CSV grande sem carregar o histórico inteiro.

    Exemplo: tabelas_em_blocos(config, Path('landing'), 100_000).
    """
    caminho = exigir_csv(pasta_landing, config.arquivo)
    auxiliar = carregar_auxiliar(pasta_landing, config)
    estado = _percorrer(config, caminho, auxiliar, tamanho)
    recorte, referencia = _reunir_recorte(estado)
    return _fechar(estado, recorte, referencia)


def _percorrer(
    config: ConfiguracaoRelatorio,
    caminho: Path,
    auxiliar: pd.DataFrame | None,
    tamanho: int,
) -> EstadoBlocos:
    estado = EstadoBlocos(config)
    for bloco in iterar_blocos(caminho, config, tamanho):
        _incorporar(estado, bloco, auxiliar)
    return estado


def _incorporar(
    estado: EstadoBlocos,
    bloco: pd.DataFrame,
    auxiliar: pd.DataFrame | None,
) -> None:
    aparado = aparar_colunas(bloco)
    if not estado.acumulados:
        _iniciar(estado, aparado)
    preparado = preparar_com(aparado, estado.config, auxiliar)
    estado.linhas += len(preparado)
    estado.duplicatas += int(preparado.duplicated().sum())
    _guardar_amostra(estado, aparado)
    _nulos(estado, preparado)
    _medidas(estado, preparado)
    _somas(estado, preparado)
    _recorte(estado, preparado)


def _iniciar(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    exigir_colunas(bloco, estado.config)
    estado.config = com_numericas(bloco, estado.config)
    estado.acumulados = {
        medida: AcumuladoNumerico() for medida in colunas_medidas(estado.config)
    }


def _guardar_amostra(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    if estado.amostra is None:
        estado.amostra = bloco.head(10)


def _nulos(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    nulos = bloco.isna().sum()
    if estado.nulos is None:
        estado.nulos = nulos
        return
    estado.nulos = estado.nulos.add(nulos, fill_value=0)


def _medidas(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    for medida, acumulado in estado.acumulados.items():
        if medida in bloco.columns:
            acumulado.atualizar(bloco[medida])


def _somas(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    parcial = somas_mensais(bloco, estado.config)
    if parcial.empty:
        return
    if estado.somas is None:
        estado.somas = parcial
        return
    competencia = estado.config.competencia or ""
    estado.somas = somar_parciais(estado.somas, parcial, competencia)


def _recorte(estado: EstadoBlocos, bloco: pd.DataFrame) -> None:
    competencia = estado.config.competencia
    if competencia is None or competencia not in bloco.columns:
        return
    referencia = estado.config.referencia
    estado.recortes.append(bloco.loc[bloco[competencia] == referencia])
    _atualizar_maximo(estado, bloco, competencia)


def _atualizar_maximo(
    estado: EstadoBlocos, bloco: pd.DataFrame, competencia: str
) -> None:
    candidato = bloco[competencia].dropna().max()
    if pd.isna(candidato):
        return
    texto = str(candidato)
    if texto < estado.maximo:
        return
    fatia = bloco.loc[bloco[competencia] == texto]
    if texto > estado.maximo:
        estado.maximo = texto
        estado.fatia_max = fatia
        return
    estado.fatia_max = _concatenar(estado.fatia_max, fatia)


def _reunir_recorte(estado: EstadoBlocos) -> tuple[pd.DataFrame, str]:
    partes = [parte for parte in estado.recortes if not parte.empty]
    if partes:
        return pd.concat(partes, ignore_index=True), estado.config.referencia
    if estado.fatia_max is None or estado.fatia_max.empty:
        return pd.DataFrame(), ""
    return estado.fatia_max, estado.maximo


def _fechar(
    estado: EstadoBlocos,
    recorte: pd.DataFrame,
    referencia: str,
) -> TabelasRelatorio:
    relatorio = _conteudo_blocos(estado, recorte, referencia)
    return _capa(relatorio, estado, referencia)


def _conteudo_blocos(
    estado: EstadoBlocos,
    recorte: pd.DataFrame,
    referencia: str,
) -> TabelasRelatorio:
    config = estado.config
    medida, monetario = _medida(config, recorte)
    relatorio = TabelasRelatorio()
    relatorio.amostra = _amostra(estado)
    relatorio.qualidade = _qualidade(estado, recorte)
    relatorio.resumos = _resumos(estado, recorte, referencia)
    relatorio.por_competencia = _somas_prontas(estado)
    relatorio.rankings = tuple(rankings_referencia(recorte, config))
    relatorio.extremos = montar_extremos(recorte, config)
    relatorio.distribuicao = _serie(recorte, medida)
    relatorio.medida_grafico = medida
    relatorio.grafico_monetario = monetario
    relatorio.leitura_em_blocos = True
    relatorio.percentis_amostrais = bool(colunas_medidas(config))
    return relatorio


def _amostra(estado: EstadoBlocos) -> pd.DataFrame:
    if estado.amostra is None:
        return pd.DataFrame()
    return estado.amostra


def _qualidade(estado: EstadoBlocos, recorte: pd.DataFrame) -> pd.DataFrame:
    return qualidade_blocos(
        estado.config,
        estado.linhas,
        estado.duplicatas,
        estado.nulos,
        estado.acumulados,
        recorte,
    )


def _somas_prontas(estado: EstadoBlocos) -> pd.DataFrame:
    if estado.somas is None:
        return pd.DataFrame()
    return estado.somas


def _capa(
    relatorio: TabelasRelatorio,
    estado: EstadoBlocos,
    referencia: str,
) -> TabelasRelatorio:
    config = estado.config
    relatorio.referencia = referencia or config.referencia
    relatorio.linhas = estado.linhas
    relatorio.arquivo = config.arquivo
    relatorio.titulo = config.titulo
    relatorio.pasta = config.pasta
    relatorio.notas = config.notas
    relatorio.avisos = montar_avisos(
        config, relatorio.leitura_em_blocos, relatorio.percentis_amostrais
    )
    return relatorio


def _resumos(
    estado: EstadoBlocos, recorte: pd.DataFrame, referencia: str
) -> pd.DataFrame:
    partes = [
        resumo_acumulado("historico", medida, acumulado)
        for medida, acumulado in estado.acumulados.items()
        if acumulado.quantidade
    ]
    if referencia:
        partes.append(
            resumos_quadro(referencia, recorte, colunas_medidas(estado.config))
        )
    if not partes:
        return pd.DataFrame()
    return pd.concat(partes, ignore_index=True)


def _medida(config: ConfiguracaoRelatorio, recorte: pd.DataFrame) -> tuple[str, bool]:
    candidata = ""
    if config.monetarias:
        candidata = config.monetarias[0]
    elif config.quantidades:
        candidata = config.quantidades[0]
    if candidata not in recorte.columns:
        return "", False
    return candidata, candidata in config.monetarias


def _serie(recorte: pd.DataFrame, medida: str) -> pd.Series:
    if not medida or recorte.empty or medida not in recorte.columns:
        return pd.Series(dtype="float64")
    return pd.to_numeric(recorte[medida], errors="coerce").dropna()


def _concatenar(atual: pd.DataFrame | None, novo: pd.DataFrame) -> pd.DataFrame:
    if atual is None or atual.empty:
        return novo
    return pd.concat([atual, novo], ignore_index=True)
