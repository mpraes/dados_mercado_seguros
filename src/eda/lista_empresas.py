import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# A primeira linha do arquivo é vazia e a leitura a ignora.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="LISTAEMPRESAS.csv",
    titulo="Lista de empresas",
    pasta="lista_empresas",
    identificadores=("CodigoFIP",),
    textos=("NomeEntidade", "CNPJ"),
    notas=(
        "O nome deste arquivo não aparece como título na documentação. Os papéis seguem o cabeçalho, sem somar totais repetidos.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
