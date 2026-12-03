import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O valor do balanço é somado dentro do mesmo campo contábil.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="SES_Balanco.csv",
    titulo="Balanço",
    pasta="balanco",
    identificadores=("coenti",),
    dimensoes=("cmpid", "quadro", "seq"),
    monetarias=("valor",),
    competencia="damesano",
    juncao_arquivo="Ses_campos.csv",
    juncao_esquerda="cmpid",
    juncao_direita="nuitem",
    juncao_rotulo="noitem",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
