import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_Dados_Cap.csv",
    titulo="Dados de capitalização",
    pasta="dados_cap",
    identificadores=("coenti",),
    dimensoes=("codModal", "modalidade"),
    monetarias=("receitasCap", "valorResg", "sorteiosPagos"),
    competencia="damesano",
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
