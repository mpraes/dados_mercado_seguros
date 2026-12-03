import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O estoque é saldo do mês. Cancelados e resgatados são quantidades do período.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_quantcap.csv",
    titulo="Quantidades de capitalização",
    pasta="quantcap",
    identificadores=("COENTI",),
    niveis=("ESTOQUE_TITULOS",),
    quantidades=("CANCELADOS", "RESGATADOS"),
    competencia="DAMESANO",
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
