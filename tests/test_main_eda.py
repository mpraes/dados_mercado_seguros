"""O lote lista os scripts e segue depois de uma falha."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import main_eda
from utils.configuracao_eda import ConfiguracaoRelatorio


class _Modulo:
    def __init__(self, arquivo: str) -> None:
        self.CONFIGURACAO = ConfiguracaoRelatorio(
            arquivo=arquivo,
            titulo=arquivo,
            pasta="pasta",
        )


def test_main_lista_os_41_csv() -> None:
    arquivos = [modulo.CONFIGURACAO.arquivo for modulo in main_eda.modulos_eda()]
    assert len(arquivos) == 41
    assert len(set(arquivos)) == 41
    assert all(nome.endswith(".csv") for nome in arquivos)


def test_rodar_todos_segue_apos_falha(monkeypatch: pytest.MonkeyPatch) -> None:
    chamadas: list[str] = []

    def publicar(config: ConfiguracaoRelatorio) -> None:
        chamadas.append(config.arquivo)
        if config.arquivo == "a.csv":
            raise FileNotFoundError(f"Arquivo {config.arquivo} ausente em landing.")

    monkeypatch.setattr(
        main_eda, "modulos_eda", lambda: (_Modulo("a.csv"), _Modulo("b.csv"))
    )
    monkeypatch.setattr(main_eda, "disparar", publicar)
    with pytest.raises(SystemExit):
        main_eda.rodar_todos()
    assert chamadas == ["a.csv", "b.csv"]
