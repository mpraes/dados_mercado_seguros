import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_seguros.csv",
    titulo="Seguros por ramo",
    pasta="seguros",
    identificadores=("coenti",),
    dimensoes=("cogrupo", "coramo"),
    competencia="damesano",
    completar_numericas=True,
    juncao_arquivo="Ses_ramos.csv",
    juncao_esquerda="coramo",
    juncao_direita="coramo",
    juncao_rotulo="noramo",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
