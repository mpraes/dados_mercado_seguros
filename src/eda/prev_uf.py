import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# Em previdência por UF, NUMPARTIC é número de participantes e pode ser somado.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_prev_uf.csv",
    titulo="Previdência por UF",
    pasta="prev_uf",
    identificadores=("COENTI",),
    dimensoes=("UF",),
    monetarias=("CONTRIB", "BENEFPAGO", "RESGPAGO"),
    quantidades=("NUMPARTIC", "NUMBENEF", "NUMRESG"),
    competencia="DAMESANO",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
