import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from eda.disparar import disparar
from utils.configuracao_eda import ConfiguracaoRelatorio

# Limite de retenção não é exposição e não é somado entre ramos.
CONFIGURACAO = ConfiguracaoRelatorio(
    arquivo="LimiteRetProxVig.csv",
    titulo="Limites de retenção da próxima vigência",
    pasta="limite_retencao",
    identificadores=("cod_empresa",),
    textos=("nome_empresa",),
    dimensoes=("cod_ramo",),
    limites=("valor_limite_retencao",),
    competencia="ano_mes",
    sem_cabecalho=True,
    nomes_colunas=(
        "cod_empresa",
        "nome_empresa",
        "cod_ramo",
        "valor_limite_retencao",
        "ano_mes",
    ),
    juncao_arquivo="Ses_ramos.csv",
    juncao_esquerda="cod_ramo",
    juncao_direita="coramo",
    juncao_rotulo="noramo",
    notas=(
        "A soma é a dos valores informados e não representa exposição única.",
        "O arquivo não tem cabeçalho. Os nomes das colunas são os desta configuração.",
    ),
)

if __name__ == "__main__":
    disparar(CONFIGURACAO)
