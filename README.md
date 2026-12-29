# Data Analytics — Relatório de Vendas e Lucros

Projeto da formação **Power BI Analyst** da [DIO](https://www.dio.me/), desenvolvido por **Rodrigo Andrade** ([github.com/R82andrade](https://github.com/R82andrade)).

Relatório de três páginas sobre a amostra **Financial Sample**, atualizado com foco em **experiência do usuário** e **análise estatística (Data Analytics)**: em vez de apenas somar vendas e lucros, o relatório mostra como o lucro se distribui entre os registros, onde estão os outliers, como o desconto se relaciona com a margem e como a tendência mensal se comporta quando suavizada por média móvel.

## Contexto e objetivo

O ponto de partida foi o **relatório criativo** construído nas aulas (arquivo `.pbix` com três páginas — *Sales*, *Profit* e *Report* — sobre a tabela `financials`). O desafio pede modificar esse relatório focando na experiência do usuário, levando em consideração:

- **posicionamento** dos visuais na página;
- **contraste** entre fundo, cartões e dados;
- **proporção áurea** na divisão do espaço (visual principal com cerca de 62% da largura);
- **segmentação dos dados** (recorte por segmento, com cor própria para cada um);
- **botões e menus de navegação** em cada página, com a página atual destacada (focalizar/selecionar);
- **gráfico de área modificado** e **matriz de descrição de vendas**;
- segunda e terceira páginas tratadas com o mesmo cuidado visual da primeira.

Sobre essa base de UX, esta versão acrescenta a camada de Data Analytics: histograma, dispersão com correlação de Pearson, boxplot com outliers pelo critério IQR, comparação média × mediana e média móvel de 3 meses — tudo calculado dos 700 registros, sem número inventado.

## Base de dados

[`dados/Financial Sample.xlsx`](dados/Financial%20Sample.xlsx) — amostra do curso com **700 registros** de **setembro/2013 a dezembro/2014**, 5 segmentos (Government, Small Business, Enterprise, Midmarket, Channel Partners), 5 países e 6 produtos. Cada registro traz segmento, país, produto, faixa de desconto, unidades, preços, vendas brutas, descontos, vendas líquidas, custo (COGS), lucro e data.

Variáveis derivadas usadas na análise:

- **margem do registro** = `Profit ÷ Sales`;
- **desconto percentual** = `Discounts ÷ Gross Sales`;
- **margem ponderada** de um grupo = soma do lucro ÷ soma das vendas do grupo (diferente da média das margens individuais).

## Métodos estatísticos

- **Tendência central e dispersão:** média, mediana, desvio-padrão e quartis (Q1/Q3) do lucro por registro, no total e por segmento.
- **Distribuição:** histograma do lucro por registro (classes de US$ 10 mil) com linhas de média e mediana e coeficiente de assimetria.
- **Outliers:** critério do intervalo interquartil — fora de `[Q1 − 1,5·IQR, Q3 + 1,5·IQR]` — aplicado ao conjunto todo e dentro de cada segmento (boxplot).
- **Correlação de Pearson:** desconto percentual × margem do registro (geral e dentro de cada segmento), vendas × lucro por registro e vendas × lucro mensais.
- **Tendência temporal:** agregação mensal de vendas e lucro com **média móvel de 3 meses** para separar tendência de oscilação mês a mês.
- **Concentração:** participação dos 10% maiores registros no lucro total e do segmento Government no lucro positivo.

## Principais descobertas

Números calculados diretamente da base (700 registros, set/2013 a dez/2014):

- **Vendas de US$ 118,7 milhões, lucro de US$ 16,9 milhões e margem de 14,2%.** Mas o registro típico lucra bem menos que a média sugere: **média de US$ 24,1 mil** por registro contra **mediana de US$ 9,2 mil**, com desvio-padrão de US$ 42,8 mil, Q1 de US$ 2,8 mil e Q3 de US$ 22,7 mil. A distribuição é fortemente assimétrica à direita (**assimetria 2,71**): os **10% maiores registros concentram 54,9% de todo o lucro** e 52 registros passam de US$ 100 mil de lucro.
- **Government sustenta o resultado:** US$ 52,5 mi em vendas e **US$ 11,39 mi de lucro — 65,0% de todo o lucro positivo**. Dentro do segmento, a média por registro (US$ 38,0 mil) é o triplo da mediana (US$ 12,4 mil) e há **39 outliers altos**: poucos registros gigantes puxam o total.
- **Enterprise é o problema estrutural, não um acidente:** vende US$ 19,6 mi e fecha com **prejuízo de US$ 0,61 mi** (margem de −3,1%). Média (−US$ 6,1 mil) e mediana (−US$ 2,8 mil) por registro são negativas e **58 dos seus 100 registros têm lucro negativo** — são todos os registros negativos da base (além de 5 com lucro zero, também do Enterprise).
- **Channel Partners é pequeno, estável e o mais rentável:** US$ 1,8 mi em vendas, US$ 1,32 mi de lucro e **margem de 73,1%**, com média ≈ mediana (US$ 13,2 mil) e nenhum outlier. Midmarket segue o mesmo perfil estável (margem de 27,7%, sem outliers). Small Business tem a maior média por registro (US$ 41,4 mil), mas margem de apenas 9,8% sobre US$ 42,4 mi em vendas.
- **Desconto corrói a margem — e a correlação geral esconde isso.** No conjunto todo, desconto × margem tem Pearson fraco (**r = −0,13**), porque os segmentos têm margens-base muito diferentes e se misturam no gráfico. Dentro de cada segmento, a relação é quase perfeita (**r ≈ −1,00** em Channel Partners, Enterprise, Midmarket e Small Business; **r = −0,23** em Government). Na margem ponderada por faixa: **sem desconto 21,9%**, Low 17,9%, Medium 14,4% e **High apenas 9,1%**. É a leitura clássica de efeito de composição (paradoxo de Simpson): segmentar antes de concluir.
- **Vender mais acompanha lucrar mais — exceto no Enterprise.** Vendas × lucro por registro: **r = 0,81** no geral, mas **r = −0,18** dentro do Enterprise, onde volume não se converte em lucro.
- **Tendência mensal:** média de US$ 7,4 mi e mediana de US$ 6,8 mi em vendas por mês; picos em **out/2014 (US$ 12,4 mi em vendas)** e **dez/2014 (US$ 12,0 mi em vendas e o maior lucro mensal, US$ 2,03 mi)**. Vendas e lucro mensais andam juntos (**r = 0,93**) e a média móvel de 3 meses mostra a tendência subindo no fim de 2014 sem o ruído dos meses isolados. Atenção: 2013 só tem setembro a dezembro na base, então comparação anual direta não é válida.

Resumo estatístico por segmento (valores por registro em US$ mil):

| Segmento | Registros | Vendas (US$ mi) | Lucro (US$ mi) | Margem | Média | Mediana | Desvio | Outliers (IQR) | Negativos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Government | 300 | 52,5 | 11,39 | 21,7% | 38,0 | 12,4 | 56,1 | 39 | 0 |
| Small Business | 100 | 42,4 | 4,14 | 9,8% | 41,4 | 36,6 | 31,0 | 1 | 0 |
| Enterprise | 100 | 19,6 | −0,61 | −3,1% | −6,1 | −2,8 | 11,9 | 2 | 58 |
| Midmarket | 100 | 2,4 | 0,66 | 27,7% | 6,6 | 6,7 | 3,6 | 0 | 0 |
| Channel Partners | 100 | 1,8 | 1,32 | 73,1% | 13,2 | 13,2 | 6,7 | 0 | 0 |
| **Total** | **700** | **118,7** | **16,89** | **14,2%** | **24,1** | **9,2** | **42,8** | **103** | **58** |

Observação: os 103 outliers do total são calculados sobre a distribuição conjunta dos 700 registros; dentro de cada segmento são 42 no total (39 + 1 + 2). Os dois números respondem perguntas diferentes — “extremo para a empresa” versus “extremo para o próprio segmento”.

## O relatório (3 páginas)

Padrão visual mantido nas três páginas: fundo claro, azul-petróleo e dourado, letra grande, cartões de KPI no topo, menu de navegação com a página atual destacada em azul-marinho, visual principal ocupando cerca de 62% da largura (proporção áurea) e rodapé com fonte e numeração.

### Página 1 — Distribuição do lucro e desconto × margem

![Distribuição do lucro e desconto](imagens/01_distribuicao_e_desconto.png)

Histograma do lucro por registro com média e mediana marcadas — a distância entre as duas linhas é a história da página —, dispersão desconto × margem colorida por segmento com a reta de tendência geral e barras da margem ponderada por faixa de desconto. Leitura: o lucro é concentrado em poucos registros e desconto maior significa margem menor, embora a correlação geral (r = −0,13) esconda o efeito que aparece dentro de cada segmento (r ≈ −1,00).

### Página 2 — Segmentos: média, mediana e outliers

![Segmentos e outliers](imagens/02_segmentos_e_outliers.png)

Boxplot do lucro por registro em cada segmento (outliers como pontos), barras média × mediana e painel de leitura estatística. Leitura: Government depende de outliers altos, Enterprise perde no registro típico (mediana negativa) e Channel Partners/Midmarket são estáveis, sem outliers.

### Página 3 — Tendência mensal e matriz de descrição de vendas

![Tendência e matriz](imagens/03_tendencia_e_matriz.png)

Gráfico de área modificado (vendas mensais com média móvel de 3 meses), lucro mensal com a mesma suavização e a matriz de descrição de vendas com as estatísticas por segmento. Leitura: picos de out/2014 e dez/2014, tendência de alta no fim do período e, na matriz, o contraste entre o tamanho do Government e a rentabilidade do Channel Partners.

## Estrutura do repositório

```
.
├── README.md                  # este arquivo
├── analise_estatistica.py     # estatísticas reproduzíveis + geração das 3 páginas
├── dados/
│   ├── Financial Sample.xlsx  # amostra de vendas do curso (700 registros)
│   └── resumo_segmentos.csv   # estatísticas por segmento geradas pelo script
└── imagens/
    ├── 01_distribuicao_e_desconto.png
    ├── 02_segmentos_e_outliers.png
    └── 03_tendencia_e_matriz.png
```

## Como reproduzir

**Conferir os números e regenerar as páginas**

```bash
pip install pandas matplotlib numpy openpyxl
python3 analise_estatistica.py
```

O script recalcula média, mediana, desvio-padrão, quartis, assimetria, outliers por IQR, correlações de Pearson e médias móveis, imprime o resumo no terminal, grava `dados/resumo_segmentos.csv` e regenera as três imagens em 1792×1008.

**Montar no Power BI Desktop**

1. Abra o relatório criativo (`.pbix`) do curso ou importe `dados/Financial Sample.xlsx` (tabela `financials`).
2. Crie as colunas calculadas `Margem Registro = DIVIDE(financials[Profit], financials[Sales])` e `Desconto % = DIVIDE(financials[Discounts], financials[Gross Sales])`.
3. Crie as medidas `Vendas = SUM(financials[Sales])`, `Lucro = SUM(financials[Profit])`, `Margem = DIVIDE([Lucro], [Vendas])`, `Média Lucro = AVERAGE(financials[Profit])`, `Mediana Lucro = MEDIAN(financials[Profit])` e `Desvio Lucro = STDEV.S(financials[Profit])`.
4. Monte as três páginas seguindo as imagens: cartões de KPI, histograma (visual de distribuição/bucket do lucro), dispersão desconto × margem com legenda por segmento, boxplot por segmento, gráfico de área mensal com linha de média móvel (3 meses) e matriz por segmento com as medidas acima.
5. Insira em cada página o menu de navegação (botões de ação para as três páginas), destacando o botão da página atual com preenchimento azul-marinho e texto branco — os demais em branco com texto cinza — e replique o mesmo posicionamento, contraste e proporção nas três páginas.

## Descrição pronta para o formulário da DIO

> Atualizei o Relatório Criativo de Vendas e Lucros (Financial Sample, 700 registros) com foco em experiência do usuário e Data Analytics. Apliquei posicionamento, contraste, proporção áurea, segmentação por cores, menu de navegação nas 3 páginas com a página atual destacada, gráfico de área modificado e matriz de descrição de vendas. Acrescentei análises estatísticas: histograma do lucro (média US$ 24,1 mil × mediana US$ 9,2 mil), correlação desconto × margem, boxplot com outliers por segmento e média móvel de 3 meses. Destaques: vendas de US$ 118,7 mi, lucro de US$ 16,9 mi (margem de 14,2%), Government com 65% do lucro positivo e Enterprise no prejuízo de US$ 0,61 mi.

## Autor

**Rodrigo Andrade** — desenvolvedor Python júnior em transição para dados e BI.
GitHub: [github.com/R82andrade](https://github.com/R82andrade)
