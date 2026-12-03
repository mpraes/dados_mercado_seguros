"""Estilos e rodapé das páginas do relatório."""

from __future__ import annotations

from dataclasses import dataclass

from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate


@dataclass(frozen=True)
class EstilosRelatorio:
    """Estilos de parágrafo usados no PDF.

    Exemplo: EstilosRelatorio.criar().corpo formata o texto corrido.
    """

    titulo: ParagraphStyle
    secao: ParagraphStyle
    corpo: ParagraphStyle

    @staticmethod
    def criar() -> EstilosRelatorio:
        """Monta título, seção e corpo.

        Exemplo: EstilosRelatorio.criar().
        """
        base = getSampleStyleSheet()
        corpo = ParagraphStyle(
            "corpo",
            parent=base["Normal"],
            alignment=TA_JUSTIFY,
            fontName="Times-Roman",
            fontSize=10,
            leading=14,
            spaceAfter=8,
        )
        return EstilosRelatorio(base["Title"], base["Heading2"], corpo)


def documento(caminho: str) -> BaseDocTemplate:
    """Cria o documento com cabeçalho e número de página.

    Exemplo: documento('relatorio.pdf').build(fluxo).
    """
    doc = BaseDocTemplate(
        caminho,
        pagesize=A4,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.6 * cm,
    )
    quadro = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="corpo")
    doc.addPageTemplates([PageTemplate(id="pagina", frames=[quadro], onPage=_rodape)])
    return doc


def _rodape(canvas: Canvas, doc: BaseDocTemplate) -> None:
    canvas.saveState()
    canvas.setFont("Times-Roman", 8)
    canvas.drawString(1.6 * cm, 0.8 * cm, "EDA do mercado de seguros")
    canvas.drawRightString(A4[0] - 1.6 * cm, 0.8 * cm, f"Página {doc.page}")
    canvas.restoreState()
