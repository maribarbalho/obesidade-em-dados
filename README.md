# Obesidade em Dados: fatores associados aos níveis de obesidade

Painel em Power BI que analisa como histórico familiar, hábitos alimentares e estilo de vida se distribuem entre sete níveis de obesidade, em 2.111 registros. O foco é separar o que os dados sustentam do que não sustentam. É a versão 2 de um projeto acadêmico (Tech Challenge, Fase 4, Pós Tech em Data Analytics, FIAP), redesenhada de ponta a ponta: modelo semântico, identidade visual, narrativa e validação.

![Capa](docs/img/previa-capa.png)

| Visão geral com tooltip | Fatores combinados |
|---|---|
| ![Visão geral](docs/img/previa-visao-geral-tooltip-recorte.jpg) | ![Fatores combinados](docs/img/previa-fatores-combinados.jpg) |
| **Hábitos alimentares** | **Menu e navegação** |
| ![Hábitos alimentares](docs/img/previa-habitos-seletor.jpg) | ![Menu](docs/img/previa-menu-autora.jpg) |

## O problema

O desafio propõe o papel de analista num hospital que precisa entender a obesidade, uma condição multifatorial, a partir de um questionário sobre hábitos e condição física, para apoiar a equipe médica. A pergunta de negócio é: **quais fatores aparecem associados aos níveis mais altos de obesidade e com que grau de confiança dá para afirmar isso?**

## Objetivos

1. Dar uma visão executiva da base e do perfil dos respondentes.
2. Comparar, fator a fator, a proporção de obesidade entre categorias de resposta.
3. Hierarquizar os fatores pelo quanto separam os grupos.
4. Explicitar limitações (dados sintéticos, classes balanceadas, amostras pequenas) dentro do próprio painel.

## Dados

- **Fonte:** *Estimation of Obesity Levels Based on Eating Habits and Physical Condition* (UCI Machine Learning Repository; Palechor e De la Hoz Manotas, 2019), em versão traduzida.
- **Volume:** 2.111 registros, 17 variáveis, idades de 14 a 61 anos (México, Peru e Colômbia).
- **Natureza:** segundo a documentação, 77% dos registros foram gerados sinteticamente (SMOTE). No arquivo, 75,6% dos registros têm idade ou escala ordinal fracionada, o que é coerente com isso. As classes foram balanceadas.

## Metodologia

1. **Auditoria da V1:** leitura do layout e do modelo (via TOM), recálculo de todos os indicadores e checagem dos insights publicados. Duas afirmações estavam incorretas e foram corrigidas (ver [diagnóstico](docs/01-diagnostico-v1.md)).
2. **Preparação (Power Query):** conversão numérica com cultura explícita, rótulos e ordenação das escalas ordinais, padronização de textos, IMC e faixa etária na origem, flag de registro com valores fracionados.
3. **Modelagem:** esquema com tabela de respondentes, tabela de respostas em formato longo (respondente × fator) e dimensões de fatores e de níveis. Um único conjunto de medidas compara qualquer um dos 12 fatores.
4. **Métrica de comparação:** % em obesidade (Tipos I a III) por categoria vs. linha de base do filtro atual, em pontos percentuais. A **amplitude** de cada fator é a diferença entre a categoria com mais e a com menos obesidade, só com categorias de 30+ respondentes.
5. **Checagens de qualidade:** consistência do rótulo com a classe de IMC da OMS (95,3% dos adultos), registros menores de 18 anos, duplicatas, sinal de geração sintética.
6. **Validação:** regressão numérica V1 × V2 (todos os indicadores preservados são idênticos) e varredura das referências do relatório contra o modelo.

## Estrutura do painel

| Página | Pergunta |
|---|---|
| Capa | Apresentação do projeto, autoria e acesso ao dashboard |
| Visão Geral | Quem são os respondentes e como se distribuem entre os níveis? |
| Hábitos Alimentares | Quais hábitos alimentares aparecem mais entre os respondentes em obesidade? |
| Estilo de Vida | Atividade física, telas, álcool, fumo e transporte: o que acompanha os níveis mais altos de IMC? |
| Fatores Combinados | Os hábitos pesam igual para todos? (histórico × calóricos × atividade física) |
| Insights | O que os dados sustentam, o que não sustentam e o que investigar a seguir? |
| Sobre os Dados | De onde vêm os dados, como foram tratados e o que limita a análise? |
| Perfil do Nível (drill-through) | Como os hábitos de um nível diferem do conjunto? |

## Principais indicadores

Respondentes · IMC médio e mediano · % em obesidade · % com excesso de peso · % com histórico familiar · % de obesidade por categoria e diferença vs. linha de base (p.p.) · amplitude por fator · % que consome calóricos com frequência · % que monitora calorias · % sem atividade física · consistência rótulo × IMC.

O dicionário completo, com as 103 medidas, está em [docs/05-dicionario-de-medidas.md](docs/05-dicionario-de-medidas.md).

## Insights (base completa, sem filtros)

1. **Histórico familiar é o fator que mais separa os grupos:** 55,9% de obesidade com histórico vs 2,1% sem (amplitude de 53,8 p.p.). Só 18% da base não tem histórico.
2. **Alimentação calórica acompanha a obesidade, sobretudo com histórico:** 51,1% entre quem consome com frequência vs 7,8% entre quem não consome. Com histórico familiar, o hábito leva de 11,6% para 59,9%; sem histórico, fica perto de 2% nos dois casos. Histórico + calóricos + nenhuma atividade física: 68,1% (n = 558).
3. **Atividade física tem o gradiente mais coerente:** 53,8% (nenhuma) → 45,9% → 41,1% → 21,0% (alta).
4. **Vários padrões contrariam o senso comum:** lanchar "frequentemente" (3,3%) e fazer 4 ou mais refeições (6,0%) aparecem com menos obesidade; beber mais de 2 L de água (57,6%) e comer vegetais sempre (54,2%), com mais. Hipóteses: causalidade reversa ou efeito da geração sintética.
5. **O gênero muda o tipo, não a proporção:** 46% de mulheres e de homens em obesidade, mas o Tipo II é 99,3% masculino e o Tipo III, 99,7% feminino, todo entre 18 e 26 anos e 100% com "vegetais sempre". É uma homogeneidade típica de dado sintético, que não deve ser generalizada.

Esses resultados descrevem **associações nesta amostra**. Não indicam causa nem estimam prevalência.

## Diferenciais técnicos

- **PBIP com TMDL e PBIR:** modelo e relatório em texto, versionáveis em Git.
- **Tabela de respostas em formato longo:** um único par de visuais analisa 12 fatores e alimenta o ranking entre fatores.
- **DAX com intenção:** linhas de base com `REMOVEFILTERS`, amplitude com filtro de tamanho mínimo de amostra, títulos e subtítulos dinâmicos, barra SVG em medida, formatação condicional por medida.
- **Experiência:** navegação nativa, segmentações sincronizadas, botão de limpar filtros, tooltip de página, drill-through.
- **Design system próprio:** tema JSON, paleta monocromática (um matiz, do claro ao escuro) validada para daltonismo e **telas de fundo geradas por script** (GDI+) no mesmo grid dos visuais, com menu lateral, cards e ícones.
- **Tooltips desenhados:** sete páginas de tooltip (distribuição, recorte, nível, categoria, célula, combinação e fator) com o mesmo design system.
- **Análise de interação:** matriz de calor de fatores combinados e leitura automática do fator escrita em DAX.
- **Reprodutibilidade:** relatório gerado por script (`ferramentas/gerar_relatorio.py`) e dicionário de medidas gerado do TMDL.
- **Qualidade de dados no painel:** sinal de dados sintéticos, consistência de rótulos e alertas de amostra pequena.

## Limitações

- Dados autodeclarados e majoritariamente sintéticos; classes balanceadas por construção, sem estimativa de prevalência.
- Corte transversal, sem ordem temporal, o que impede distinguir causa de consequência.
- Sem variáveis clínicas ou socioeconômicas, então há fatores de confusão não controlados.
- Grupos pequenos: bicicleta (7), motocicleta (11), fumantes (44), 46 anos ou mais (13).
- Cortes de IMC da OMS para adultos não se aplicam aos 113 respondentes menores de 18 anos.

## Tecnologias

Power BI Desktop (PBIP, TMDL, PBIR, tema JSON) · DAX · Power Query (M) · Python (comparação de versões da base, geração do relatório) · PowerShell + GDI+ (telas de fundo) · PowerShell + TOM/ADOMD (extração do modelo, testes DAX, dicionário de medidas).

## Como abrir

1. Clone o repositório e abra `Obesidade em Dados.pbip` no **Power BI Desktop da Microsoft Store (versão 2.160 ou superior)**.
2. Em **Transformar dados > Editar parâmetros**, ajuste `CaminhoDados` para a pasta `Dados\` do seu clone (com a barra invertida no final).
3. Clique em **Atualizar**.

Para regenerar o relatório e as telas de fundo a partir do código: `py ferramentas/gerar_relatorio.py` (Windows, com Python 3 e Power BI Desktop instalados).

## Documentação

| Documento | Conteúdo |
|---|---|
| [01 · Diagnóstico da V1](docs/01-diagnostico-v1.md) | Auditoria do projeto original: pontos fortes, problemas e o que foi mantido |
| [02 · Proposta e design system](docs/02-proposta-e-design-system.md) | Narrativa, paleta validada, tipografia, grid, componentes e layout por página |
| [03 · Alterações e validações](docs/03-alteracoes-e-validacoes.md) | Mudanças no modelo e no relatório, regressão V1 × V2 e histórico de versões |
| [05 · Dicionário de medidas](docs/05-dicionario-de-medidas.md) | As 103 medidas DAX com descrição, formato e código |
| [06 · Auditoria pré-publicação](docs/06-auditoria-pre-publicacao.md) | Conferência de dados e layout antes da publicação |

## Estrutura do repositório

```
├── Obesidade em Dados.pbip
├── Obesidade em Dados.SemanticModel/   # modelo em TMDL
├── Obesidade em Dados.Report/          # relatório em PBIR + tema
├── Dados/Obesidade.csv                  # base utilizada
├── tema/ObesidadeInsight.json           # tema do design system
├── ferramentas/                         # gerador do relatório, das telas de fundo e do dicionário
└── docs/                                # diagnóstico, design system, validações, dicionário, auditoria
```

## Autoria

Mariana Barbalho · [Portfólio](https://maribarbalho.github.io/) · [LinkedIn](https://www.linkedin.com/in/mariana-barbalho-619254202)
