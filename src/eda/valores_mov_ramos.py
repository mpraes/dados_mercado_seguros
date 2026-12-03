import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O valor é somado dentro do mesmo campo e ramo.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="SES_ValoresMovRamos.csv",
    titulo="Valores de movimentação por ramo",
    pasta="valores_mov_ramos",
    identificadores=("coenti",),
    dimensoes=("cmpid", "ramcodigo", "gracodigo", "quadro", "seq"),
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
