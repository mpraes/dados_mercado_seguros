from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

RAIZ = Path(__file__).resolve().parents[2]
LANDING = RAIZ / "storage" / "landing"
REPORTS = RAIZ / "reports"


def caminho_landing(nome):
    return LANDING / nome


def caminho_relatorio(pasta):
    destino = REPORTS / pasta
    destino.mkdir(parents=True, exist_ok=True)
    return destino


def ler_landing(nome, nomes=None, **kwargs):
    """Lê um CSV de storage/landing.

    O padrão dos arquivos da SUSEP é separador ';' e codificação latin1.
    Passe `nomes` quando o arquivo não tiver cabeçalho. Os demais
    argumentos vão para pandas.read_csv, por exemplo nrows ou usecols.
    """
    params = {"sep": ";", "encoding": "latin1"}
    if nomes is not None:
        params["header"] = None
        params["names"] = list(nomes)
    params.update(kwargs)
    return pd.read_csv(caminho_landing(nome), **params)


def para_numerico(serie):
    """Converte texto com vírgula decimal para número, sem alterar a série original."""
    return pd.to_numeric(
        serie.astype("string").str.replace(",", ".", regex=False),
        errors="coerce",
    )


def resumo_numerico(serie):
    return pd.Series(
        {
            "quantidade": serie.count(),
            "media": serie.mean(),
            "mediana": serie.median(),
            "desvio_padrao": serie.std(),
            "minimo": serie.min(),
            "maximo": serie.max(),
            "q1": serie.quantile(0.25),
            "q2": serie.quantile(0.50),
            "q3": serie.quantile(0.75),
            "p90": serie.quantile(0.90),
            "p95": serie.quantile(0.95),
            "p99": serie.quantile(0.99),
            "assimetria": serie.skew(),
            "curtose": serie.kurtosis(),
        }
    )


def contagem(df, colunas, nome="registros"):
    return df.groupby(colunas).size().rename(nome).sort_values(ascending=False)


def ordenar(df, coluna, ascendente=False):
    return df.sort_values(coluna, ascending=ascendente).reset_index(drop=True)


def ranking(df, coluna, n=20):
    return ordenar(df, coluna).head(n).reset_index(drop=True)


def associados_multiplos(df, chave, atributo):
    """Chaves associadas a mais de um valor de atributo.

    Devolve a contagem dessas chaves e o detalhe, sem remover linhas de df.
    """
    contagem_atributo = df.groupby(chave)[atributo].nunique()
    multiplos = contagem_atributo[contagem_atributo > 1].sort_values(ascending=False)
    if multiplos.empty:
        detalhe = df.iloc[0:0][[chave, atributo]]
    else:
        detalhe = (
            df.loc[df[chave].isin(multiplos.index), [chave, atributo]]
            .drop_duplicates()
            .sort_values([chave, atributo])
        )
    return multiplos, detalhe


def relacionar(principal, auxiliar, esquerda, direita):
    """Left join que preserva todas as linhas do dataset principal.

    Devolve o resultado, as chaves duplicadas do auxiliar, os códigos do
    principal sem correspondência e as linhas do auxiliar sem uso.
    """
    chaves_esq = [esquerda] if isinstance(esquerda, str) else list(esquerda)
    chaves_dir = [direita] if isinstance(direita, str) else list(direita)
    resultado = principal.merge(
        auxiliar,
        how="left",
        left_on=chaves_esq,
        right_on=chaves_dir,
        indicator="__origem",
    )
    sem_correspondencia = resultado.loc[
        resultado["__origem"].eq("left_only"), chaves_esq
    ].drop_duplicates()
    resultado = resultado.drop(columns="__origem")
    if len(chaves_esq) == 1:
        sem_correspondencia = sem_correspondencia[chaves_esq[0]]

    duplicados = auxiliar.loc[auxiliar.duplicated(subset=chaves_dir, keep=False)]
    if len(chaves_dir) == 1:
        sem_utilizacao = auxiliar.loc[
            ~auxiliar[chaves_dir[0]].isin(principal[chaves_esq[0]])
        ]
    else:
        presentes = set(map(tuple, principal[chaves_esq].itertuples(index=False)))
        chave_aux = map(tuple, auxiliar[chaves_dir].itertuples(index=False))
        sem_utilizacao = auxiliar.loc[
            [chave not in presentes for chave in chave_aux]
        ]
    return resultado, duplicados, sem_correspondencia, sem_utilizacao


def grafico_barras(
    categorias, valores, titulo, xlabel, ylabel, caminho, figsize=(12, 8)
):
    quadro = pd.DataFrame(
        {"categoria": pd.Series(categorias).astype(str), "valor": list(valores)}
    )
    quadro = quadro.sort_values("valor", ascending=False)
    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        data=quadro,
        x="valor",
        y="categoria",
        order=quadro["categoria"].tolist(),
        orient="y",
        errorbar=None,
        ax=ax,
    )
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.savefig(caminho, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def grafico_histograma(serie, titulo, xlabel, caminho, bins=50, ylabel="Frequência"):
    fig, ax = plt.subplots()
    sns.histplot(x=serie.dropna(), bins=bins, ax=ax)
    ax.set_title(titulo)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.savefig(caminho, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def grafico_boxplot(serie, titulo, ylabel, caminho):
    fig, ax = plt.subplots()
    sns.boxplot(y=serie.dropna(), ax=ax)
    ax.set_title(titulo)
    ax.set_ylabel(ylabel)
    fig.savefig(caminho, bbox_inches="tight")
    plt.show()
    plt.close(fig)


class Relatorio:
    def __init__(self, max_linhas=None):
        self.secoes = []
        self.max_linhas = max_linhas

    def registrar(self, titulo, conteudo):
        if isinstance(conteudo, pd.DataFrame) and self.max_linhas is not None:
            if len(conteudo) > self.max_linhas:
                texto = (
                    f"{len(conteudo)} linhas. Primeiras {self.max_linhas}:\n"
                    + conteudo.head(self.max_linhas).to_string()
                )
            else:
                texto = conteudo.to_string()
        elif isinstance(conteudo, (pd.DataFrame, pd.Series)):
            texto = conteudo.to_string()
        else:
            texto = str(conteudo)
        bloco = f"{titulo}\n{texto}"
        self.secoes.append(bloco)
        print(bloco)
        print()

    def salvar(self, caminho):
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("\n\n".join(self.secoes) + "\n", encoding="utf-8")
        print(destino)
        return destino
