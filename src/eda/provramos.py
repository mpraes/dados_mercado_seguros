import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# Provisões por ramo são saldos. O código do ramo permanece dimensão.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="ses_provramos.csv",
    titulo="Provisões por ramo",
    pasta="provramos",
    identificadores=("coenti",),
    dimensoes=("coramo",),
    competencia="damesano",
    completar_numericas=True,
    juncao_arquivo="Ses_ramos.csv",
    juncao_esquerda="coramo",
    juncao_direita="coramo",
    juncao_rotulo="noramo",
    notas=("O valor é um saldo do mês. A série soma empresas dentro da competência.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
