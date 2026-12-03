import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O valor é somado dentro do mesmo campo.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_valoresresmovgrupos.csv",
    titulo="Valores de resseguro movimentados por grupo",
    pasta="valores_resmov_grupos",
    identificadores=("COENTI", "ID"),
    dimensoes=("CMPID", "GRACODIGO"),
    monetarias=("VALOR",),
    competencia="DAMESANO",
    juncao_arquivo="Ses_campos.csv",
    juncao_esquerda="CMPID",
    juncao_direita="nuitem",
    juncao_rotulo="noitem",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
