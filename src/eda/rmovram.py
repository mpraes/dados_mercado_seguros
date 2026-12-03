import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# MRFMESANO vem como M/D/AAAA, por exemplo 12/1/2013, e vira AAAAMM na preparação.
# Códigos de ramo e grupo permanecem dimensão. As demais colunas numéricas são medidas.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_rmovram.csv",
    titulo="Movimentação por ramo",
    pasta="rmovram",
    identificadores=("ENTCODIGO",),
    dimensoes=("RAMCODIGO", "GRACODIGO"),
    competencia="MRFMESANO",
    completar_numericas=True,
    notas=("A soma é a dos valores informados e não representa exposição única.",),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
