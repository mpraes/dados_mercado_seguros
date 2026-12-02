# Dados do mercado de seguros

Leitura e exploração dos dados abertos do [SES](https://www2.susep.gov.br/menuestatistica/ses/principal.aspx), o Sistema de Estatísticas da SUSEP. O material cobre seguradoras, previdência, capitalização e resseguro: prêmios, sinistros, provisões, balanço, cadastro das entidades e limites de retenção.

O repositório guarda o código da análise. Os CSVs ficam fora do Git, em `storage/landing/`, no formato em que a SUSEP publica: separador `;` e codificação Latin-1.

## Em que pé está

A base já está reunida e a primeira análise está fechada: o **limite de retenção das seguradoras** na competência de setembro de 2026 (`LimiteRetProxVig.csv`). O script cruza cada ramo com o nome oficial em `Ses_ramos.csv`, confere a qualidade do arquivo e grava rankings, um relatório em texto e os gráficos.

O dicionário de campos está em `docs/Documentacao_das_tabelas.rtf`. Os demais temas já têm arquivo na área de entrada; a exploração deles ainda não começou. `src/cleaning/` está reservado para a limpeza compartilhada.

## Limite de retenção — setembro de 2026

Cada linha é o limite que uma seguradora declarou para um ramo. São **3.724 registros**, **141 empresas** e **128 ramos**, todos na competência `202609`. Não há nulos, duplicatas, valores negativos nem zeros. Todo `cod_ramo` encontra correspondência em `Ses_ramos.csv`.

A distribuição é bem assimétrica. A mediana fica em **R$ 2,8 milhões** e a média em **R$ 6,3 milhões**. O percentil 90 chega a R$ 15 milhões, o 99 a R$ 40 milhões, e o maior valor individual é **R$ 130 milhões**. O menor limite do arquivo é R$ 4 mil.

| | |
| --- | ---: |
| Registros | 3.724 |
| Seguradoras | 141 |
| Ramos | 128 |
| Mínimo | R$ 4 mil |
| Mediana | R$ 2,8 milhões |
| Média | R$ 6,3 milhões |
| p90 | R$ 15 milhões |
| p99 | R$ 40 milhões |
| Máximo | R$ 130 milhões |

![Histograma do limite de retenção em setembro de 2026](reports/limite_retencao/limite_retencao_histograma_202609.png)

O ranking de empresas usa o **maior limite que a companhia registrou em um único ramo**. Somar os limites dos ramos de uma empresa não mede a capacidade total de retenção: são tetos distintos, por carteira.

| Seguradora | Ramos | Maior limite em um ramo |
| --- | ---: | ---: |
| Itaú Seguros | 76 | R$ 130 milhões |
| Mapfre Seguros Gerais | 74 | R$ 115 milhões |
| Allianz Seguros | 55 | R$ 100 milhões |
| Porto Seguro Companhia de Seguros Gerais | 87 | R$ 54 milhões |
| Yelum Seguros | 114 | R$ 45 milhões |

![Vinte empresas com os maiores limites registrados em um ramo](reports/limite_retencao/ranking_empresas_maior_limite.png)

Pelo maior valor individual, o topo das categorias é garantia (setor público e privado, ramos 775 e 776, ambos com teto de R$ 130 milhões), crédito interno e coberturas de automóvel. Pela mediana, a foto muda: riscos nucleares e as responsabilidades de transporte de carga ficam na frente, com medianas entre R$ 8 milhões e R$ 9,9 milhões.

![Vinte categorias com maior mediana de limite](reports/limite_retencao/ranking_categorias_maior_mediana.png)

O relatório completo, com os outros rankings e o boxplot, está em [`reports/limite_retencao/`](reports/limite_retencao/).

Há ainda `Ses_limite_ret.csv`, o limite de retenção de todo o mercado supervisionado. Esse arquivo entra numa análise seguinte. O retrato acima é só das seguradoras.

## Como reproduzir

Python 3.12, com as dependências travadas pelo [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python src/eda/limite_retencao_seg.py
```

O script também está marcado com células `# %%`, para rodar trecho a trecho no editor. Ele espera os CSVs em `storage/landing/` e grava texto e figuras em `reports/limite_retencao/`.

`src/utils/eda.py` concentra o que as próximas análises vão reutilizar: leitura no padrão SUSEP, vírgula decimal, rankings, junção que preserva o arquivo principal e o objeto `Relatorio`, que imprime cada seção e salva o `.txt`.

## Mapa do repositório

```text
storage/landing/     CSVs do SES, ignorados pelo Git
src/utils/           leitura, estatística, gráficos e relatório
src/eda/             um script por tema
src/cleaning/        limpeza compartilhada, ainda vazia
reports/             texto e figuras gerados
docs/                documentação oficial das tabelas
```

A área de entrada já tem o recorte usado neste trabalho: seguros (prêmios, sinistros, provisões e UF), previdência (PGBL, VGBL, tradicional, quantidades e portabilidade), capitalização, resseguro, balanço, patrimônio líquido e margem de solvência, além do cadastro — companhias, administradores, contatos, dependências, grupos econômicos, ramos e grupos de ramos.

## Fila

Estes scripts existem em `src/eda/` e ainda estão vazios:

- `administradores.py`
- `balanco.py`
- `campos.py`
- `cap_uf.py`
- `cessoes_recebidas.py`
- `cias.py`
- `contatos.py`
- `contrib_benef.py`
- `dados_cap.py`

A ordem natural é repetir o mesmo roteiro do limite de retenção: qualidade do arquivo, chaves, relacionamento com as tabelas de apoio e um relatório em `reports/`.
