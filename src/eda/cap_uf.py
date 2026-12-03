import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# NUMPARTIC é a média de participantes e não é somada.
# A grafia Am da UF é unificada só na agregação.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_cap_uf.csv",
    titulo="Capitalização por UF",
    pasta="cap_uf",
    identificadores=("COENTI",),
    dimensoes=("UF",),
    monetarias=("PREMIO", "RESGPAGO", "SORTPAGO"),
    medias=("NUMPARTIC",),
    quantidades=("RESGATANTES", "SORTEIOS"),
    competencia="DAMESANO",
    uniformizar=("UF",),
    notas=(
        "A soma é a dos valores informados e não representa exposição única.",
        "Negativos e extremos permanecem na distribuição.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
