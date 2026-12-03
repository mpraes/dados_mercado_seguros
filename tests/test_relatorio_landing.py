"""Testes do relatório reutilizável. Nenhum abre storage/landing."""

from __future__ import annotations

import ast
import importlib
from pathlib import Path

import pandas as pd
import pytest

from utils.acumulado_numerico import AcumuladoNumerico, incluir_amostra
from utils.configuracao_eda import (
    ConfiguracaoRelatorio,
    colunas_declaradas,
    colunas_fluxo,
    colunas_medidas,
    colunas_serie,
    com_monetarias,
)
from utils.formato import (
    ausente,
    competencia_legivel,
    encurtar,
    inteiro,
    numero,
    percentual,
    reais,
)
from utils.juncao_eda import anexar_rotulo, carregar_auxiliar, corrigir_cp1252
from utils.leitura_landing import (
    cabe_em_memoria,
    exigir_csv,
    iterar_blocos,
    ler_quadro,
    linhas_iniciais_vazias,
)
from utils.preparar_quadro import (
    aparar_colunas,
    coluna_numerica,
    com_numericas,
    contar_maiusculas,
    exemplo_maiuscula,
    exigir_colunas,
    uniformizar,
)
from utils.publicar_relatorio_landing import publicar_relatorio_landing
from utils.registro_json import configurar_log, log_evento
from utils.resumos_eda import quadro_resumo, resumo_acumulado, resumos_de_serie
from utils.serie_mensal import recorte_referencia, somar_parciais, somas_mensais
from utils.vigencia_eda import meses_entre, partes_data
from utils.vigencia_tabela import montar_vigencia


class LandingFalso:
    """Pasta temporária com CSV em memória gravado em latin1."""

    def __init__(self, raiz: Path) -> None:
        self.landing = raiz / "landing"
        self.reports = raiz / "reports"
        self.landing.mkdir(parents=True)
        self.reports.mkdir(parents=True)

    def gravar(self, nome: str, conteudo: str) -> None:
        """Grava o texto como bytes latin1."""
        (self.landing / nome).write_bytes(conteudo.encode("latin1"))


def configuracao(**kwargs: object) -> ConfiguracaoRelatorio:
    """Monta uma configuração curta de teste."""
    base = {"arquivo": "tabela.csv", "titulo": "Tabela", "pasta": "tabela"}
    base.update(kwargs)
    return ConfiguracaoRelatorio(**base)


def test_formato_brasileiro() -> None:
    assert ausente(None) is True
    assert inteiro(1234) == "1.234"
    assert numero(1.5) == "1,50"
    assert percentual(1, 4) == "25,0%"
    assert reais(10) == "R$ 10,00"
    assert reais(-2) == "-R$ 2,00"
    assert competencia_legivel("202609") == "2026/09"
    assert encurtar("abc", 2) == "a…"


def test_quadro_resumo_nao_usa_names() -> None:
    quadro = quadro_resumo(pd.Series({"media": 1.0}))
    assert list(quadro.columns) == ["estatistica", "valor"]
    texto = Path("src/utils/resumos_eda.py").read_text()
    assert "reset_index(names=" not in texto


def test_meses_entre_aceita_competencia_unica() -> None:
    meses = meses_entre(pd.Series(["202001"]), "202609")
    assert int(meses.iloc[0]) == 80
    ano, mes = partes_data(pd.Timestamp("2026-09-01"))
    assert (ano, mes) == (2026, 9)


def test_competencia_com_barra_usa_o_ultimo_mes(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar(
        "tabela.csv",
        "id;MRFMESANO;valor\n1;9/1/2013;10\n1;12/1/2013;4\n1;6/1/1999;1\n",
    )
    config = configuracao(
        identificadores=("id",),
        competencia="MRFMESANO",
        monetarias=("valor",),
        dimensoes=("id",),
    )
    pdf = publicar_relatorio_landing(config, falso.landing, falso.reports)
    assert pdf.name == "relatorio_eda_tabela_201312.pdf"
    assert pdf.is_file()


def test_arquivo_ausente_cita_o_nome(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    with pytest.raises(FileNotFoundError, match="tabela.csv"):
        exigir_csv(falso.landing, "tabela.csv")


def test_linha_inicial_vazia_e_ignorada(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar("lista.csv", "\nCodigo;Nome\n1;A\n")
    caminho = falso.landing / "lista.csv"
    assert linhas_iniciais_vazias(caminho) == 1
    config = configuracao(
        arquivo="lista.csv", identificadores=("Codigo",), textos=("Nome",)
    )
    quadro = ler_quadro(caminho, config)
    assert list(quadro.columns) == ["Codigo", "Nome"]
    assert quadro.loc[0, "Codigo"] == "1"


def test_soma_em_blocos_coincide_com_memoria(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar(
        "tabela.csv",
        "coenti;damesano;valor\n1;202609;10,5\n1;202608;2\n2;202609;7,5\n2;202601;1\n",
    )
    config = configuracao(
        identificadores=("coenti",),
        competencia="damesano",
        monetarias=("valor",),
        dimensoes=("coenti",),
    )
    memoria = publicar_relatorio_landing(config, falso.landing, falso.reports)
    blocos = LandingFalso(tmp_path / "blocos")
    blocos.gravar(
        "tabela.csv",
        "coenti;damesano;valor\n1;202609;10,5\n1;202608;2\n2;202609;7,5\n2;202601;1\n",
    )
    publicar_relatorio_landing(
        config,
        blocos.landing,
        blocos.reports,
        limite_bytes=1,
        tamanho_bloco=2,
    )
    exato_memoria = _exato(falso.reports / "tabela" / "resumos.csv")
    exato_blocos = _exato(blocos.reports / "tabela" / "resumos.csv")
    nomes = ("quantidade", "media", "desvio_padrao", "minimo", "maximo")
    for nome in nomes:
        chave = ("valor", nome)
        assert exato_memoria[chave] == pytest.approx(exato_blocos[chave])
    assert memoria.suffix == ".pdf"
    assert "amostra" in (blocos.reports / "tabela" / "resumos.csv").read_text()


def test_media_nao_entra_na_soma_mensal(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar("tabela.csv", "id;damesano;NUMPARTIC\n1;202609;10\n1;202608;30\n")
    config = configuracao(
        identificadores=("id",),
        competencia="damesano",
        medias=("NUMPARTIC",),
        dimensoes=("id",),
    )
    publicar_relatorio_landing(config, falso.landing, falso.reports)
    mensal = pd.read_csv(falso.reports / "tabela" / "por_competencia.csv", sep=";")
    assert "NUMPARTIC" not in mensal.columns
    ranking = pd.read_csv(falso.reports / "tabela" / "ranking_1.csv", sep=";")
    assert float(ranking.loc[0, "valor"]) == 10


def test_limite_usa_maximo_e_nao_soma(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar(
        "tabela.csv",
        "empresa;ramo;valor;ano_mes\n1;0112;10;202609\n1;0112;40;202609\n",
    )
    config = configuracao(
        identificadores=("empresa",),
        dimensoes=("ramo",),
        limites=("valor",),
        competencia="ano_mes",
    )
    publicar_relatorio_landing(config, falso.landing, falso.reports)
    ranking = pd.read_csv(falso.reports / "tabela" / "ranking_1.csv", sep=";")
    assert float(ranking.loc[0, "valor"]) == 40
    mensal = pd.read_csv(falso.reports / "tabela" / "por_competencia.csv", sep=";")
    assert "valor" not in mensal.columns


def test_sentinela_fica_fora_da_duracao(tmp_path: Path) -> None:
    quadro = pd.DataFrame(
        {
            "inicio": ["202001", "202001"],
            "fim": ["210001", "202012"],
        }
    )
    config = configuracao(
        coluna_inicio="inicio", coluna_fim="fim", sentinela_fim="210001"
    )
    indicadores, duracao = montar_vigencia(quadro, config, "202609")
    vigentes = indicadores.loc[indicadores["indicador"] == "vigentes", "valor"].iloc[0]
    sentinela = indicadores.loc[
        indicadores["indicador"] == "fim_sentinela", "valor"
    ].iloc[0]
    assert int(vigentes) == 1
    assert int(sentinela) == 1
    meses = duracao.loc[duracao["estatistica"] == "quantidade", "valor"].iloc[0]
    assert int(meses) == 1
    assert "210001" not in duracao.to_csv()


def test_coluna_ausente_cita_arquivo_e_colunas(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar("tabela.csv", "id;nome\n1;A\n")
    config = configuracao(identificadores=("id",), monetarias=("valor",))
    with pytest.raises(ValueError, match="valor") as erro:
        publicar_relatorio_landing(config, falso.landing, falso.reports)
    assert "tabela.csv" in str(erro.value)
    assert "nome" in str(erro.value)


def test_publicacao_grava_png_e_pdf(tmp_path: Path) -> None:
    falso = LandingFalso(tmp_path)
    falso.gravar(
        "tabela.csv",
        "id;damesano;uf;premio\n1;202609;Am;10\n1;202608;SP;4\n2;202609;RJ;6\n",
    )
    config = configuracao(
        identificadores=("id",),
        dimensoes=("uf",),
        monetarias=("premio",),
        competencia="damesano",
        uniformizar=("uf",),
    )
    pdf = publicar_relatorio_landing(config, falso.landing, falso.reports)
    pasta = falso.reports / "tabela"
    assert pdf.exists()
    assert (pasta / "distribuicao.png").exists()
    assert (pasta / "boxplot.png").exists()
    assert (pasta / "serie.png").exists()
    assert (pasta / "tabela.txt").exists()
    assert "Exemplo de grafia" in (pasta / "qualidade.csv").read_text()


def test_scripts_declaram_csv() -> None:
    import eda

    for info in importlib.import_module("pkgutil").iter_modules(eda.__path__):
        if info.name in {"disparar"}:
            continue
        modulo = importlib.import_module(f"eda.{info.name}")
        assert modulo.CONFIGURACAO.arquivo.endswith(".csv")


def test_funcoes_auxiliares(tmp_path: Path) -> None:
    configurar_log()
    log_evento("teste", "ok")
    config = configuracao(
        identificadores=("id",),
        dimensoes=("ramo",),
        monetarias=("premio",),
        quantidades=("qtd",),
        medias=("media",),
        niveis=("estoque",),
        limites=("limite",),
        competencia="damesano",
    )
    assert "premio" in colunas_declaradas(config)
    assert "media" not in colunas_fluxo(config)
    assert "estoque" in colunas_serie(config)
    assert "limite" in colunas_medidas(com_monetarias(config, ("extra",)))
    acumulado = AcumuladoNumerico()
    acumulado.atualizar(pd.Series(["1,5", "2,5"]))
    assert acumulado.quantidade == 2
    assert incluir_amostra([], __import__("numpy").array([1.0]), 0) == 1
    resumo = resumo_acumulado("historico", "premio", acumulado)
    assert "exato" in set(resumo["origem"])
    assert "amostra" in set(resumo["origem"])
    serie = resumos_de_serie("202609", "premio", pd.Series([1.0, 3.0]))
    assert "mediana" in set(serie["estatistica"])
    falso = LandingFalso(tmp_path)
    falso.gravar("ramos.csv", "coramo;noramo\n0112;Ramo\n")
    falso.gravar("tabela.csv", "ramo;valor\n0112;1\n")
    config_juncao = configuracao(
        dimensoes=("ramo",),
        monetarias=("valor",),
        juncao_arquivo="ramos.csv",
        juncao_esquerda="ramo",
        juncao_direita="coramo",
        juncao_rotulo="noramo",
    )
    auxiliar = carregar_auxiliar(falso.landing, config_juncao)
    quadro = aparar_colunas(ler_quadro(falso.landing / "tabela.csv", config_juncao))
    ligado = anexar_rotulo(quadro, config_juncao, auxiliar)
    assert ligado.loc[0, "noramo"] == "Ramo"
    assert corrigir_cp1252("A") == "A"
    assert cabe_em_memoria(falso.landing / "tabela.csv", 1) is False
    blocos = list(iterar_blocos(falso.landing / "tabela.csv", config_juncao, 1))
    assert len(blocos) == 1
    bruto = pd.DataFrame({"uf": [" Am ", "SP"], "premio": ["1,5", "x"]})
    assert contar_maiusculas(bruto, ("uf",)) == 1
    assert coluna_numerica(bruto["premio"]) is False
    assert exemplo_maiuscula(pd.DataFrame({"UF": ["Am", "AM"]}), "UF") == "Am"
    exigir_colunas(pd.DataFrame({"id": ["1"]}), configuracao(identificadores=("id",)))
    ajustado = uniformizar(
        pd.DataFrame({"UF": ["Am"]}), configuracao(uniformizar=("UF",))
    )
    assert ajustado.loc[0, "UF"] == "AM"
    detectado = com_numericas(
        pd.DataFrame({"id": ["1"], "premio": ["1,5"]}),
        configuracao(identificadores=("id",), completar_numericas=True),
    )
    assert detectado.monetarias == ("premio",)
    mensal = somas_mensais(
        pd.DataFrame({"damesano": ["202609"], "premio": [2.0]}),
        configuracao(competencia="damesano", monetarias=("premio",)),
    )
    somado = somar_parciais(mensal, mensal, "damesano")
    assert float(somado.loc[0, "premio"]) == 4
    recorte, referencia = recorte_referencia(
        pd.DataFrame({"damesano": ["202601"], "premio": [1.0]}),
        configuracao(competencia="damesano", monetarias=("premio",)),
    )
    assert referencia == "202601"
    assert len(recorte) == 1


def test_modulos_novos_respeitam_o_tamanho() -> None:
    for caminho in Path("src/utils").glob("*.py"):
        if caminho.name == "eda.py":
            continue
        texto = caminho.read_text()
        assert len(texto.splitlines()) < 500
        arvore = ast.parse(texto)
        for no in arvore.body:
            alvos = no.body if isinstance(no, ast.ClassDef) else [no]
            for item in alvos:
                if isinstance(item, ast.FunctionDef):
                    tamanho = item.end_lineno - item.lineno + 1
                    assert (
                        tamanho <= 20
                    ), f"{caminho.name}:{item.name} tem {tamanho} linhas"


def _exato(caminho: Path) -> dict[tuple[str, str], float]:
    quadro = pd.read_csv(caminho, sep=";")
    historico = quadro.loc[
        (quadro["recorte"] == "historico") & (quadro["origem"] == "exato")
    ]
    return {
        (str(linha.medida), str(linha.estatistica)): float(linha.valor)
        for linha in historico.itertuples(index=False)
    }
