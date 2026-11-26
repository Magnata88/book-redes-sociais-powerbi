# Book de Redes Sociais em Power BI

Relatório em Power BI que compara o desempenho mensal de publicações em redes sociais (LinkedIn, Facebook, Instagram e YouTube): impressões, interações, engajamento, cliques em links, melhores horários, campanhas e uma recomendação de ação para cada post. Os comentários de análise são gerados automaticamente por medidas DAX.

![Comparativo mensal](docs/prints/01_comparativo_mensal.png)

## Sobre os dados

Todos os dados deste repositório são **fictícios**. Eles são gerados por números aleatórios no script `scripts/gerar_dados_ficticios.py`, com parâmetros inventados, e não representam nenhuma empresa nem pessoa real. O formato imita o de um export de publicações (aba "Export All" com as colunas de status, canal, data e hora, campanha, cliques, impressões, compartilhamentos e interações), então a mesma consulta funciona com qualquer arquivo nesse formato.

## Páginas do relatório

| Página | O que responde |
| --- | --- |
| Comparativo Mensal | Como cada mês se compara aos outros, com melhor mês destacado, variação sobre o mês anterior e oito comentários automáticos |
| Engagement Score | Quais posts engajaram mais, sem distorção de posts com poucas impressões |
| Horários, Canais e Campanhas | Em que horário, canal e campanha o mês rendeu mais |
| Performance dos Conteúdos | O que fazer com cada post: escalar, patrocinar, manter, revisar ou descontinuar |
| Glossário e Critérios | Definições das métricas e limitações dos dados |

![Engagement Score](docs/prints/02_engagement_score.png)
![Horários, Canais e Campanhas](docs/prints/03_horarios_canais_campanhas.png)
![Performance dos Conteúdos](docs/prints/04_performance_conteudos.png)

## O que o projeto demonstra

- **Modelagem:** tabela fato de posts, tabela de calendário marcada como tabela de datas, tabela de campanhas e tabelas de resumo para os comentários.
- **Power Query (M):** parâmetros de caminho, seleção de colunas, filtros de status e período, tipagem e colunas de apoio (hora, período do dia, mês).
- **DAX:** taxas (Eng. % e CTR), variação sobre o mês anterior, rankings com RANKX, formatação condicional por medida, classificação por zona neutra (média ± 0,5 desvio padrão do histórico de cada canal) e comentários dinâmicos em texto.
- **Tema em JSON** com paleta validada para daltonismo e contraste.
- **Projeto em formato PBIP**, que guarda o relatório como arquivos de texto e permite versionar no Git.

## Regras de negócio

- O mês de cada post vem da data de publicação, e só entram posts com impressões maiores que zero.
- Eng. % é interações divididas por impressões. CTR é cliques em links divididos por impressões. O benchmark de referência para B2B é de 0,3% a 0,5%.
- O Engagement Score e a classificação de ação usam só posts com 50 impressões ou mais.
- Campanhas do tipo Evento/Institucional ficam só para registro e não entram no benchmark.
- O Instagram não informa cliques em links, então o CTR dele não é comparável.

## Como abrir

1. Instale o Power BI Desktop (Windows).
2. Baixe ou clone este repositório.
3. Abra `powerbi/book_redes_sociais.pbip`.
4. Em *Transformar dados > Gerenciar parâmetros*, ajuste `CaminhoArquivo` e `CaminhoTipos` para o caminho local dos arquivos da pasta `data`.
5. Clique em **Atualizar**.

## Estrutura de pastas

```
book-redes-sociais-powerbi/
├── data/            dados fictícios (posts e tipos de campanha)
├── scripts/         gerador de dados e scripts de conferência
├── theme/           tema do Power BI (JSON)
├── powerbi/         projeto do Power BI (PBIP)
└── docs/prints/     imagens das páginas
```

## Conferência dos números

Os scripts abaixo recalculam em Python os indicadores do relatório para comparar com o Power BI. Eles precisam de Python 3 com `pandas` e `openpyxl` (`pip install pandas openpyxl`).

```
python scripts/gerar_dados_ficticios.py
python scripts/validar_kpis.py data/dados_ficticios_posts.xlsx
python scripts/validar_acao.py data/dados_ficticios_posts.xlsx data/dados_ficticios_campanhas.xlsx
python scripts/validar_comentarios.py data/dados_ficticios_posts.xlsx
```

## Limitações

- Os dados são fictícios e servem apenas para demonstrar o método.
- Um post isolado pode ter mais cliques do que impressões em exports reais, o que gera CTR acima de 100%.
- Plataformas podem atualizar dados históricos de forma retroativa, então exports feitos em datas diferentes podem divergir para o mesmo mês.

## Autor

Ewerton Custodio — [LinkedIn]
(https://www.linkedin.com/in/ewertoncustodio-/)
