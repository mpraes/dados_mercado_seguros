# Perfil dos relatórios

Retrato das 41 tabelas com EDA em `reports/`, para formular perguntas em cima do que cada arquivo realmente mede. A competência de referência é setembro de 2026 (`202609`). Os números saem de `qualidade.csv` e `resumos.csv` de cada pasta e da configuração em `src/eda/`.

São **63.048.461 linhas** no total. Quatro arquivos concentram o volume: balanço (23,6 mi), movimentação contábil por ramo (13,9 mi), prêmios e sinistros por UF (10,0 mi) e resseguro por conta (7,3 mi). As outras 37 tabelas somam cerca de 8,1 milhões.

## Como ler uma pergunta

Uma linha do CSV não é uma empresa nem um ramo. O grão muda de arquivo para arquivo e está indicado em cada ficha.

Três distinções mudam a conta:

- **Saldo** não se soma entre meses. PL, provisão, fundo e estoque de pessoas já são a posição da competência. Somar meses conta o mesmo estoque de novo. A série mensal desses arquivos soma empresas dentro do mês.
- **Fluxo** soma dentro do mês e ao longo do tempo: prêmio, sinistro, contribuição, resgate, cessão. A soma é dos valores informados. Não é exposição única, e a mesma operação pode aparecer em mais de um recorte.
- **Mediana zero** quase sempre é esparsidade. A maior parte das linhas não tem movimento naquela medida. A média fica longe da mediana por causa da cauda.

Chaves que parecem a mesma coisa e não são:

| Chave | O que é | Onde o nome está |
| --- | --- | --- |
| `coenti`, `COENTI`, `entcodigofip`, `CodigoFIP`, `cod_empresa` | Empresa | `Ses_cias.csv` (771 nomes) e `LISTAEMPRESAS.csv` (233, com CNPJ) |
| `coramo`, `ramos`, `ramcodigo`, `cod_ramo` | Ramo | `Ses_ramos.csv` (161 nomes) |
| `gracodigo` | Grupo de ramos | `ses_gruposramos.csv` (22 nomes) |
| `cogrupo` | Grupo econômico | `Ses_grupos_economicos.csv` (121 grupos, série mensal) |
| `cmpid` | Conta contábil | `Ses_campos.csv` (2.036 contas, 14 quadros) |
| `damesano` | Competência `AAAAMM` | — |
| `UF` | Unidade da federação | 27 UFs nos arquivos geográficos |

`Ses_cias.csv` não serve para grupo econômico: `Nogrupo` está todo nulo e há um único `Cogrupo`. O histórico do grupo está em `Ses_grupos_economicos.csv`.

## Seguros

Perguntas naturais: quem concentra o prêmio direto em set/2026 e em quais ramos; como sinistro e prêmio ganho se relacionam por ramo; qual UF puxa o prêmio; se o teto de retenção de set/2026 destoa da série da mesma empresa e do mesmo ramo.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `seguros` | `Ses_seguros.csv` | 1.818.667 | jan/1995 – set/2026 (381 meses) | Empresa × grupo econômico × ramo × mês |
| `uf2` | `SES_UF2.csv` | 10.040.631 | jan/2003 – set/2026 | Empresa × ramo × UF × grupo de ramos × mês |
| `valores_mov_ramos` | `SES_ValoresMovRamos.csv` | 13.920.940 | jul/2007 – set/2026 | Empresa × mês × conta × ramo × grupo de ramos × quadro × sequência |
| `limite_ret` | `Ses_limite_ret.csv` | 767.059 | ago/2000 – set/2026 | Empresa × ramo × mês |
| `limite_retencao` | `LimiteRetProxVig.csv` | 3.724 | somente set/2026 | Empresa × ramo |
| `rmovram` | `Ses_rmovram.csv` | 810.758 | jun/1999 – dez/2013 | Empresa × ramo × grupo de ramos × mês |

**Seguros por ramo.** Fluxo: prêmio direto, de seguros, retido, ganho e emitido; sinistro direto, retido e ocorrido; despesa comercial; receita e despesa de resseguro. No histórico, prêmio direto tem média de R$ 1,5 mi, mediana zero, máximo R$ 2,51 bi. Há 1,31 mi zeros e 30 mil negativos em prêmio direto. 277 mil linhas ficaram sem nome de ramo na junção com `Ses_ramos.csv`.

**Prêmios e sinistros por UF.** Prêmio direto, retido e retido líquido, sinistro direto, salvados e recuperação. Mediana zero. Cerca de 5,9 mi zeros em prêmio direto e 7,9 mi em sinistro direto. Negativos são comuns e entram como estorno.

**Movimentação contábil por ramo.** Um valor por lançamento. Não é um prêmio pronto: é o razão analítico, e o nome da conta está em `Ses_campos.csv`. Mediana R$ 29 mil, máximo R$ 6,28 bi, 2,50 mi valores negativos.

**Limite de retenção histórico.** Um teto por empresa, ramo e mês. 244 empresas e 150 ramos. Mediana R$ 1,4 mi, média R$ 3,5 mi, máximo R$ 1,02 bi. Somar os ramos de uma empresa não mede capacidade total.

**Limite da próxima vigência.** Foto limpa de set/2026: 141 seguradoras, 128 ramos, sem nulos, duplicatas, negativos ou zeros. Mediana R$ 2,8 mi, média R$ 6,3 mi, máximo R$ 130 mi. A mesma regra de não somar ramos vale aqui. O arquivo não tem cabeçalho; os nomes das colunas vêm da configuração.

**Movimentação antiga.** A série para em dezembro de 2013. Várias colunas têm centenas de milhares de nulos. Não descreve o mercado atual.

## Provisões

Perguntas naturais: estoque de PPNG e de IBNR por ramo em set/2026; quais empresas carregam provisão de benefícios; se o estoque acompanha o prêmio.

Tudo nesta família é **saldo**. Somar competências conta o mesmo estoque de novo.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `prov` | `Ses_prov.csv` | 58.381 | dez/1996 – set/2026 | Empresa × mês |
| `provramos` | `ses_provramos.csv` | 1.089.953 | jan/2009 – set/2026 | Empresa × ramo × mês |
| `prov_segprev` | `SES_prov_segprev.csv` | 8.282 | jan/2003 – set/2026 | Empresa × mês |
| `seg_prov_det` | `Ses_seg_prov_det.csv` | 34.738 | jan/2003 – set/2026 | Empresa × mês |

**Provisões.** Um saldo por empresa. 376 empresas. Mediana R$ 92 mi, média R$ 3,70 bi, máximo R$ 514 bi. 3.811 zeros e 5 duplicatas.

**Provisões por ramo.** PPNG, PPNG retro, PPNG RVNE, PIP, PSL, IBNR, IBNER, PDA, PCP, outras, benefícios a conceder e concedidos, recuperações de sinistro. 212 empresas e 152 ramos. A mediana da maior parte das contas é zero. PPNG tem 800 mil zeros em 1,09 mi linhas. PPNG mediano zero, médio R$ 11,8 mi, máximo R$ 8,64 bi.

**Provisões de seguros e previdência.** 67 empresas. Mediana R$ 356 mi, média R$ 5,22 bi, máximo R$ 99,7 bi. Cinco negativos.

**Provisões detalhadas.** 237 empresas. Prêmio não ganho, insuficiência de prêmio e de contribuição, benefícios a conceder e concedidos, outras provisões, matemático, oscilação de riscos, riscos não expirados, sinistros a liquidar, IBNR, excedente financeiro e total da empresa. Prêmio não ganho tem mediana R$ 28,4 mi e máximo R$ 14,4 bi. Insuficiência de prêmio e benefício a conceder são quase sempre zero.

## Solvência

Perguntas naturais: quem tem o maior PL ajustado em set/2026 e qual a folga contra o CMR; quais contas do balanço explicam esse PL; se a margem de solvência ainda está preenchida.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `balanco` | `SES_Balanco.csv` | 23.564.818 | dez/1996 – set/2026 | Empresa × mês × conta × quadro × sequência |
| `pl_margem` | `Ses_pl_margem.csv` | 58.193 | mai/1999 – set/2026 | Empresa × mês |

**Balanço.** Maior arquivo do acervo. Um valor contábil por lançamento. 16,97 mi zeros e 1,46 mi negativos. 306 mil linhas sem nome de conta (`nuitem` / `noitem`). O máximo de R$ 7,80 tri é lançamento, não tamanho de mercado. Mediana zero, média R$ 104 mi.

**Patrimônio líquido e margem.** Saldo. 400 empresas no histórico e 209 em set/2026. Colunas: `pl`, `plajustado`, `margem`, `AjustesContabeis`, `AjustesEconomicos`, `NovoPla`, `CMR`.

No histórico, PL mediano R$ 39,5 mi (máximo R$ 23,8 bi) e PL ajustado mediano R$ 33,9 mi (máximo R$ 8,49 bi). A margem tem mediana zero em 56.120 das 58.193 linhas.

Em set/2026 a margem está **inteiramente zerada**. O campo não responde solvência na competência recente. No mesmo mês, PL mediano R$ 118 mi, PL ajustado mediano R$ 106 mi, CMR mediano R$ 40 mi (máximo R$ 4,61 bi). Ajustes contábeis são em geral negativos (mediana −R$ 4,0 mi no mês).

## Previdência

Perguntas naturais: se o estoque de fundos é maior em VGBL ou em PGBL e quem lidera; se a contribuição por UF acompanha o resgate; se a portabilidade está concentrada em poucos tipos de plano; quantos participantes entram e saem por tipo.

Fundos são saldo. Contribuição, benefício, resgate e transferência são fluxo. Estoque de participantes é saldo; inclusão, exclusão e cancelamento são fluxo.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `prev_uf` | `ses_prev_uf.csv` | 288.450 | jan/2001 – set/2026 | Empresa × UF × mês |
| `prev_cap_uf` | `ses_prev_cap_uf.csv` | 409.443 | jan/2001 – set/2026 | Empresa × UF × mês |
| `pgbl_uf` | `ses_pgbl_uf.csv` | 130.165 | jan/2001 – set/2026 | Empresa × UF × mês |
| `pgbl_contrib` | `ses_pgbl_contrib.csv` | 133.073 | jan/2001 – set/2026 | Empresa × UF × mês |
| `pgbl_fundos` | `ses_pgbl_fundos.csv` | 7.164 | jan/2001 – set/2026 | Empresa × mês |
| `vgbl_fundos` | `Ses_vgbl_fundos.csv` | 6.230 | mar/2002 – set/2026 | Empresa × mês |
| `pgbl_resgates` | `ses_pgbl_resgates.csv` | 18.237 | jan/2004 – set/2026 | Empresa × mês |
| `vgbl_resgates` | `Ses_vgbl_resgates.csv` | 19.931 | jan/2004 – set/2026 | Empresa × mês |
| `prev_trad_resgates` | `ses_prev_trad_resgates.csv` | 20.382 | jan/2004 – set/2026 | Empresa × mês |
| `contrib_benef` | `Ses_Contrib_Benef.csv` | 28.349 | jun/1999 – set/2026 | Empresa × tipo de produto × mês |
| `quantprev_part` | `ses_quantprev_part.csv` | 186.048 | jun/1999 – set/2026 | Empresa × tipo × mês |
| `quantprev_benef` | `ses_quantprev_benef.csv` | 98.793 | jun/1999 – set/2026 | Empresa × tipo × mês |
| `transferencias_externas` | `ses_transferenciasexternas.csv` | 17.915 | mar/2008 – set/2026 | Empresa × tipo de transferência × tipo de plano × mês |

**Previdência por UF.** 129 empresas, 27 UFs. Contribuição, benefício pago, resgate pago e quantidades de participantes, beneficiários e resgates. A linha mistura reais e contagem de pessoas. Contribuição mediana R$ 8 mil, máxima R$ 620 mi. Benefício e resgate têm mediana zero.

**Previdência de capitalização por UF.** 163 empresas, 27 UFs. Um valor. Mediana R$ 31 mil, máximo R$ 728 mi. 48,7 mil zeros.

**PGBL por UF.** 99 empresas, 27 UFs. Contribuição e resgate são utilizáveis (contribuição mediana R$ 78 mil). Benefício pago e número de beneficiários estão **100% nulos**.

**Contribuição PGBL por UF.** 99 empresas. Quase o mesmo recorte da contribuição em `pgbl_uf`. Mediana R$ 72 mil, máximo R$ 618 mi.

**Fundos PGBL.** Saldo. 55 empresas. Mediana R$ 430 mi, máximo R$ 87,2 bi. 68 zeros.

**Fundos VGBL.** Saldo. 40 empresas. Mediana R$ 618 mi, máximo R$ 445 bi. Outra ordem de grandeza em relação ao PGBL.

**Resgates PGBL.** 42 empresas. Total, parcial e programado. O programado é **inteiramente zero**. 6.896 duplicatas. Mediana dos outros resgates também é zero.

**Resgates VGBL.** 37 empresas. 8.351 duplicatas. Programado quase zero (máximo R$ 1,2 mi). Total e parcial têm mediana zero e cauda alta, com máximos acima de R$ 2 bi.

**Resgates tradicionais.** 69 empresas. Total e parcial. 8.641 duplicatas. Mediana zero. Máximo do resgate total R$ 299 mi.

**Contribuições e benefícios.** 124 empresas, 3 tipos de produto. Contribuição mediana R$ 1,4 mi, máxima R$ 6,28 bi. Benefício mediano R$ 46 mil.

**Participantes.** 122 empresas, 6 tipos. Estoque, inclusões, exclusões e cancelados. 71.522 duplicatas. Mediana de estoque zero. Contagem de pessoas.

**Beneficiários.** 118 empresas, 6 tipos. Estoque, inclusões e exclusões. 21.945 duplicatas. Mediana de estoque zero.

**Transferências externas.** Portabilidade. 37 empresas, 4 tipos de transferência, 9 tipos de plano. Valor mediano R$ 6,6 mi, máximo R$ 2,76 bi. A quantidade tem máximo na casa dos bilhões e pede conferência antes de ser usada como contagem.

## Capitalização

Perguntas naturais: quais empresas e UFs concentram o prêmio; se a receita por modalidade cobre resgate e sorteio; se o estoque de títulos sobrevive depois de tirar as duplicatas.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `cap_uf` | `ses_cap_uf.csv` | 104.039 | jan/2001 – set/2026 | Empresa × UF × mês |
| `dados_cap` | `Ses_Dados_Cap.csv` | 8.397 | jan/2014 – set/2026 | Empresa × modalidade × mês |
| `quantcap` | `ses_quantcap.csv` | 79.954 | jan/2001 – set/2026 | Empresa × mês |

**Capitalização por UF.** 34 empresas, 27 UFs. Prêmio, resgate pago, sorteio pago e quantidades de participantes, resgatantes e sorteios. Prêmio mediano R$ 481 mil, máximo R$ 294 mi. A linha mistura reais e contagens. Participantes e resgatantes têm máximos na casa dos bilhões.

**Por modalidade.** Série mais curta, a partir de 2014. 21 empresas, 8 códigos de modalidade. Receita, valor resgatado e sorteios pagos. Receita mediana R$ 1,5 mi, máxima R$ 830 mi. 307 linhas sem nome de modalidade.

**Quantidades.** 32 empresas. Estoque de títulos, cancelados e resgatados. **66.454 duplicatas** em 79.954 linhas. Não contar títulos em cima do bruto.

## Resseguro

Perguntas naturais: em quais grupos de ramos a cessão recebida é material; se a recuperação acompanha a cessão; quais contas do razão têm valor fora da massa de zeros.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `cessoes_recebidas` | `Ses_Cessoes_Recebidas.csv` | 230.854 | jan/2015 – set/2026 | Empresa × tipo de cessão × grupo de ramos × mês |
| `valores_resmov_grupos` | `ses_valoresresmovgrupos.csv` | 7.335.313 | dez/2008 – set/2026 | Empresa × mês × conta × grupo de ramos |

**Cessões recebidas.** Fluxo. 364 empresas, 2 tipos de cessão, 23 grupos de ramos. Cessão, recuperação, comissão e corretagem. Medianas zero. Cessão máxima R$ 1,37 bi. 42,6 mil negativos na recuperação.

**Resseguro movimentado por grupo.** Razão, um valor por lançamento. 5,42 mi zeros. 110 mil linhas sem nome de conta. Mediana zero, máximo R$ 3,82 bi.

Parte do resseguro também aparece como colunas de fluxo em `Ses_seguros.csv` (`despesa_resseguros`, `receita_resseguro`). São recortes diferentes, não a mesma conta pronta para somar.

## Cadastro

Perguntas naturais: a qual grupo econômico a empresa pertence em cada mês; quem são os acionistas se o percentual for deixado de lado; onde a empresa tem dependência; quais cargos se repetem.

| Pasta | Arquivo | Linhas | Período | Grão |
| --- | --- | ---: | --- | --- |
| `cias` | `Ses_cias.csv` | 771 | sem mês | Uma empresa |
| `lista_empresas` | `LISTAEMPRESAS.csv` | 233 | sem mês | Uma entidade, com CNPJ |
| `ramos` | `Ses_ramos.csv` | 161 | sem mês | Um ramo |
| `grupos_ramos` | `ses_gruposramos.csv` | 22 | sem mês | Um grupo de ramos |
| `grupos_economicos` | `Ses_grupos_economicos.csv` | 66.971 | mai/1999 – set/2026 | Empresa × mês |
| `part_acion` | `Ses_part_acion.csv` | 214.954 | mai/1999 – set/2026 | Empresa × acionista × mês |
| `administradores` | `Ses_Administradores.csv` | 630.968 | jan/2003 – set/2026 | Empresa × pessoa × cargo × mês |
| `contatos` | `ses_contatos.csv` | 829.403 | nov/2003 – set/2026 | Empresa × pessoa × cargo × mês |
| `dependencias` | `Ses_dependencias.csv` | 4.060 | sem mês | Um endereço |
| `campos` | `Ses_campos.csv` | 2.036 | vigência da conta | Uma conta em um quadro |
| `diversos` | `Ses_diversos.csv` | 1 | sem série | Uma linha |

**Companhias.** 771 códigos e nomes. Grupo econômico neste arquivo não serve.

**Lista de empresas.** 233 entidades com código FIP e CNPJ. Um CNPJ nulo. Recorte menor que o de companhias.

**Ramos.** 161 códigos e nomes. Sem nulos nem duplicatas.

**Grupos de ramos.** 22 códigos e nomes. Sem nulos nem duplicatas.

**Grupos econômicos.** 462 empresas e 121 grupos. É a série do vínculo empresa–grupo. Duas duplicatas e seis grupos nulos.

**Participação acionária.** 418 empresas e 4.042 acionistas. Ações, total de ações e percentual. O percentual tem valores impossíveis (máximo na casa dos bilhões). Usar ações e total. 458 duplicatas e 1.198 percentuais nulos.

**Administradores.** 428 empresas, 6.096 pessoas, 332 cargos. **154.815 duplicatas integrais.** Deduplicar antes de contar pessoa ou cargo.

**Contatos.** Mesma estrutura de administradores. Duplicata residual (2 no recorte). 117 nomes nulos.

**Dependências.** 184 empresas, 28 UFs, 7 tipos, 7 países. Endereço, cidade, bairro e CEP. Sem competência: presença geográfica, não série.

**Campos contábeis.** Dicionário das contas do balanço e das movimentações. 14 quadros, com início e fim de vigência. O campo `mercado` está todo nulo. A classificação vigente/encerrado usa set/2026 como referência. Nenhuma tabela de valores é juntada a este cadastro na EDA.

**Diversos.** Uma linha (`descricao`, `valor`). Não há o que analisar.

## O que pedir com cuidado

Antes de uma contagem ou de um ranking, estes arquivos mudam a resposta:

- `rmovram` termina em dezembro de 2013.
- `margem` em `pl_margem` está zerada em set/2026.
- `pgbl_uf` não tem benefício pago nem número de beneficiários.
- Resgate programado de PGBL é zero em todas as linhas.
- `quantcap`, `quantprev_part`, `quantprev_benef`, `administradores` e os três arquivos de resgate têm duplicata em massa.
- Percentual em `part_acion` não é utilizável.
- `cias` não traz grupo econômico.
- `diversos` tem uma linha.
- Máximos de algumas quantidades (títulos, participantes e resgatantes de capitalização, quantidade de portabilidade) caem na casa dos bilhões e não devem ser lidos como contagem confiável sem conferência.

## Onde está o detalhe

Cada pasta em `reports/<tema>/` guarda a amostra (`amostra.csv`), a qualidade, os resumos numéricos, a série por competência e o PDF. Este perfil só fixa o grão, o período, a ordem de grandeza e o que não dá para perguntar.
