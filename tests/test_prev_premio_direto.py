"""Atributos de prêmio direto usam só o passado de cada série."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from feature_engineering.prev_premio_direto import construir


def _quadro() -> pd.DataFrame:
    """Duas séries. A primeira pula abril; a segunda só existe para não vazar."""
    return pd.DataFrame(
        {
            "damesano": pd.to_datetime(
                [
                    "2020-03-01",
                    "2020-01-01",
                    "2020-06-01",
                    "2020-02-01",
                    "2020-05-01",
                    "2020-02-01",
                    "2020-01-01",
                ]
            ),
            "coenti": ["1", "1", "1", "1", "1", "2", "2"],
            "cogrupo": ["10", "10", "10", "10", "10", "10", "10"],
            "coramo": ["32", "32", "32", "32", "32", "32", "32"],
            "premio_direto": [-5.0, 10.0, 20.0, 0.0, 30.0, 100.0, 7.0],
        }
    )


def _linha(quadro: pd.DataFrame, empresa: str, competencia: str) -> pd.Series:
    marca = pd.Timestamp(competencia)
    linha = quadro.loc[quadro["coenti"].eq(empresa) & quadro["damesano"].eq(marca)]
    assert len(linha) == 1
    return linha.iloc[0]


def test_defasagem_respeita_o_calendario_e_deixa_mes_ausente_vazio() -> None:
    atributos = construir(_quadro())
    maio = _linha(atributos, "1", "2020-05-01")

    assert math.isnan(maio["premio_lag_1"])
    assert maio["premio_lag_2"] == pytest.approx(-5.0)
    assert maio["premio_lag_3"] == pytest.approx(0.0)
    assert math.isnan(maio["premio_lag_6"])
    assert math.isnan(maio["premio_lag_12"])
    assert len(atributos) == len(_quadro())
    assert "2020-04-01" not in set(atributos["damesano"].dt.strftime("%Y-%m-%d"))


def test_serie_vizinha_nao_entra_na_defasagem() -> None:
    fevereiro = _linha(construir(_quadro()), "2", "2020-02-01")
    assert fevereiro["premio_lag_1"] == pytest.approx(7.0)


def test_media_movel_ignora_o_mes_previsto_e_o_mes_ausente() -> None:
    atributos = construir(_quadro())
    junho = _linha(atributos, "1", "2020-06-01")
    marco = _linha(atributos, "1", "2020-03-01")

    assert junho["media_movel_3"] == pytest.approx((30.0 + -5.0) / 2)
    assert junho["media_movel_6"] == pytest.approx((30.0 + -5.0 + 0.0 + 10.0) / 4)
    assert marco["media_movel_12"] == pytest.approx((0.0 + 10.0) / 2)
    assert math.isnan(_linha(atributos, "1", "2020-01-01")["media_movel_12"])
    assert junho["premio_direto"] == pytest.approx(20.0)


def test_historico_anterior_preserva_zero_e_negativo() -> None:
    maio = _linha(construir(_quadro()), "1", "2020-05-01")

    assert maio["meses_premio_positivo"] == 1
    assert maio["meses_premio_zero"] == 1
    assert maio["ultimo_premio_positivo"] == pytest.approx(10.0)
    assert maio["media_historica"] == pytest.approx((10.0 + 0.0 + -5.0) / 3)
    assert maio["desvio_padrao_historico"] == pytest.approx(
        pd.Series([10.0, 0.0, -5.0]).std(ddof=1)
    )


def test_primeiro_mes_fica_sem_passado() -> None:
    janeiro = _linha(construir(_quadro()), "1", "2020-01-01")

    assert math.isnan(janeiro["premio_lag_1"])
    assert math.isnan(janeiro["media_historica"])
    assert math.isnan(janeiro["desvio_padrao_historico"])
    assert math.isnan(janeiro["ultimo_premio_positivo"])
    assert janeiro["meses_premio_positivo"] == 0
    assert janeiro["meses_premio_zero"] == 0


def test_calendario_da_competencia_prevista() -> None:
    junho = _linha(construir(_quadro()), "1", "2020-06-01")
    angulo = 2 * math.pi * 6 / 12

    assert junho["mes"] == 6
    assert junho["ano"] == 2020
    assert junho["trimestre"] == 2
    assert junho["sazonalidade_sin"] == pytest.approx(math.sin(angulo))
    assert junho["sazonalidade_cos"] == pytest.approx(math.cos(angulo))


def test_so_os_atributos_necessarios() -> None:
    colunas = set(construir(_quadro()).columns)
    assert colunas == {
        "damesano",
        "coenti",
        "cogrupo",
        "coramo",
        "premio_direto",
        "premio_lag_1",
        "premio_lag_2",
        "premio_lag_3",
        "premio_lag_6",
        "premio_lag_12",
        "media_movel_3",
        "media_movel_6",
        "media_movel_12",
        "mes",
        "ano",
        "trimestre",
        "sazonalidade_sin",
        "sazonalidade_cos",
        "meses_premio_positivo",
        "meses_premio_zero",
        "ultimo_premio_positivo",
        "media_historica",
        "desvio_padrao_historico",
    }


def test_chave_repetida_interrompe() -> None:
    quadro = _quadro().iloc[:2].copy()
    quadro["damesano"] = pd.Timestamp("2020-01-01")
    with pytest.raises(ValueError, match="chave"):
        construir(quadro)
