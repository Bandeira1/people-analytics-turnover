# Turnover que dá pra evitar: People Analytics

Análise de turnover, absenteísmo, desempenho e remuneração de uma empresa com 311 funcionários, usando Python (pandas) e Power BI.

![Dashboard](imagens/dashboard.png)

> Base: [Human Resources Data Set v14](https://www.kaggle.com/datasets/rhuebner/human-resources-data-set) (Rich Huebner, Kaggle), com dados fictícios criados para estudo de RH.

## Problema de negócio

A empresa perdeu **1 em cada 3 funcionários** (taxa de turnover de 33,4%). O RH quer saber onde está o problema, o que dá para evitar e onde agir primeiro.

## Perguntas

1. **Turnover:** onde as pessoas mais saem, e por quê?
2. **Absenteísmo:** faltas e atrasos têm relação com desempenho?
3. **Desempenho × tempo de casa:** quem fica mais tempo rende mais?
4. **Remuneração:** o salário acompanha o desempenho?
5. **Retenção:** quando as pessoas saem, e quais contratações duram mais?

## Tratamento dos dados (`main.py`)

- Retirei os espaços sobrando em `Department`, `Position`, `Sex` e `Employee_Name`. Por causa disso, "Data Analyst" aparecia como dois cargos.
- Converti as 4 colunas de data para `datetime`.
- Corrigi datas de nascimento no futuro: anos com 2 dígitos (ex.: 69) viraram 2069 e foram ajustados para 1969.
- Preenchi 8 `ManagerID` vazios: todos eram do gestor Webster Butler (ID 39).
- Agrupei os motivos de saída em **Evitável** (outra vaga, insatisfação, salário, horário), **Não evitável** (aposentadoria, mudança de cidade, volta aos estudos…) e **Demissão** (faltas, desempenho, má conduta).
- Calculei o tempo de casa usando 28/02/2019 (última avaliação registrada na base) como data de referência para quem ainda está ativo.
- Exportei a base tratada (`hr_tratado.csv`) para o Power BI.

## Principais descobertas

### 1. O turnover se concentra na Production, e metade das saídas poderia ser evitada
- A Production tem 67% dos funcionários e **40% de turnover**: 83 das 104 saídas da empresa.
- **51% de todas as saídas são evitáveis.** Os principais motivos foram outra vaga, insatisfação e salário.
- **Na Production, salário, satisfação e engajamento não explicam as saídas.** Quem saiu por motivo evitável tinha praticamente os mesmos números de quem ficou: cerca de $60 mil de salário, satisfação 3,9 e engajamento 4,1.

![Turnover por departamento](graficos/01_turnover_departamento.png)

### O que explica, então: gestor e fonte de recrutamento
- Na Production, a taxa de saída evitável varia **de 10% (Ketsia Liebig) a 43% (Amy Dunn)**. Todos os gestores têm equipes de tamanho parecido (15 a 22 pessoas).
- Quem foi contratado via **Google Search (61%)**, **Diversity Job Fair (55%)** e **CareerBuilder (48%)** sai muito mais do que quem veio por **indicação (16%)** ou pelo **site da empresa (8%)**.

![Saída evitável por gestor](graficos/03_saida_evitavel_gestor.png)
![Turnover por fonte](graficos/04_turnover_fonte.png)

### 2. Absenteísmo: o problema são os atrasos, não as faltas
- A média de faltas fica perto de 10 em todos os departamentos e em todos os níveis de desempenho.
- **Os atrasos separam os grupos.** Quem está em plano de melhoria (PIP) teve 4,3 atrasos nos últimos 30 dias, e quem "precisa melhorar" teve 3,8. Os demais funcionários praticamente não se atrasaram.
- O engajamento acompanha esse padrão: 2,2 no PIP contra 4,5 em quem supera a meta.

![Atrasos x desempenho](graficos/05_atrasos_desempenho.png)

### 3. Desempenho × tempo de casa
- A fatia de quem **supera a meta** sobe com o tempo: **3% entre quem tem até 2 anos** e **26% entre quem tem mais de 8 anos**.

### 4. Remuneração não premia desempenho
- A mediana salarial de quem **supera a meta é $62.910**, praticamente igual à de quem só **atende ($63.025)**.
- A Production tem a menor mediana ($59.472), contra $92.328 em IT/IS.

### 5. Retenção: a turma de 2011
- Quem saiu ficou em média **3,5 anos** na empresa. Os ativos estão há 5,5 anos.
- **A empresa contratou 83 pessoas em 2011, e 71% delas já saíram.** Esse ano concentra a maior parte do turnover histórico.

![Turnover por ano de contratação](graficos/02_turnover_ano_contratacao.png)

## Recomendações

1. **Olhar para a gestão antes do salário.** Entender o que as equipes com menos saídas (Ketsia Liebig, Brannon Miller) fazem diferente e levar isso para as de maior perda (Amy Dunn, Kissy Sullivan), com entrevistas de desligamento por gestor.
2. **Rever os canais de recrutamento.** Investir mais em indicação e no site da empresa, e avaliar o retorno de Google Search e CareerBuilder.
3. **Usar atrasos como alerta precoce.** Quem passa a se atrasar com frequência tende a cair de desempenho e de engajamento.
4. **Ligar a remuneração ao desempenho.** Hoje quem supera a meta ganha o mesmo que quem só atende, o que pode desestimular os melhores.
5. **Investigar o que aconteceu com a contratação em massa de 2011** (onboarding, gestor, cargo) para não repetir o padrão.

## Dashboard (Power BI)

O relatório tem duas páginas:

- **Dashboard:** indicadores principais, turnover por departamento, ano de contratação, fonte de recrutamento e gestor, além de uma tabela de desempenho. Tem filtro por departamento e tooltips com o tamanho de cada grupo. As barras ficam em destaque quando estão acima da média.
- **Conclusões:** as três descobertas principais e as recomendações.

![Conclusões](imagens/conclusoes.png)

O modelo tem 22 medidas DAX organizadas em pastas: Headcount, Turnover, Absenteísmo, Desempenho, Remuneração e Cores. Entre elas estão `Taxa de Turnover`, `% Saídas Evitáveis`, `Tempo Médio até a Saída (anos)`, `Salário Mediano` e as medidas de cor que fazem o destaque automático. Conferi todas contra os números do pandas.

**Como abrir:** abra `powerbi/PeopleAnalytics.pbip` no Power BI Desktop. A consulta lê o `hr_tratado.csv` de um caminho fixo, então ajuste o caminho em *Transformar dados → Configurações da fonte de dados* para onde você clonou o repositório.

## Limitações

- São dados fictícios e de uma só empresa. Os resultados mostram correlação, não causa.
- Alguns grupos são pequenos (ex.: Software Engineering tem 11 pessoas), então as taxas desses grupos devem ser lidas com cautela.

## Ferramentas

Python (pandas, matplotlib) · Power BI (DAX)

## Como rodar

```bash
pip install -r requirements.txt
python main.py        # limpeza, análise e exportação do hr_tratado.csv
python graficos.py    # gera os gráficos da pasta graficos/
```

---
**Victor Bandeira** · [Portfólio](https://bandeira1.github.io/)
