"""Frases de limite metodológico derivadas da configuração."""

from __future__ import annotations

from utils.configuracao_eda import ConfiguracaoRelatorio


def montar_avisos(
    config: ConfiguracaoRelatorio,
    leitura_blocos: bool,
    percentis_amostra: bool,
) -> tuple[str, ...]:
    """Explica somas, amostra e leitura em blocos.

    Exemplo: montar_avisos(config, True, True) cita a amostra.
    """
    avisos = _avisos_leitura(leitura_blocos, percentis_amostra)
    avisos.extend(_avisos_papel(config))
    return tuple(avisos)


def _avisos_leitura(leitura_blocos: bool, percentis_amostra: bool) -> list[str]:
    avisos: list[str] = []
    if leitura_blocos:
        avisos.append("O histórico foi lido em blocos por causa do tamanho do arquivo.")
    if percentis_amostra:
        avisos.append(
            "Quartis, percentis, assimetria e curtose do histórico vêm de uma amostra. "
            "Soma, média, desvio, mínimo e máximo são exatos."
        )
    return avisos


def _avisos_papel(config: ConfiguracaoRelatorio) -> list[str]:
    avisos: list[str] = []
    if config.medias:
        avisos.append("Colunas de média não foram somadas. O ranking usa a mediana.")
    if config.limites:
        avisos.append("Limites não foram somados entre categorias.")
    if config.sentinela_fim:
        avisos.append(f"O fim {config.sentinela_fim} não entra na duração.")
    return avisos
