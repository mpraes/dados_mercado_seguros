import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# O fim 210001 é sentinela de vigência aberta e fica fora da duração.
# A coluna mercado vem vazia em todas as linhas.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="Ses_campos.csv",
    titulo="Campos contábeis",
    pasta="campos",
    identificadores=("nuitem",),
    textos=("noitem", "mercado"),
    dimensoes=("nuquad",),
    coluna_inicio="inivigencia",
    coluna_fim="fimvigencia",
    sentinela_fim="210001",
    notas=(
        "A vigência usa a competência 202609 só para classificar vigente e encerrado.",
        "Nenhuma tabela de valores é juntada a este cadastro.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
