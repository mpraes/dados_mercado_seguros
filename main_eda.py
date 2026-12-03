"""Roda o relatório de cada CSV do landing."""

from __future__ import annotations

import importlib
import pkgutil
import sys
from pathlib import Path
from types import ModuleType

RAIZ = Path(__file__).resolve().parent
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar


def modulos_eda() -> tuple[ModuleType, ...]:
    """Carrega cada script que declara CONFIGURACAO.

    Exemplo: modulos_eda() inclui o módulo de ramos.
    """
    import eda

    modulos = [_carregar(info.name) for info in pkgutil.iter_modules(eda.__path__)]
    presentes = [modulo for modulo in modulos if modulo is not None]
    return tuple(sorted(presentes, key=_arquivo))


def rodar_todos() -> None:
    """Publica um relatório por tabela e lista o que falhou.

    Exemplo: rodar_todos() percorre os CSVs do landing.
    """
    falhas = _publicar_todos()
    if not falhas:
        print("EDA DE TODOS OS ARQUIVOS FINALIZADA")
        return
    _mostrar_falhas(falhas)
    raise SystemExit(1)


def _carregar(nome: str) -> ModuleType | None:
    modulo = importlib.import_module(f"eda.{nome}")
    if hasattr(modulo, "CONFIGURACAO"):
        return modulo
    return None


def _arquivo(modulo: ModuleType) -> str:
    return str(modulo.CONFIGURACAO.arquivo)


def _publicar_todos() -> tuple[str, ...]:
    falhas = [_publicar_um(modulo) for modulo in modulos_eda()]
    return tuple(falha for falha in falhas if falha)


def _publicar_um(modulo: ModuleType) -> str:
    config = modulo.CONFIGURACAO
    try:
        disparar(config)
    except Exception as erro:
        print(f"FALHA {config.arquivo}: {erro}")
        return f"{config.arquivo}: {erro}"
    return ""


def _mostrar_falhas(falhas: tuple[str, ...]) -> None:
    print("EDA ENCERRADA COM FALHAS")
    for falha in falhas:
        print(falha)


if __name__ == "__main__":
    rodar_todos()
