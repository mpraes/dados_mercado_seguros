import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# Duplicatas permanecem. A grafia original do cargo é mantida.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_contatos.csv",
    titulo="Contatos",
    pasta="contatos",
    identificadores=("entcodigofip",),
    textos=("pesrazaosocial", "dircargo"),
    dimensoes=("dircargo", "entcodigofip", "pesrazaosocial"),
    competencia="damesano",
    chave=("damesano", "entcodigofip", "pesrazaosocial", "dircargo"),
    usar_distintos=True,
    notas=("O ranking do recorte usa combinações distintas.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
