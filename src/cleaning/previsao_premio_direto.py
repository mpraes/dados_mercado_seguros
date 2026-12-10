"""Limpeza de Ses_seguros.csv para a previsão de prêmio direto.

O quadro de saída permanece em reais. Escala e codificação categórica
são ajustadas só no período de treino, depois dos atributos e do corte temporal.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler

logger = logging.getLogger(__name__)

COLUNAS = ("damesano", "coenti", "cogrupo", "coramo", "premio_direto")
CHAVE = ("damesano", "coenti", "cogrupo", "coramo")
CODIGOS = ("coenti", "cogrupo", "coramo")
TREINO_ATE = "2022-12-01"


RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "storage" / "silver" / "ses_seguros_premio_direto.parquet"

@dataclass(frozen=True)
class DiagnosticoLimpeza:
    linhas_lidas: int
    linhas_sem_ramo: int
    duplicatas_exatas: int
    chaves_repetidas: int
    zeros: int
    negativos: int
    linhas_saida: int


def preparar(caminho: Path) -> tuple[pd.DataFrame, DiagnosticoLimpeza]:
    """Lê, valida, ordena e devolve o prêmio direto em reais."""
    bruto = pd.read_csv(
        caminho,
        sep=";",
        encoding="latin1",
        dtype="string",
        usecols=list(COLUNAS),
    )
    quadro = bruto.copy()
    for coluna in COLUNAS:
        quadro[coluna] = quadro[coluna].str.strip()

    sem_ramo = int(quadro["coramo"].isna().sum() + (quadro["coramo"] == "").sum())
    quadro = quadro.loc[quadro["coramo"].notna() & (quadro["coramo"] != "")].copy()

    quadro["damesano"] = pd.to_datetime(quadro["damesano"], format="%Y%m")
    quadro["premio_direto"] = pd.to_numeric(
        quadro["premio_direto"].str.replace(",", ".", regex=False),
        errors="coerce",
    )
    invalidos = int(quadro["premio_direto"].isna().sum())
    if invalidos:
        raise ValueError(f"{invalidos} prêmios diretos não viraram número.")

    duplicatas_exatas = int(quadro.duplicated().sum())
    quadro = quadro.drop_duplicates()
    chaves_repetidas = _exigir_chave_unica(quadro)

    quadro["premio_zero"] = quadro["premio_direto"].eq(0)
    quadro["premio_negativo"] = quadro["premio_direto"].lt(0)
    quadro = quadro.sort_values(list(CHAVE), kind="mergesort").reset_index(drop=True)

    diagnostico = DiagnosticoLimpeza(
        linhas_lidas=len(bruto),
        linhas_sem_ramo=sem_ramo,
        duplicatas_exatas=duplicatas_exatas,
        chaves_repetidas=chaves_repetidas,
        zeros=int(quadro["premio_zero"].sum()),
        negativos=int(quadro["premio_negativo"].sum()),
        linhas_saida=len(quadro),
    )
    logger.info("Limpeza concluída: %s", diagnostico)
    return quadro, diagnostico


def _exigir_chave_unica(quadro: pd.DataFrame) -> int:
    repetidas = quadro.duplicated(list(CHAVE), keep=False)
    quantidade = int(quadro.loc[repetidas, list(CHAVE)].drop_duplicates().shape[0])
    if quantidade:
        amostra = quadro.loc[repetidas, list(COLUNAS)].head(10)
        raise ValueError(
            f"{quantidade} chaves com prêmio divergente. Amostra:\n{amostra}"
        )
    return quantidade


def meses_ausentes(quadro: pd.DataFrame) -> pd.DataFrame:
    """Conta buracos por série, sem inserir prêmio zero."""
    serie = quadro[list(CODIGOS)].drop_duplicates()
    calendario = pd.date_range(quadro["damesano"].min(), quadro["damesano"].max(), freq="MS")
    observado = quadro.groupby(list(CODIGOS), observed=True)["damesano"].nunique()
    serie = serie.merge(observado.rename("meses_presentes"), on=list(CODIGOS), how="left")
    serie["meses_calendario"] = len(calendario)
    serie["meses_ausentes"] = serie["meses_calendario"] - serie["meses_presentes"]
    return serie.sort_values("meses_ausentes", ascending=False)


def ajustar_escala(treino: pd.DataFrame, colunas: list[str], metodo: str):
    """Ajusta min-max ou padronização só nas colunas numéricas do treino.

    metodo: 'minmax' ou 'padrao'. Árvores ficam sem esta etapa.
    """
    scaler = MinMaxScaler() if metodo == "minmax" else StandardScaler()
    scaler.fit(treino[colunas])
    return scaler


def aplicar_escala(quadro: pd.DataFrame, scaler, colunas: list[str]) -> pd.DataFrame:
    ajustado = quadro.copy()
    ajustado[colunas] = scaler.transform(ajustado[colunas])
    return ajustado


def ajustar_categoricas(treino: pd.DataFrame) -> ColumnTransformer:
    """One-hot dos códigos, com categoria desconhecida ignorada."""
    codificador = ColumnTransformer(
        [("codigos", OneHotEncoder(handle_unknown="ignore", sparse_output=True), list(CODIGOS))],
        remainder="drop",
    )
    return codificador.fit(treino[list(CODIGOS)])

def gravar(quadro: pd.DataFrame, destino: Path = DESTINO) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    quadro.to_parquet(destino, index=False)
    return destino

if __name__ == "__main__":
    origem = RAIZ / "storage" / "landing" / "Ses_seguros.csv"
    quadro, diagnostico = preparar(origem)
    gravar(quadro)
    print(diagnostico)
    print(DESTINO)