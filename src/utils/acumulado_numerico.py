"""Acumuladores exatos de soma e amostra para percentis."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from utils.eda import para_numerico

LIMITE_AMOSTRA = 8000


@dataclass
class AcumuladoNumerico:
    """Soma, extremos e amostra de uma medida.

    Exemplo: AcumuladoNumerico().atualizar(pd.Series([1.0, 2.0])).
    """

    quantidade: int = 0
    soma: float = 0.0
    soma_quadrados: float = 0.0
    minimo: float = float("inf")
    maximo: float = float("-inf")
    negativos: int = 0
    zeros: int = 0
    invalidos: int = 0
    amostra: list[float] = field(default_factory=list)
    vistos: int = 0

    def atualizar(self, serie: pd.Series) -> None:
        """Incorpora texto com vírgula decimal ou número."""
        validos = para_numerico(serie)
        self.invalidos += int(validos.isna().sum())
        valores = validos.dropna().to_numpy(dtype=float)
        self._extremos(valores)
        self._amostra(valores)

    def _extremos(self, valores: np.ndarray) -> None:
        if len(valores) == 0:
            return
        self.quantidade += int(len(valores))
        self.soma += float(valores.sum())
        self.soma_quadrados += float(np.square(valores).sum())
        self.minimo = min(self.minimo, float(valores.min()))
        self.maximo = max(self.maximo, float(valores.max()))
        self.negativos += int((valores < 0).sum())
        self.zeros += int((valores == 0).sum())

    def _amostra(self, valores: np.ndarray) -> None:
        if len(valores) == 0:
            return
        self.vistos = incluir_amostra(self.amostra, valores, self.vistos)


def incluir_amostra(
    amostra: list[float],
    valores: np.ndarray,
    vistos: int,
    limite: int = LIMITE_AMOSTRA,
) -> int:
    """Inclui valores numa amostra de tamanho limitado.

    Exemplo: incluir_amostra([], np.array([1.0]), 0) devolve 1.
    """
    total = vistos + int(len(valores))
    restantes = _completar(amostra, valores, limite)
    if len(restantes) == 0:
        return total
    escolhidos = restantes[np.random.random(len(restantes)) < (limite / total)]
    _substituir(amostra, escolhidos, limite)
    return total


def _completar(amostra: list[float], valores: np.ndarray, limite: int) -> np.ndarray:
    if len(amostra) >= limite:
        return valores
    falta = limite - len(amostra)
    amostra.extend(float(valor) for valor in valores[:falta])
    return valores[falta:]


def _substituir(amostra: list[float], escolhidos: np.ndarray, limite: int) -> None:
    if len(escolhidos) == 0 or not amostra:
        return
    posicoes = np.random.randint(0, min(limite, len(amostra)), size=len(escolhidos))
    for posicao, valor in zip(posicoes, escolhidos, strict=False):
        amostra[int(posicao)] = float(valor)
