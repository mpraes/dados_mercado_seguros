import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_dependencias.csv",
    titulo="Dependências",
    pasta="dependencias",
    identificadores=("id", "coenti"),
    dimensoes=("uf", "tipo", "pais"),
    textos=("endereco", "cidade", "bairro", "cep"),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
