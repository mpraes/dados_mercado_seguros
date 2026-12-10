# Requisito de Projeto — Previsão de Prêmio Direto no Mercado Segurador

**Projeto:** ML-001 — Previsão de Prêmio Direto  
**Tipo:** Machine Learning supervisionado — Regressão  
**Dataset principal:** `Ses_seguros.csv`  
**Horizonte de previsão:** 1 mês à frente  
**Granularidade:** Empresa × Grupo Econômico × Ramo × Mês

---

## 1. Contexto

Desenvolver um modelo de Machine Learning capaz de prever o valor do prêmio direto do mercado segurador brasileiro para a competência seguinte, considerando o histórico de cada combinação de empresa, grupo econômico e ramo de seguro.

O dataset `Ses_seguros.csv` contém aproximadamente 1,8 milhão de registros, com histórico de janeiro de 1995 a setembro de 2026, totalizando 381 competências mensais.

A base apresenta características que precisam ser consideradas:
- Grande quantidade de registros com prêmio direto igual a zero.
- Existência de valores negativos, que podem representar estornos.
- Diferentes escalas de valores entre empresas e ramos.
- Possíveis períodos sem registros para determinadas combinações.

O modelo deverá aprender padrões históricos sem utilizar informações que não estariam disponíveis na data da previsão.

## 2. Objetivo de negócio

Responder à seguinte pergunta:

**Com base no histórico disponível até determinado mês, qual será o prêmio direto de cada empresa, grupo econômico e ramo no mês seguinte?**

Exemplo:

Considerando os dados disponíveis até setembro de 2026, prever o prêmio direto de outubro de 2026.

A previsão será realizada individualmente para cada combinação de:
- `codigo_empresa`
- `codigo_grupo`
- `codigo_ramo`

## 3. Variável-alvo

Variável dependente:

`premio_direto`

O modelo deverá prever o valor dessa variável para a competência seguinte.

Não transformar automaticamente valores negativos em zero. Investigar sua natureza e preservar os registros válidos.

## 4. Preparação dos dados

Implementar:

1. Leitura e validação do dataset.
2. Conversão de `ano_mes` para data.
3. Ordenação cronológica.
4. Verificação da unicidade da chave:
   - `ano_mes`
   - `codigo_empresa`
   - `codigo_grupo`
   - `codigo_ramo`
5. Identificação de registros duplicados.
6. Investigação de valores nulos.
7. Análise de zeros e negativos em `premio_direto`.
8. Verificação de meses ausentes por combinação de empresa, grupo e ramo.

**Importante:** ausência de registro não deve ser automaticamente interpretada como prêmio igual a zero. Essa regra deverá ser investigada e documentada antes da construção da série temporal.

## 5. Engenharia de atributos

Criar atributos históricos agrupados por empresa, grupo econômico e ramo.

### Defasagens temporais (lags)

- `premio_lag_1`: prêmio do mês anterior.
- `premio_lag_2`: prêmio de dois meses atrás.
- `premio_lag_3`: prêmio de três meses atrás.
- `premio_lag_6`: prêmio de seis meses atrás.
- `premio_lag_12`: prêmio de doze meses atrás.

### Médias móveis

- Média móvel de 3 meses.
- Média móvel de 6 meses.
- Média móvel de 12 meses.

As médias móveis devem utilizar somente competências anteriores à competência prevista.

### Atributos temporais

- Mês do ano.
- Ano.
- Trimestre.
- Indicador de sazonalidade.

### Atributos históricos adicionais

- Quantidade de meses com prêmio positivo.
- Quantidade de meses com prêmio igual a zero.
- Último prêmio positivo registrado.
- Média histórica do prêmio.
- Desvio padrão histórico do prêmio.

Todos os atributos deverão ser calculados sem vazamento de informação futura (*data leakage*).

## 6. Modelos a implementar

Treinar os seguintes modelos:

| Modelo | Finalidade |
|---|---|
| DummyRegressor | Baseline estatístico |
| Persistência (último valor) | Baseline temporal |
| LinearRegression | Referência linear |
| RandomForestRegressor | Relações não lineares |
| HistGradientBoostingRegressor | Modelo de boosting |

Não utilizar redes neurais nesta primeira versão.

## 7. Estratégia de treinamento e validação

Utilizar divisão temporal.

Não utilizar `train_test_split` aleatório.

Estratégia inicial:

- Treinamento: janeiro de 1995 até dezembro de 2022.
- Validação: janeiro de 2023 até dezembro de 2024.
- Teste: janeiro de 2025 até setembro de 2026.

Ajustar essa divisão caso a disponibilidade real de registros ou das variáveis defasadas exija.

A avaliação deverá simular previsões realizadas no passado, utilizando apenas informações disponíveis naquele momento.

Não utilizar valores observados do próprio mês previsto para construir seus atributos.

## 8. Métricas de avaliação

Calcular:

- MAE — erro absoluto médio.
- RMSE — raiz do erro quadrático médio.
- WAPE — erro percentual absoluto ponderado.

O WAPE deverá tratar explicitamente o caso em que a soma dos valores absolutos reais seja zero.

Apresentar também:
- Erro por ramo.
- Erro por empresa.
- Erro por competência.
- Erro em séries com movimento.
- Erro em séries predominantemente zeradas.

Comparar todos os modelos com os baselines.

## 9. Análise dos resultados

Responder:

1. Qual modelo apresenta o menor erro?
2. O modelo supera a previsão baseada no último mês?
3. O modelo consegue capturar padrões sazonais?
4. Quais ramos apresentam maior dificuldade de previsão?
5. Quais empresas apresentam maior erro?
6. O modelo funciona melhor em séries com maior volume de prêmio?
7. Qual é o comportamento do modelo diante de valores negativos e zeros?

Não declarar um modelo vencedor apenas com base em uma métrica agregada.

## 10. Interpretabilidade

Para os modelos baseados em árvores, analisar a importância dos atributos.

Identificar:
- Quais defasagens são mais relevantes.
- Se médias móveis contribuem para a previsão.
- Se o mês do ano apresenta relevância.
- Se o histórico recente é mais informativo que o histórico distante.

Não interpretar importância de atributos como evidência de causalidade.

## 11. Estrutura de saída

Organizar os resultados em:

`outputs/ml_001_previsao_premio/`

Arquivos esperados:

- `metricas_modelos.csv`
- `previsoes_teste.csv`
- `erros_por_ramo.csv`
- `erros_por_empresa.csv`
- `importancia_atributos.csv`
- `comparacao_modelos.png`
- `erros_por_competencia.png`
- `importancia_atributos.png`
- `relatorio_modelo.txt`

Cada previsão deverá conter:
- Empresa.
- Grupo econômico.
- Ramo.
- Competência prevista.
- Prêmio real.
- Prêmio previsto.
- Erro absoluto.
- Erro percentual, quando matematicamente aplicável.
- Modelo utilizado.

## 12. Requisitos técnicos

- Python.
- Pandas.
- NumPy.
- Scikit-learn.
- Matplotlib.
- Seaborn.
- Código modularizado.
- Reprodutibilidade por meio de `random_state`.
- Logs de execução.
- Tratamento de exceções.
- Separação entre preparação, treinamento, avaliação e geração de resultados.

Não alterar o dataset original.

## 13. Critérios de aceite

O projeto será considerado concluído quando:

1. A base for preparada sem perda injustificada de registros.
2. A granularidade dos dados for validada.
3. Os atributos históricos forem construídos sem vazamento temporal.
4. Os modelos forem treinados e avaliados temporalmente.
5. Os resultados forem comparados com baselines.
6. As métricas forem calculadas e exportadas.
7. As previsões de teste forem disponibilizadas em CSV.
8. As limitações e os resultados forem documentados.
9. A execução puder ser reproduzida.

## 14. Fora do escopo

Nesta primeira versão, não implementar:

- Redes neurais.
- Deep Learning.
- Previsão de múltiplos meses à frente.
- Previsão de sinistros.
- Previsão de lucro ou rentabilidade.
- Deploy de API.
- Monitoramento em produção.
- Integração com dados externos.

O foco é construir um pipeline experimental de Machine Learning com avaliação estatística rigorosa.

---

**Resultado esperado:** um modelo de regressão capaz de produzir previsões mensais de prêmio direto por empresa e ramo, acompanhado de métricas que permitam avaliar se o aprendizado de máquina realmente supera métodos simples de previsão.