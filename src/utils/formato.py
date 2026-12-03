"""Formatação de números e competências para os relatórios."""

from __future__ import annotations

import math


def ausente(valor: object) -> bool:
    """Diz se o valor é nulo ou NaN.

    Exemplo: ausente(None) é True.
    """
    if valor is None:
        return True
    try:
        return math.isnan(float(valor))
    except (TypeError, ValueError):
        return False


def inteiro(valor: object) -> str:
    """Formata inteiro com ponto de milhar.

    Exemplo: inteiro(1234) devolve '1.234'.
    """
    if ausente(valor):
        return "—"
    return f"{int(round(float(valor))):,}".replace(",", ".")


def numero(valor: object, casas: int = 2) -> str:
    """Formata decimal no padrão brasileiro.

    Exemplo: numero(1.5) devolve '1,50'.
    """
    if ausente(valor):
        return "—"
    texto = f"{float(valor):,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def percentual(parte: object, total: object) -> str:
    """Formata a razão como percentual.

    Exemplo: percentual(1, 4) devolve '25,0%'.
    """
    if ausente(parte) or ausente(total) or float(total) == 0:
        return "—"
    return numero(100 * float(parte) / float(total), 1) + "%"


def reais(valor: object) -> str:
    """Formata valor monetário em reais.

    Exemplo: reais(10) devolve 'R$ 10,00'.
    """
    if ausente(valor):
        return ""
    sinal = "-" if float(valor) < 0 else ""
    return f"{sinal}R$ {numero(abs(float(valor)))}"


def competencia_legivel(valor: object) -> str:
    """Converte AAAAMM em AAAA/MM quando o texto tem esse formato.

    Exemplo: competencia_legivel('202609') devolve '2026/09'.
    """
    texto = str(valor)
    if len(texto) == 6 and texto.isdigit():
        return f"{texto[:4]}/{texto[4:]}"
    return texto


def encurtar(texto: object, limite: int = 42) -> str:
    """Encurta rótulo longo de gráfico.

    Exemplo: encurtar('abc', 2) devolve 'a…'.
    """
    conteudo = str(texto)
    if len(conteudo) <= limite:
        return conteudo
    return conteudo[: limite - 1] + "…"
