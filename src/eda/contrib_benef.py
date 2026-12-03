import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_Contrib_Benef.csv",
    titulo="Contribuições e benefícios",
    pasta="contrib_benef",
    identificadores=("coenti",),
    dimensoes=("tipoProd",),
    monetarias=("contrib", "benef"),
    competencia="damesano",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
