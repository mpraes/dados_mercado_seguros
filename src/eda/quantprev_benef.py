import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O estoque é saldo do mês. Inclusões e exclusões são quantidades do período.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_quantprev_benef.csv",
    titulo="Quantidades de beneficiários",
    pasta="quantprev_benef",
    identificadores=("COENTI",),
    dimensoes=("TIPO",),
    niveis=("ESTOQUE",),
    quantidades=("INCLUSOES", "EXCLUSOES"),
    competencia="DAMESANO",
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
