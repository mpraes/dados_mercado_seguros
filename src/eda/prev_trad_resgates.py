import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_prev_trad_resgates.csv",
    titulo="Resgates de previdência tradicional",
    pasta="prev_trad_resgates",
    identificadores=("coenti",),
    monetarias=("resg_total", "resg_parcial"),
    competencia="damesano",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
