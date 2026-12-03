"""Grava CSV, PNG, TXT e PDF de um relatório já calculado."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from utils.eda import Relatorio
from utils.formato import encurtar
from utils.graficos_eda import (
    grafico_barras,
    grafico_boxplot,
    grafico_histograma,
    grafico_linhas,
)
from utils.pdf_capa import EstilosRelatorio, documento
from utils.pdf_secoes import colunas_linha, secoes_pdf
from utils.tabelas_relatorio import TabelasRelatorio


def gravar_saidas(tabelas: TabelasRelatorio, destino: Path) -> Path:
    """Grava as tabelas, os gráficos, o TXT e o PDF.

    Exemplo: gravar_saidas(tabelas, Path('reports/ramos')) devolve o PDF.
    """
    destino.mkdir(parents=True, exist_ok=True)
    _csv(tabelas, destino)
    imagens = _graficos(tabelas, destino)
    _txt(tabelas, destino)
    return _pdf(tabelas, destino, imagens)


def nome_pdf(tabelas: TabelasRelatorio) -> str:
    """Nome do PDF com a competência ou a marca de cadastro.

    Exemplo: nome_pdf(tabelas) para a pasta ramos.
    """
    recorte = _trecho_arquivo(tabelas.referencia or "cadastro")
    return f"relatorio_eda_{tabelas.pasta}_{recorte}.pdf"


def _trecho_arquivo(texto: str) -> str:
    """Remove barras do recorte para o PDF caber num arquivo.

    Exemplo: _trecho_arquivo('9/1/2013') devolve '9_1_2013'.
    """
    limpo = "".join(caractere if caractere.isalnum() else "_" for caractere in texto)
    return limpo.strip("_") or "cadastro"


def _csv(tabelas: TabelasRelatorio, destino: Path) -> None:
    _salvar(tabelas.amostra, destino / "amostra.csv")
    _salvar(tabelas.qualidade, destino / "qualidade.csv")
    _salvar(tabelas.resumos, destino / "resumos.csv")
    _salvar(tabelas.por_competencia, destino / "por_competencia.csv")
    _salvar(tabelas.extremos, destino / "extremos.csv")
    _salvar(tabelas.vigencia, destino / "vigencia.csv")
    for indice, ranking in enumerate(tabelas.rankings, start=1):
        _salvar(ranking.quadro, destino / f"ranking_{indice}.csv")


def _salvar(quadro: pd.DataFrame, caminho: Path) -> None:
    if quadro is None or quadro.empty:
        return
    quadro.to_csv(caminho, index=False, sep=";")


def _graficos(tabelas: TabelasRelatorio, destino: Path) -> tuple[str, ...]:
    imagens: list[str] = []
    imagens.extend(_barras(tabelas, destino))
    imagens.extend(_distribuicao(tabelas, destino))
    imagens.extend(_linhas(tabelas, destino))
    return tuple(imagens)


def _barras(tabelas: TabelasRelatorio, destino: Path) -> list[str]:
    caminhos: list[str] = []
    for indice, ranking in enumerate(tabelas.rankings[:2], start=1):
        if ranking.quadro.empty:
            continue
        topo = ranking.quadro.head(20)
        caminho = destino / f"ranking_{indice}.png"
        grafico_barras(
            topo["rotulo"].map(encurtar),
            topo["valor"],
            ranking.titulo,
            "valor",
            "categoria",
            caminho,
        )
        caminhos.append(str(caminho))
    return caminhos


def _distribuicao(tabelas: TabelasRelatorio, destino: Path) -> list[str]:
    serie = _serie_grafico(tabelas)
    if serie.empty:
        return []
    unidade = "R$ milhões" if tabelas.grafico_monetario else tabelas.medida_grafico
    histograma = destino / "distribuicao.png"
    caixa = destino / "boxplot.png"
    grafico_histograma(serie, tabelas.medida_grafico, unidade, histograma)
    grafico_boxplot(serie, tabelas.medida_grafico, unidade, caixa)
    return [str(histograma), str(caixa)]


def _serie_grafico(tabelas: TabelasRelatorio) -> pd.Series:
    serie = tabelas.distribuicao
    if len(serie) > 20000:
        serie = serie.sample(20000, random_state=1)
    if tabelas.grafico_monetario:
        return serie / 1_000_000
    return serie


def _linhas(tabelas: TabelasRelatorio, destino: Path) -> list[str]:
    colunas = colunas_linha(tabelas)
    if not colunas:
        return []
    caminho = destino / "serie.png"
    eixo = tabelas.por_competencia.columns[0]
    grafico_linhas(
        tabelas.por_competencia,
        eixo,
        colunas[:3],
        "Série por competência",
        "soma do mês",
        caminho,
    )
    return [str(caminho)]


def _txt(tabelas: TabelasRelatorio, destino: Path) -> None:
    relatorio = Relatorio(max_linhas=30)
    relatorio.registrar("Arquivo", tabelas.arquivo)
    relatorio.registrar("Qualidade", tabelas.qualidade)
    relatorio.registrar("Resumos", tabelas.resumos)
    relatorio.salvar(destino / f"{tabelas.pasta}.txt")


def _pdf(tabelas: TabelasRelatorio, destino: Path, imagens: tuple[str, ...]) -> Path:
    caminho = destino / nome_pdf(tabelas)
    estilos = EstilosRelatorio.criar()
    documento(str(caminho)).build(secoes_pdf(tabelas, estilos, imagens))
    return caminho
