"""Monta as tabelas do relatório a partir do CSV inteiro."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from utils.avisos_eda import montar_avisos
from utils.configuracao_eda import ConfiguracaoRelatorio, colunas_medidas
from utils.extremos_eda import montar_extremos
from utils.juncao_eda import carregar_auxiliar
from utils.leitura_landing import exigir_csv, ler_quadro
from utils.preparar_quadro import (
    aparar_colunas,
    com_numericas,
    exigir_colunas,
    preparar_com,
)
from utils.qualidade_eda import linhas_grafia, qualidade_memoria
from utils.rankings_eda import RankingPronto, ranking_historico, rankings_referencia
from utils.resumos_eda import resumos_quadro
from utils.serie_mensal import recorte_referencia, somas_mensais
from utils.tabelas_relatorio import TabelasRelatorio
from utils.vigencia_tabela import montar_vigencia


def tabelas_em_memoria(
    config: ConfiguracaoRelatorio,
    pasta_landing: Path,
) -> TabelasRelatorio:
    """Lê o arquivo e devolve qualidade, resumos e rankings.

    Exemplo: tabelas_em_memoria(config, Path('landing')).
    """
    caminho = exigir_csv(pasta_landing, config.arquivo)
    bruto = aparar_colunas(ler_quadro(caminho, config))
    exigir_colunas(bruto, config)
    config = com_numericas(bruto, config)
    auxiliar = carregar_auxiliar(pasta_landing, config)
    quadro = preparar_com(bruto, config, auxiliar)
    return _montar(config, bruto, quadro)


def _montar(
    config: ConfiguracaoRelatorio,
    bruto: pd.DataFrame,
    quadro: pd.DataFrame,
) -> TabelasRelatorio:
    recorte, referencia = recorte_referencia(quadro, config)
    relatorio = _conteudo(config, bruto, quadro, recorte, referencia)
    return _capa(relatorio, config, quadro, referencia)


def _conteudo(
    config: ConfiguracaoRelatorio,
    bruto: pd.DataFrame,
    quadro: pd.DataFrame,
    recorte: pd.DataFrame,
    referencia: str,
) -> TabelasRelatorio:
    vigencia = referencia or config.referencia
    indicadores, duracao = montar_vigencia(quadro, config, vigencia)
    relatorio = TabelasRelatorio()
    relatorio.amostra = bruto.head(10)
    relatorio.qualidade = _qualidade(quadro, bruto, config)
    relatorio.resumos = _juntar(quadro, recorte, referencia, config, duracao)
    relatorio.por_competencia = somas_mensais(quadro, config)
    relatorio.rankings = _rankings(quadro, recorte, config)
    relatorio.extremos = montar_extremos(recorte, config)
    relatorio.vigencia = indicadores
    return _com_distribuicao(relatorio, config, recorte)


def _juntar(
    quadro: pd.DataFrame,
    recorte: pd.DataFrame,
    referencia: str,
    config: ConfiguracaoRelatorio,
    duracao: pd.DataFrame,
) -> pd.DataFrame:
    return _concatenar(_resumos(quadro, recorte, referencia, config), duracao)


def _com_distribuicao(
    relatorio: TabelasRelatorio,
    config: ConfiguracaoRelatorio,
    recorte: pd.DataFrame,
) -> TabelasRelatorio:
    medida, monetario = _medida_grafico(config, recorte)
    relatorio.distribuicao = _serie(recorte, medida)
    relatorio.medida_grafico = medida
    relatorio.grafico_monetario = monetario
    return relatorio


def _capa(
    relatorio: TabelasRelatorio,
    config: ConfiguracaoRelatorio,
    quadro: pd.DataFrame,
    referencia: str,
) -> TabelasRelatorio:
    relatorio.referencia = referencia or config.referencia
    relatorio.linhas = len(quadro)
    relatorio.arquivo = config.arquivo
    relatorio.titulo = config.titulo
    relatorio.pasta = config.pasta
    relatorio.notas = config.notas
    relatorio.avisos = montar_avisos(config, False, False)
    return relatorio


def _resumos(
    quadro: pd.DataFrame,
    recorte: pd.DataFrame,
    referencia: str,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    medidas = colunas_medidas(config)
    partes = [resumos_quadro("historico", quadro, medidas)]
    if referencia:
        partes.append(resumos_quadro(referencia, recorte, medidas))
    return pd.concat(partes, ignore_index=True)


def _rankings(
    quadro: pd.DataFrame,
    recorte: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> tuple[RankingPronto, ...]:
    prontos = list(rankings_referencia(recorte, config))
    historico = ranking_historico(quadro, config)
    if historico is not None:
        prontos.append(historico)
    return tuple(prontos)


def _medida_grafico(
    config: ConfiguracaoRelatorio,
    recorte: pd.DataFrame,
) -> tuple[str, bool]:
    metrica = ""
    if config.monetarias:
        metrica = config.monetarias[0]
    elif config.limites:
        metrica = config.limites[0]
    elif config.quantidades:
        metrica = config.quantidades[0]
    elif config.medias:
        metrica = config.medias[0]
    if metrica not in recorte.columns:
        return "", False
    return metrica, metrica in config.monetarias or metrica in config.limites


def _serie(recorte: pd.DataFrame, medida: str) -> pd.Series:
    if not medida or medida not in recorte.columns:
        return pd.Series(dtype="float64")
    return pd.to_numeric(recorte[medida], errors="coerce").dropna()


def _qualidade(
    quadro: pd.DataFrame,
    bruto: pd.DataFrame,
    config: ConfiguracaoRelatorio,
) -> pd.DataFrame:
    qualidade = qualidade_memoria(quadro, config, len(quadro))
    extra = linhas_grafia(bruto, config)
    if not extra:
        return qualidade
    grafia = pd.DataFrame(extra, columns=["indicador", "valor"])
    return pd.concat([qualidade, grafia], ignore_index=True)


def _concatenar(resumos: pd.DataFrame, duracao: pd.DataFrame) -> pd.DataFrame:
    if duracao.empty:
        return resumos
    return pd.concat([resumos, duracao], ignore_index=True)
