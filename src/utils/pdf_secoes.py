"""Seções do PDF a partir das tabelas já calculadas."""

from __future__ import annotations

from html import escape

from reportlab.platypus import Image, Paragraph, Spacer

from utils.formato import competencia_legivel, inteiro, reais
from utils.pdf_capa import EstilosRelatorio
from utils.pdf_tabela import tabela_pdf
from utils.rankings_eda import RankingPronto
from utils.tabelas_relatorio import TabelasRelatorio


def secoes_pdf(
    tabelas: TabelasRelatorio,
    estilos: EstilosRelatorio,
    imagens: tuple[str, ...],
) -> list[object]:
    """Reúne capa, qualidade, números, gráficos, limites e conclusão.

    Exemplo: secoes_pdf(tabelas, estilos, ('a.png',)).
    """
    fluxo: list[object] = []
    fluxo.extend(_capa(tabelas, estilos))
    fluxo.extend(_texto(estilos, "Objetivo", _objetivo(tabelas)))
    fluxo.extend(_tabela(estilos, "Qualidade", tabelas.qualidade))
    fluxo.extend(_tabela(estilos, "Estatísticas", tabelas.resumos))
    fluxo.extend(_imagens(estilos, imagens))
    fluxo.extend(_rankings(estilos, tabelas.rankings))
    fluxo.extend(_texto(estilos, "Limitações", _limitacoes(tabelas)))
    fluxo.extend(_texto(estilos, "Conclusão", _conclusao(tabelas)))
    return fluxo


def _capa(tabelas: TabelasRelatorio, estilos: EstilosRelatorio) -> list[object]:
    referencia = competencia_legivel(tabelas.referencia or "cadastro")
    return [
        _paragrafo(tabelas.titulo, estilos.titulo),
        _paragrafo(f"Arquivo {tabelas.arquivo}. Recorte {referencia}.", estilos.corpo),
        _paragrafo(f"{inteiro(tabelas.linhas)} linhas lidas.", estilos.corpo),
        Spacer(1, 12),
    ]


def _objetivo(tabelas: TabelasRelatorio) -> str:
    return (
        f"Este relatório descreve {tabelas.arquivo} sem apagar linhas por nulo, "
        "duplicidade ou extremo. As somas seguem o papel de cada coluna."
    )


def _texto(estilos: EstilosRelatorio, titulo: str, corpo: str) -> list[object]:
    return [
        _paragrafo(titulo, estilos.secao),
        _paragrafo(corpo, estilos.corpo),
    ]


def _tabela(estilos: EstilosRelatorio, titulo: str, quadro: object) -> list[object]:
    import pandas as pd

    if not isinstance(quadro, pd.DataFrame) or quadro.empty:
        return []
    return [_paragrafo(titulo, estilos.secao), tabela_pdf(quadro), Spacer(1, 8)]


def _imagens(estilos: EstilosRelatorio, imagens: tuple[str, ...]) -> list[object]:
    fluxo: list[object] = [_paragrafo("Distribuição", estilos.secao)]
    for caminho in imagens:
        fluxo.append(Image(caminho, width=430, height=240))
        fluxo.append(Spacer(1, 8))
    if len(fluxo) == 1:
        return []
    return fluxo


def _rankings(
    estilos: EstilosRelatorio, rankings: tuple[RankingPronto, ...]
) -> list[object]:
    fluxo: list[object] = []
    for ranking in rankings[:4]:
        fluxo.append(_paragrafo(ranking.titulo, estilos.secao))
        fluxo.append(tabela_pdf(_exibir(ranking)))
        fluxo.append(Spacer(1, 8))
    return fluxo


def _exibir(ranking: RankingPronto) -> object:
    quadro = ranking.quadro.head(15).copy()
    quadro["rotulo"] = quadro["rotulo"].map(_curto)
    if ranking.monetario and "valor" in quadro.columns:
        quadro["valor"] = quadro["valor"].map(reais)
    return quadro


def _paragrafo(texto: object, estilo: object) -> Paragraph:
    return Paragraph(escape(str(texto)), estilo)


def _curto(valor: object) -> str:
    texto = str(valor)
    if len(texto) <= 40:
        return texto
    return texto[:39] + "…"


def _limitacoes(tabelas: TabelasRelatorio) -> str:
    frases = list(tabelas.notas) + list(tabelas.avisos)
    if not frases:
        return "Nenhuma limitação adicional foi declarada para esta tabela."
    return " ".join(frases)


def _conclusao(tabelas: TabelasRelatorio) -> str:
    if not tabelas.rankings or tabelas.rankings[0].quadro.empty:
        return f"O arquivo {tabelas.arquivo} tem {inteiro(tabelas.linhas)} linhas."
    primeiro = tabelas.rankings[0]
    lider = primeiro.quadro.iloc[0]
    valor = reais(lider["valor"]) if primeiro.monetario else str(lider["valor"])
    return (
        f"No primeiro ranking, {lider['rotulo']} lidera com {valor}. "
        f"O arquivo tem {inteiro(tabelas.linhas)} linhas."
    )


def colunas_linha(tabelas: TabelasRelatorio) -> tuple[str, ...]:
    """Nomes numéricos da série mensal, sem a contagem de registros.

    Exemplo: colunas_linha(tabelas) devolve até três medidas.
    """
    quadro = tabelas.por_competencia
    if quadro.empty:
        return ()
    numericas = quadro.select_dtypes(include="number").columns
    return tuple(coluna for coluna in numericas if coluna != "registros")[:3]
