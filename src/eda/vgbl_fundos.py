import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_vgbl_fundos.csv",
    titulo="Fundos VGBL",
    pasta="vgbl_fundos",
    identificadores=("coenti",),
    niveis=("fundos",),
    competencia="damesano",
    notas=("O valor é um saldo do mês. A série soma empresas dentro da competência.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
