"""Publicação de um relatório de CSV do landing."""

from __future__ import annotations

from pathlib import Path

from utils.configuracao_eda import ConfiguracaoRelatorio
from utils.leitura_landing import LIMITE_MEMORIA_BYTES, cabe_em_memoria, exigir_csv
from utils.montar_blocos import tabelas_em_blocos
from utils.montar_memoria import tabelas_em_memoria
from utils.registro_json import log_evento
from utils.saidas_relatorio import gravar_saidas


def publicar_relatorio_landing(
    config: ConfiguracaoRelatorio,
    pasta_landing: Path,
    pasta_reports: Path,
    limite_bytes: int = LIMITE_MEMORIA_BYTES,
    tamanho_bloco: int = 100_000,
) -> Path:
    """Lê a tabela e grava TXT, CSV, PNG e PDF.

    Exemplo: publicar_relatorio_landing(config, Path('landing'), Path('reports')).
    Arquivos acima do limite são lidos em blocos. O caminho devolvido é o PDF.
    """
    caminho = exigir_csv(pasta_landing, config.arquivo)
    log_evento("inicio", f"{config.arquivo} em {caminho}")
    tabelas = _tabelas(config, pasta_landing, caminho, limite_bytes, tamanho_bloco)
    pdf = gravar_saidas(tabelas, pasta_reports / config.pasta)
    log_evento("fim", str(pdf))
    return pdf


def _tabelas(
    config: ConfiguracaoRelatorio,
    pasta_landing: Path,
    caminho: Path,
    limite_bytes: int,
    tamanho_bloco: int,
):
    if cabe_em_memoria(caminho, limite_bytes):
        return tabelas_em_memoria(config, pasta_landing)
    log_evento("leitura", f"blocos de {tamanho_bloco} em {config.arquivo}")
    return tabelas_em_blocos(config, pasta_landing, tamanho_bloco)
