import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O limite de retenção não é somado entre ramos.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_limite_ret.csv",
    titulo="Limite de retenção por ramo",
    pasta="limite_ret",
    identificadores=("coenti",),
    dimensoes=("coramo",),
    limites=("valor",),
    competencia="damesano",
    juncao_arquivo="Ses_ramos.csv",
    juncao_esquerda="coramo",
    juncao_direita="coramo",
    juncao_rotulo="noramo",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
