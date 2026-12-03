import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="SES_UF2.csv",
    titulo="Prêmios e sinistros por UF",
    pasta="uf2",
    identificadores=("coenti",),
    dimensoes=("ramos", "UF", "gracodigo"),
    monetarias=(
        "premio_dir",
        "premio_ret",
        "sin_dir",
        "prem_ret_liq",
        "salvados",
        "recuperacao",
    ),
    competencia="damesano",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
