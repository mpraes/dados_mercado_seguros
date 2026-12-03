import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O estoque é saldo do mês. Inclusões, exclusões e cancelados são quantidades.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_quantprev_part.csv",
    titulo="Quantidades de participantes",
    pasta="quantprev_part",
    identificadores=("COENTI",),
    dimensoes=("TIPO",),
    niveis=("ESTOQUE",),
    quantidades=("INCLUSOES", "EXCLUSOES", "CANCELADOS"),
    competencia="DAMESANO",
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
