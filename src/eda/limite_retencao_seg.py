# %%
import sys
import html
import logging
from pathlib import Path

import pandas as pd
import numpy as np

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
    KeepTogether,
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics


# %%
RAIZ = Path(__file__).resolve().parents[2]
SRC = RAIZ / "src"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from utils import (
    Relatorio,
    associados_multiplos,
    caminho_relatorio,
    contagem,
    grafico_barras,
    grafico_boxplot,
    grafico_histograma,
    ler_landing,
    ordenar,
    para_numerico,
    ranking,
    relacionar,
    resumo_numerico,
)


# %%
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

COLUNAS = [
    "cod_empresa",
    "nome_empresa",
    "cod_ramo",
    "valor_limite_retencao",
    "ano_mes",
]

COMPETENCIA = "202609"

PASTA = caminho_relatorio("limite_retencao")
PASTA.mkdir(parents=True, exist_ok=True)

relatorio = Relatorio()
registrar_original = relatorio.registrar

# Armazena os mesmos resultados registrados no TXT
# para utilizá-los também na construção do PDF.
conteudo_pdf = []


def registrar(titulo, conteudo):
    registrar_original(titulo, conteudo)
    conteudo_pdf.append((titulo, conteudo))


# %%
def corrigir_nome_categoria(valor):
    """Recupera caracteres de nomes lidos com codificação latin1."""
    if pd.isna(valor):
        return pd.NA

    texto = str(valor)

    try:
        return texto.encode("latin1").decode("cp1252")
    except UnicodeError:
        return texto


def rotulo_categoria(quadro):
    nome = quadro["nome_categoria"].astype("string")

    if nome.duplicated().any() or nome.isna().any():
        return quadro["cod_ramo"].astype(str) + " — " + nome.fillna("")

    return nome


# %%
logger.info("Iniciando leitura dos dados.")

df = ler_landing("LimiteRetProxVig.csv", nomes=COLUNAS)

registrar("Amostra", df.sample(min(10, len(df)), random_state=42))
registrar("Tipos", df.dtypes)

ano_mes_data = pd.to_datetime(
    df["ano_mes"].astype(str),
    format="%Y%m",
    errors="coerce",
)

registrar("ano_mes em datetime", ano_mes_data.unique())

registrar("Nulos", df.isna().sum())

duplicados = df.duplicated(keep=False)

registrar(
    "Quantidade de registros duplicados",
    int(duplicados.sum()),
)

registrar(
    "Registros duplicados",
    df.loc[duplicados],
)

valor = para_numerico(df["valor_limite_retencao"])

registrar(
    "Estatísticas de valor_limite_retencao",
    valor.describe(),
)

nome_empresa = df["nome_empresa"].astype("string").str.strip()

registrar("Empresas distintas", int(df["cod_empresa"].nunique()))
registrar("Ramos distintos", int(df["cod_ramo"].nunique()))
registrar("Nomes distintos", int(nome_empresa.nunique()))


# %%
empresas_varios_nomes, detalhe_nomes = associados_multiplos(
    df.assign(nome_empresa=nome_empresa),
    "cod_empresa",
    "nome_empresa",
)

if empresas_varios_nomes.empty:
    registrar(
        "Empresas associadas a mais de um nome",
        "Nenhuma empresa está associada a mais de um nome.",
    )
else:
    registrar(
        "Empresas associadas a mais de um nome",
        empresas_varios_nomes,
    )
    registrar("Nomes dessas empresas", detalhe_nomes)


empresas_por_ramo = df.groupby("cod_ramo")["cod_empresa"].nunique()

ramos_varias_empresas = empresas_por_ramo[
    empresas_por_ramo > 1
].sort_values(ascending=False)

registrar(
    "Ramos associados a mais de uma empresa",
    ramos_varias_empresas,
)


# %%
chave = ["cod_empresa", "cod_ramo"]

repeticoes = df.duplicated(subset=chave, keep=False)

registrar(
    "Combinações distintas de cod_empresa + cod_ramo",
    int(df[chave].drop_duplicates().shape[0]),
)

registrar(
    "Registros em combinações cod_empresa + cod_ramo duplicadas",
    int(repeticoes.sum()),
)

if repeticoes.any():
    registrar(
        "Combinações cod_empresa + cod_ramo duplicadas",
        df.loc[repeticoes, chave].drop_duplicates().sort_values(chave),
    )
else:
    registrar(
        "Combinações cod_empresa + cod_ramo duplicadas",
        "Nenhuma combinação repetida.",
    )


registrar(
    "Quantidade de registros por empresa",
    contagem(df, ["cod_empresa", "nome_empresa"]),
)

registrar(
    "Quantidade de registros por ramo",
    contagem(df, "cod_ramo"),
)


# %%
registrar("Tipo numérico de valor_limite_retencao", valor.dtype)

registrar(
    "Valores com vírgula decimal",
    int(
        df["valor_limite_retencao"]
        .astype("string")
        .str.contains(",", na=False)
        .sum()
    ),
)

registrar(
    "Valores não convertidos",
    int(valor.isna().sum()),
)


# %%
base = df.assign(
    limite=valor,
    nome_empresa=nome_empresa,
)

por_empresa = base.groupby("cod_empresa", as_index=False).agg(
    nome_empresa=("nome_empresa", "first"),
    quantidade_ramos=("cod_ramo", "nunique"),
    media_limites=("limite", "mean"),
    mediana_limites=("limite", "median"),
    maior_limite_individual=("limite", "max"),
    soma_aritmetica_limites=("limite", "sum"),
)

por_empresa = ordenar(
    por_empresa,
    "maior_limite_individual",
)

ranking_empresas = ranking(
    por_empresa,
    "maior_limite_individual",
    20,
)

registrar(
    "Ranking das 20 empresas com maiores limites registrados em um ramo",
    ranking_empresas,
)


# %%
por_ramo = base.groupby("cod_ramo", as_index=False).agg(
    quantidade_empresas=("cod_empresa", "nunique"),
    media_limites=("limite", "mean"),
    mediana_limites=("limite", "median"),
    maior_limite_individual=("limite", "max"),
)

por_ramo = ordenar(
    por_ramo,
    "maior_limite_individual",
)

ranking_ramos = ranking(
    por_ramo,
    "maior_limite_individual",
    20,
)

registrar(
    "Ranking dos 20 ramos com maiores limites registrados",
    ranking_ramos,
)

registrar(
    "Por empresa: quantidade de ramos, média, mediana, maior limite individual e soma aritmética dos limites. A soma aritmética não representa capacidade total de retenção.",
    por_empresa,
)

registrar(
    "Por ramo: quantidade de empresas, média, mediana e maior limite individual",
    por_ramo,
)


# %%
grafico_barras(
    ranking_empresas["nome_empresa"],
    ranking_empresas["maior_limite_individual"],
    "20 empresas com maiores limites registrados em um ramo",
    "Maior limite individual em um ramo",
    "Empresa",
    PASTA / "ranking_empresas_maior_limite.png",
)

grafico_barras(
    ranking_ramos["cod_ramo"],
    ranking_ramos["maior_limite_individual"],
    "20 ramos com maiores limites registrados",
    "Maior limite individual",
    "Ramo",
    PASTA / "ranking_ramos_maior_limite.png",
    figsize=(10, 8),
)


# %%
registrar("Valores negativos", df.loc[valor < 0])
registrar("Valores iguais a zero", df.loc[valor == 0])
registrar("Describe do dataframe", df.describe())

registrar("ano_mes mínimo", df["ano_mes"].min())
registrar("ano_mes máximo", df["ano_mes"].max())

registrar("Dimensões", df.shape)

registrar(
    "Contagem de ano_mes",
    df["ano_mes"].value_counts(),
)


# %%
competencia = df.loc[
    df["ano_mes"].astype(str) == COMPETENCIA
].copy()

valor_competencia = para_numerico(
    competencia["valor_limite_retencao"]
)

registrar(
    f"Limite de retenção — competência {COMPETENCIA}",
    resumo_numerico(valor_competencia),
)


# %%
grafico_histograma(
    valor_competencia,
    f"Histograma do limite de retenção — {COMPETENCIA}",
    "valor_limite_retencao",
    PASTA / f"limite_retencao_histograma_{COMPETENCIA}.png",
)

grafico_boxplot(
    valor_competencia,
    f"Boxplot do limite de retenção — {COMPETENCIA}",
    "valor_limite_retencao",
    PASTA / f"limite_retencao_boxplot_{COMPETENCIA}.png",
)


# %%
logger.info("Iniciando enriquecimento dos ramos.")

ramos = ler_landing("Ses_ramos.csv")

df_ramos, duplicados_coramo, codigos_sem_correspondencia, ramos_sem_uso = relacionar(
    df,
    ramos,
    "cod_ramo",
    "coramo",
)

registrar(
    "Quantidade de códigos duplicados em coramo",
    int(duplicados_coramo["coramo"].nunique()),
)

registrar(
    "Registros com coramo duplicado",
    duplicados_coramo[["coramo", "noramo"]],
)

registrar(
    "Códigos de cod_ramo sem correspondência em coramo",
    int(codigos_sem_correspondencia.shape[0]),
)

registrar(
    "cod_ramo sem correspondência",
    codigos_sem_correspondencia
    if not codigos_sem_correspondencia.empty
    else "Nenhum código sem correspondência.",
)

registrar(
    "Códigos de coramo sem utilização no dataset principal",
    int(ramos_sem_uso["coramo"].nunique()),
)

registrar(
    "Ramos auxiliares sem utilização",
    ramos_sem_uso[["coramo", "noramo"]],
)

registrar(
    "Amostra do relacionamento — cod_ramo e noramo",
    df_ramos[["cod_ramo", "noramo"]].sample(
        min(10, len(df_ramos)),
        random_state=42,
    ),
)


# %%
enriquecido = df_ramos.assign(
    limite=para_numerico(df_ramos["valor_limite_retencao"]),
    noramo=df_ramos["noramo"].astype("string").str.strip(),
)

nomes_lidos = enriquecido["noramo"]
nomes_corrigidos = nomes_lidos.map(corrigir_nome_categoria)

nomes_alterados = (
    pd.DataFrame({
        "lido": nomes_lidos,
        "corrigido": nomes_corrigidos,
    })
    .dropna()
    .drop_duplicates()
    .loc[lambda quadro: quadro["lido"] != quadro["corrigido"]]
    .sort_values("lido")
    .reset_index(drop=True)
)

registrar(
    "Nomes de categoria com codificação corrigida a partir do arquivo de ramos",
    nomes_alterados
    if not nomes_alterados.empty
    else "Nenhum nome precisou de correção.",
)

enriquecido = enriquecido.assign(
    noramo=nomes_corrigidos,
)

registrar(
    "Linhas do dataset enriquecido e do dataset principal",
    f"{len(enriquecido)} em df_ramos e {len(df)} em df.",
)


# %%
codigos_varios_nomes, detalhe_nomes_codigo = associados_multiplos(
    enriquecido,
    "cod_ramo",
    "noramo",
)

if codigos_varios_nomes.empty:
    registrar(
        "Códigos associados a mais de um noramo",
        "Nenhum código está associado a mais de um nome.",
    )
else:
    registrar(
        "Códigos associados a mais de um noramo",
        codigos_varios_nomes,
    )
    registrar(
        "Nomes desses códigos",
        detalhe_nomes_codigo,
    )


registrar(
    "Registros com noramo ausente",
    int(enriquecido["noramo"].isna().sum()),
)


# %%
tamanho_codigo = enriquecido["cod_ramo"].astype("string").str.len()

codigos_curtos = enriquecido.loc[
    tamanho_codigo.le(2),
    ["cod_ramo", "noramo"],
].drop_duplicates()

registrar(
    "Códigos com até 2 dígitos",
    codigos_curtos
    if not codigos_curtos.empty
    else (
        "Nenhum. Cada categoria é o cod_ramo do dataset enriquecido. "
        "Ramos distintos não foram reunidos pelo prefixo de grupo."
    ),
)


# %%
codigo_noramo = pd.to_numeric(
    enriquecido["noramo"].str.extract(
        r"^(\d+)",
        expand=False,
    ),
    errors="coerce",
)

nome_divergente = enriquecido.loc[
    codigo_noramo.isna()
    | codigo_noramo.ne(enriquecido["cod_ramo"]),
    ["cod_ramo", "noramo"],
].drop_duplicates()

registrar(
    "noramo cujo código inicial difere de cod_ramo",
    nome_divergente
    if not nome_divergente.empty
    else "Nenhum.",
)


# %%
nomes_categoria = (
    enriquecido.groupby("cod_ramo")["noramo"]
    .agg(
        lambda nomes: " | ".join(
            sorted(nomes.dropna().astype(str).unique())
        )
    )
    .rename("nome_categoria")
)

por_codigo = enriquecido.groupby(
    "cod_ramo",
    as_index=False,
).agg(
    quantidade_empresas=("cod_empresa", "nunique"),
    media_limites=("limite", "mean"),
    mediana_limites=("limite", "median"),
    desvio_padrao=("limite", "std"),
    menor_limite=("limite", "min"),
    maior_limite=("limite", "max"),
)

por_codigo = por_codigo.merge(
    nomes_categoria,
    on="cod_ramo",
    how="left",
)

por_codigo["nome_categoria"] = (
    por_codigo["nome_categoria"].replace("", pd.NA)
)

por_codigo = por_codigo[
    [
        "cod_ramo",
        "nome_categoria",
        "quantidade_empresas",
        "media_limites",
        "mediana_limites",
        "desvio_padrao",
        "menor_limite",
        "maior_limite",
    ]
]

registrar(
    "Por categoria: código, nome, quantidade de empresas, média, mediana, desvio padrão, mínimo e máximo. Cada limite entra como valor individual.",
    ordenar(por_codigo, "cod_ramo", ascendente=True),
)


# %%
uma_empresa = ordenar(
    por_codigo.loc[
        por_codigo["quantidade_empresas"].eq(1)
    ],
    "cod_ramo",
    ascendente=True,
)

ate_cinco = (
    por_codigo.loc[
        por_codigo["quantidade_empresas"].le(5)
    ]
    .sort_values(["quantidade_empresas", "cod_ramo"])
    .reset_index(drop=True)
)

registrar(
    "Categorias com apenas uma empresa",
    uma_empresa
    if not uma_empresa.empty
    else "Nenhuma categoria com apenas uma empresa.",
)

registrar(
    "Categorias com até cinco empresas",
    ate_cinco
    if not ate_cinco.empty
    else "Nenhuma categoria com até cinco empresas.",
)


# %%
ranking_media = ranking(
    por_codigo,
    "media_limites",
    20,
)

ranking_mediana = ranking(
    por_codigo,
    "mediana_limites",
    20,
)

ranking_maior_limite = ranking(
    por_codigo,
    "maior_limite",
    20,
)

registrar(
    "Ranking das 20 categorias com maior média de limite, com a quantidade de empresas",
    ranking_media,
)

registrar(
    "Ranking das 20 categorias com maior mediana, com a quantidade de empresas",
    ranking_mediana,
)

registrar(
    "Ranking das 20 categorias com maior limite individual",
    ranking_maior_limite,
)


# %%
grafico_barras(
    rotulo_categoria(ranking_media),
    ranking_media["media_limites"] / 1_000_000,
    "20 categorias com maior média de limite",
    "Média do limite (R$ milhões)",
    "Categoria",
    PASTA / "ranking_categorias_maior_media.png",
    figsize=(12, 8),
)

grafico_barras(
    rotulo_categoria(ranking_mediana),
    ranking_mediana["mediana_limites"] / 1_000_000,
    "20 categorias com maior mediana de limite",
    "Mediana do limite (R$ milhões)",
    "Categoria",
    PASTA / "ranking_categorias_maior_mediana.png",
    figsize=(12, 8),
)

grafico_barras(
    rotulo_categoria(ranking_maior_limite),
    ranking_maior_limite["maior_limite"] / 1_000_000,
    "20 categorias com maior limite individual",
    "Maior limite individual (R$ milhões)",
    "Categoria",
    PASTA / "ranking_categorias_maior_limite.png",
    figsize=(12, 8),
)


# %%
# GERAÇÃO DO RELATÓRIO PDF


def formatar_valor(valor):
    """Formata valores numéricos para apresentação no relatório."""

    if pd.isna(valor):
        return ""

    if isinstance(valor, (int, np.integer)):
        return f"{valor:,}".replace(",", ".")

    if isinstance(valor, (float, np.floating)):
        return (
            f"{valor:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

    return str(valor)


def converter_conteudo(conteudo):
    """Converte objetos registrados em estruturas apresentáveis no PDF."""

    if isinstance(conteudo, pd.DataFrame):
        return conteudo.copy()

    if isinstance(conteudo, pd.Series):
        return conteudo.to_frame()

    if isinstance(conteudo, pd.Index):
        return pd.DataFrame({"Valor": conteudo.astype(str)})

    if isinstance(conteudo, pd.DataFrame):
        return conteudo

    return None


def criar_tabela_pdf(df_tabela, estilos):
    """Transforma DataFrame em tabela ReportLab."""

    if df_tabela.empty:
        return Paragraph("Nenhum registro encontrado.", estilos["Normal"])

    limite_linhas = 30
    total_linhas = len(df_tabela)

    tabela = df_tabela.head(limite_linhas).copy()

    dados = [
        [
            Paragraph(
                html.escape(str(coluna)),
                estilos["TabelaCabecalho"],
            )
            for coluna in tabela.columns
        ]
    ]

    for _, linha in tabela.iterrows():
        dados.append([
            Paragraph(
                html.escape(formatar_valor(valor)),
                estilos["TabelaCelula"],
            )
            for valor in linha
        ])

    tabela_pdf = Table(
        dados,
        repeatRows=1,
        hAlign="LEFT",
    )

    tabela_pdf.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#D9E2EC")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9"),
            ]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )

    elementos = [tabela_pdf]

    if total_linhas > limite_linhas:
        elementos.extend([
            Spacer(1, 5),
            Paragraph(
                f"Exibindo {limite_linhas} de {total_linhas} registros.",
                estilos["Nota"],
            ),
        ])

    return elementos


def adicionar_grafico(story, caminho, estilos):
    """Adiciona gráfico PNG ao PDF, respeitando a área útil."""

    caminho = Path(caminho)

    if not caminho.exists():
        return

    try:
        imagem = Image(str(caminho))

        largura_maxima = 17 * cm
        altura_maxima = 21 * cm

        proporcao = min(
            largura_maxima / imagem.imageWidth,
            altura_maxima / imagem.imageHeight,
        )

        imagem.drawWidth = imagem.imageWidth * proporcao
        imagem.drawHeight = imagem.imageHeight * proporcao

        story.append(imagem)
        story.append(Spacer(1, 12))

    except Exception:
        logger.exception("Não foi possível adicionar o gráfico %s", caminho)


def cabecalho_rodape(canvas, documento):
    """Desenha cabeçalho e rodapé em todas as páginas."""

    canvas.saveState()

    largura, altura = A4

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))

    canvas.drawString(
        2 * cm,
        altura - 1.2 * cm,
        "Análise exploratória — Limites de retenção",
    )

    canvas.drawRightString(
        largura - 2 * cm,
        1.1 * cm,
        f"Página {documento.page}",
    )

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(
        2 * cm,
        altura - 1.4 * cm,
        largura - 2 * cm,
        altura - 1.4 * cm,
    )

    canvas.restoreState()


def gerar_pdf():
    logger.info("Gerando relatório PDF.")

    caminho_pdf = (
        PASTA
        / f"relatorio_eda_limites_retencao_{COMPETENCIA}.pdf"
    )

    documento = SimpleDocTemplate(
        str(caminho_pdf),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=2 * cm,
        bottomMargin=1.8 * cm,
        title="Relatório EDA — Limites de Retenção",
        author="Análise de Dados",
    )

    estilos = getSampleStyleSheet()

    estilos.add(
        ParagraphStyle(
            name="TituloCapa",
            parent=estilos["Title"],
            fontName="Helvetica-Bold",
            fontSize=23,
            leading=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#243B53"),
            spaceAfter=20,
        )
    )

    estilos.add(
        ParagraphStyle(
            name="SubtituloCapa",
            parent=estilos["Normal"],
            fontSize=13,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#64748B"),
            spaceAfter=10,
        )
    )

    estilos.add(
        ParagraphStyle(
            name="Secao",
            parent=estilos["Heading2"],
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#243B53"),
            spaceBefore=12,
            spaceAfter=8,
        )
    )

    estilos.add(
        ParagraphStyle(
            name="TabelaCabecalho",
            parent=estilos["Normal"],
            fontSize=7,
            leading=9,
            textColor=colors.white,
        )
    )

    estilos.add(
        ParagraphStyle(
            name="TabelaCelula",
            parent=estilos["Normal"],
            fontSize=6.5,
            leading=8,
            wordWrap="CJK",
        )
    )

    estilos.add(
        ParagraphStyle(
            name="Nota",
            parent=estilos["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#64748B"),
        )
    )

    story = []

    # Capa
    story.extend([
        Spacer(1, 5 * cm),
        Paragraph(
            "RELATÓRIO DE ANÁLISE EXPLORATÓRIA",
            estilos["TituloCapa"],
        ),
        Paragraph(
            "Limites de Retenção",
            estilos["SubtituloCapa"],
        ),
        Spacer(1, 1 * cm),
        Paragraph(
            f"Competência: {COMPETENCIA[:4]}/{COMPETENCIA[4:]}",
            estilos["SubtituloCapa"],
        ),
        Spacer(1, 1 * cm),
        Paragraph(
            "Análise estatística, distribuição dos limites, "
            "empresas e categorias de seguros.",
            estilos["SubtituloCapa"],
        ),
        PageBreak(),
    ])

    # Introdução
    story.extend([
        Paragraph("1. Objetivo e escopo", estilos["Secao"]),
        Paragraph(
            "Este relatório apresenta uma análise exploratória "
            "dos limites individuais de retenção registrados na "
            "base analisada. O objetivo é caracterizar a distribuição "
            "dos valores e comparar os resultados por empresa e ramo.",
            estilos["Normal"],
        ),
        Spacer(1, 8),
        Paragraph(
            "A base apresentada corresponde à competência "
            f"{COMPETENCIA}. Portanto, os resultados representam "
            "um retrato dessa competência, não uma evolução histórica.",
            estilos["Normal"],
        ),
        Spacer(1, 12),
    ])

    # Resultados registrados no relatório original
    for indice, (titulo, conteudo) in enumerate(conteudo_pdf, start=1):

        story.append(
            Paragraph(
                html.escape(str(titulo)),
                estilos["Secao"],
            )
        )

        tabela = converter_conteudo(conteudo)

        if tabela is not None:
            resultado_tabela = criar_tabela_pdf(tabela, estilos)

            if isinstance(resultado_tabela, list):
                story.extend(resultado_tabela)
            else:
                story.append(resultado_tabela)

        elif isinstance(conteudo, (int, float, np.number)):
            story.append(
                Paragraph(
                    html.escape(formatar_valor(conteudo)),
                    estilos["Normal"],
                )
            )

        else:
            texto = str(conteudo)

            story.append(
                Paragraph(
                    html.escape(texto[:3000]).replace("\n", "<br/>"),
                    estilos["Normal"],
                )
            )

        story.append(Spacer(1, 8))

    # Gráficos
    story.append(PageBreak())
    story.append(
        Paragraph("Gráficos da análise", estilos["Secao"])
    )

    graficos = [
        PASTA / f"limite_retencao_histograma_{COMPETENCIA}.png",
        PASTA / f"limite_retencao_boxplot_{COMPETENCIA}.png",
        PASTA / "ranking_empresas_maior_limite.png",
        PASTA / "ranking_ramos_maior_limite.png",
        PASTA / "ranking_categorias_maior_media.png",
        PASTA / "ranking_categorias_maior_mediana.png",
        PASTA / "ranking_categorias_maior_limite.png",
    ]

    for caminho in graficos:
        if caminho.exists():
            story.append(
                Paragraph(
                    html.escape(caminho.stem.replace("_", " ").title()),
                    estilos["Heading3"],
                )
            )
            adicionar_grafico(story, caminho, estilos)

    # Limitações metodológicas
    story.extend([
        PageBreak(),
        Paragraph(
            "Limitações metodológicas",
            estilos["Secao"],
        ),
        Paragraph(
            "Os limites individuais não devem ser interpretados "
            "automaticamente como capacidade total de retenção de "
            "uma empresa. A soma de limites de ramos distintos "
            "pode não representar uma exposição agregada válida.",
            estilos["Normal"],
        ),
        Spacer(1, 8),
        Paragraph(
            "Valores extremos identificados estatisticamente não "
            "são necessariamente erros. Sua interpretação depende "
            "da natureza do risco, das regras de retenção e da "
            "consistência dos registros.",
            estilos["Normal"],
        ),
        Spacer(1, 8),
        Paragraph(
            "A análise utiliza uma única competência. Não é possível "
            "inferir tendências temporais, crescimento ou mudanças "
            "estruturais do mercado a partir desta base isolada.",
            estilos["Normal"],
        ),
        Spacer(1, 15),
        Paragraph(
            "Conclusão",
            estilos["Secao"],
        ),
        Paragraph(
            "A base permite caracterizar a distribuição dos limites "
            "individuais e identificar empresas e categorias com "
            "maiores valores registrados. As conclusões devem ser "
            "interpretadas considerando as limitações de escopo e "
            "a natureza dos limites analisados.",
            estilos["Normal"],
        ),
    ])

    documento.build(
        story,
        onFirstPage=cabecalho_rodape,
        onLaterPages=cabecalho_rodape,
    )

    logger.info("PDF gerado: %s", caminho_pdf)

    return caminho_pdf


# %%
# SALVAMENTO DOS RELATÓRIOS

relatorio.salvar(PASTA / "limite_retencao.txt")

caminho_pdf = gerar_pdf()

print("\n" + "=" * 60)
print("EDA FINALIZADA")
print("=" * 60)
print(f"Diretório de saída: {PASTA}")
print(f"Relatório TXT: {PASTA / 'limite_retencao.txt'}")
print(f"Relatório PDF: {caminho_pdf}")
print("=" * 60)