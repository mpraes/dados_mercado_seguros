import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# total_acoes e percentual não são somados. São repetidos por acionista.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_part_acion.csv",
    titulo="Participação acionária",
    pasta="part_acion",
    identificadores=("coenti",),
    textos=("noenti", "acionista"),
    dimensoes=("acionista",),
    quantidades=("acoes",),
    medias=("total_acoes", "percentual"),
    competencia="damesano",
    notas=(
        "O nome deste arquivo não aparece como título na documentação. Os papéis seguem o cabeçalho, sem somar totais repetidos.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
