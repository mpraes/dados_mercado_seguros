import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_gruposramos.csv",
    titulo="Grupos de ramos",
    pasta="grupos_ramos",
    identificadores=("GRAID", "GRACODIGO"),
    textos=("GRANOME",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
