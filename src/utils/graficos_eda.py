"""Gráficos salvos em arquivo, sem abrir janela."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def grafico_barras(
    categorias: pd.Series,
    valores: pd.Series,
    titulo: str,
    xlabel: str,
    ylabel: str,
    caminho: Path | str,
    figsize: tuple[float, float] = (12, 8),
) -> None:
    """Salva barras horizontais ordenadas.

    Exemplo: grafico_barras(categorias, valores, 'UF', 'R$', 'UF', 'a.png').
    """
    quadro = _quadro_barras(categorias, valores)
    fig, ax = plt.subplots(figsize=figsize)
    _desenhar_barras(ax, quadro)
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _gravar(fig, caminho)


def grafico_histograma(
    serie: pd.Series,
    titulo: str,
    xlabel: str,
    caminho: Path | str,
    bins: int = 50,
    ylabel: str = "Frequência",
) -> None:
    """Salva o histograma de uma série numérica.

    Exemplo: grafico_histograma(serie, 'Prêmio', 'R$', 'a.png').
    """
    fig, ax = plt.subplots()
    sns.histplot(x=serie.dropna(), bins=bins, ax=ax)
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _gravar(fig, caminho)


def grafico_boxplot(
    serie: pd.Series,
    titulo: str,
    ylabel: str,
    caminho: Path | str,
) -> None:
    """Salva o boxplot de uma série numérica.

    Exemplo: grafico_boxplot(serie, 'Prêmio', 'R$', 'a.png').
    """
    fig, ax = plt.subplots()
    sns.boxplot(y=serie.dropna(), ax=ax)
    ax.set_title(titulo)
    ax.set_ylabel(ylabel)
    _gravar(fig, caminho)


def grafico_linhas(
    quadro: pd.DataFrame,
    eixo_x: str,
    colunas: tuple[str, ...],
    titulo: str,
    ylabel: str,
    caminho: Path | str,
) -> None:
    """Salva uma linha por coluna ao longo da competência.

    Exemplo: grafico_linhas(quadro, 'DAMESANO', ('PREMIO',), 'Série', 'R$', 'a.png').
    """
    if quadro.empty or eixo_x not in quadro.columns:
        return
    fig, ax = plt.subplots(figsize=(12, 6))
    _desenhar_linhas(ax, quadro, eixo_x, colunas)
    _rotular_linhas(ax, titulo, ylabel)
    _gravar(fig, caminho)


def _quadro_barras(categorias: pd.Series, valores: pd.Series) -> pd.DataFrame:
    quadro = pd.DataFrame({"categoria": _unicos(categorias), "valor": list(valores)})
    return quadro.sort_values("valor", ascending=False)


def _desenhar_barras(ax: plt.Axes, quadro: pd.DataFrame) -> None:
    sns.barplot(
        data=quadro,
        x="valor",
        y="categoria",
        order=quadro["categoria"].tolist(),
        orient="y",
        errorbar=None,
        ax=ax,
    )


def _desenhar_linhas(
    ax: plt.Axes,
    quadro: pd.DataFrame,
    eixo_x: str,
    colunas: tuple[str, ...],
) -> None:
    for coluna in colunas:
        if coluna in quadro.columns:
            ax.plot(quadro[eixo_x].astype(str), quadro[coluna], label=coluna)


def _rotular_linhas(ax: plt.Axes, titulo: str, ylabel: str) -> None:
    ax.set_title(titulo)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", labelrotation=90)
    ax.legend()


def _gravar(fig: plt.Figure, caminho: Path | str) -> None:
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, bbox_inches="tight")
    plt.close(fig)


def _unicos(categorias: pd.Series) -> list[str]:
    vistos: dict[str, int] = {}
    saida: list[str] = []
    for item in pd.Series(categorias).astype(str):
        vezes = vistos.get(item, 0)
        vistos[item] = vezes + 1
        saida.append(item if vezes == 0 else f"{item} ({vezes + 1})")
    return saida
