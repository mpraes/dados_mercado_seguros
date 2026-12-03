import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O campo valor desta tabela é um código de competência, não um valor em reais.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_diversos.csv",
    titulo="Diversos",
    pasta="diversos",
    textos=("descricao", "valor"),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
