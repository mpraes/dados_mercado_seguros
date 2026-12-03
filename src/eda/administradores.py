import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# Duplicatas permanecem no relatório. A grafia original do cargo é mantida.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_Administradores.csv",
    titulo="Administradores",
    pasta="administradores",
    identificadores=("entcodigofip",),
    textos=("pesrazaosocial", "dircargo"),
    dimensoes=("dircargo", "entcodigofip", "pesrazaosocial"),
    competencia="damesano",
    chave=("damesano", "entcodigofip", "pesrazaosocial", "dircargo"),
    usar_distintos=True,
    notas=(
        "O ranking usa combinações distintas. As linhas repetidas continuam na qualidade.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
