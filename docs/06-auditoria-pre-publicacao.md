# 6. Auditoria pré-publicação (26/11/2026)

Auditoria dos dados e do layout feita sobre uma cópia do projeto aberta no Power BI Desktop 2.160, com os dados atualizados a partir de `Dados/Obesidade.csv`.

**Veredito: pronto para publicar**, depois das correções abaixo (já aplicadas) e dos passos de publicação no fim deste documento.

## 1. Dados

### Medidas
- As 103 medidas foram avaliadas no total geral, uma a uma: **nenhum erro**. Medidas de título e tooltip retornam vazio fora de contexto, como esperado.
- Indicadores principais: 2.111 respondentes · IMC médio 29,7 (mediana 28,7) · 46,0% em obesidade · 73,5% com excesso de peso · 81,8% com histórico familiar.

### Reconciliações
| Checagem | Resultado |
|---|---|
| Soma dos 7 níveis = total de respondentes | 2.111 = 2.111 |
| `fRespostas` ÷ 12 fatores | 2.111 por fator; os 12 fatores têm os 2.111 respondentes |
| Cada linha do mapa de calor soma 100% | sim |
| Participação mínima e máxima por nível | 12,9% e 16,6% (texto diz "13% a 17%") |
| Filtro Gênero = Feminino | 1.043 respondentes; linha de base e diferenças recalculadas no filtro |

### Números citados nos textos
Todos os números fixos das páginas (Visão Geral, Fatores Combinados, Insights, Sobre os Dados e capa) foram conferidos contra o modelo, cerca de 40 valores: 55,9% × 2,1% (histórico), amplitude de 53,8 p.p. (a maior; a segunda é 50,7), 385 sem histórico (18%), gradiente de atividade física 53,8 → 45,9 → 41,1 → 21,0%, 3,3% / 6,0% / 57,6% / 54,2% (padrões contraintuitivos), 46% por gênero, Tipo II 99,3% masculino, Tipo III 99,7% feminino e entre 18 e 26 anos, 11,6% → 59,9% e 68,1% (n = 558) nos fatores combinados, 75,6%, 95,3%, 113, 7, 11, 44 e 13. **Todos conferem.**

### Problemas de dados encontrados e corrigidos
| Problema | Risco | Correção |
|---|---|---|
| Faixa "Acima de 60" mostrava **0,0%** de obesidade com 1 respondente | Leitura enganosa | Gráfico usa `% Obesidade (n ≥ 10)`; a faixa fica em branco e o subtítulo explica |
| Mapa de calor mostrava categorias minúsculas (ex.: álcool "Sempre" = 1 pessoa, 100% numa célula; bicicleta = 7) | Leitura enganosa | Nova medida `% da Categoria no Nível (n ≥ 30)`: categorias com menos de 30 respondentes ficam ocultas e o subtítulo explica |
| Barras de categorias pequenas tinham a mesma cor das demais | Comparação injusta | `Cor Δ Obesidade` pinta de cinza-claro as categorias com menos de 30 respondentes; o subtítulo explica |

## 2. Layout

Revisadas na tela: Capa, Visão Geral, Hábitos Alimentares, Estilo de Vida (incluindo o fator Transporte), Fatores Combinados, Insights e Sobre os Dados.

| Problema | Correção |
|---|---|
| KPIs sem subtítulo ("Consomem álcool", "Comem vegetais sempre", "Refeições por dia") ficavam desalinhados | Subtítulos em todos os cards |
| KPI "Respondentes" nas páginas de fator repetia "2.111 respondentes" | Mostra "Base completa · sem filtros" ou "Filtro: …" |
| Matriz de Fatores Combinados ocupava metade do card | Colunas mais largas, células maiores, fonte 13 |
| Ranking de Insights com rolagem horizontal e texto cortado | Nomes curtos dos fatores e larguras redistribuídas |
| Dicionário de fatores com rolagem horizontal e código quebrado | Larguras ajustadas |
| Texto de metodologia deixava espaço vazio | Fonte 10,5 |
| Painel de filtros visível para leitores (as segmentações já estão na página) | Oculto no modo de leitura |
| Gráficos sem texto alternativo | Texto alternativo (título + subtítulo) em todo visual com título fixo |

### Pontos conhecidos (não impedem a publicação)
- O botão selecionado do seletor de fator fica no tom escuro padrão: o slicer clássico não expõe essa cor.
- Os pontos da dispersão peso × altura são grandes: o ajuste de tamanho não foi aplicado pelo Power BI via arquivo. Dá para reduzir à mão em Formatar > Marcadores.
- Na tabela de ranking, "Transporte Público (48%)" encosta no limite da coluna.
- Os títulos usam Segoe UI (fonte nativa do Power BI), não Inter como na capa de logística: fontes externas não são incorporadas no Power BI Service.

## 3. Prontidão para publicar

| Item | Situação |
|---|---|
| Página inicial | Capa (primeira da ordem) |
| Páginas auxiliares (7 tooltips e o drill-through) | Ocultas na navegação |
| Navegação | Menu lateral, botão da capa e botão Voltar (no Desktop, Ctrl+clique; no Serviço, clique simples) |
| Painel de filtros | Oculto para leitores |
| Dados pessoais | Foto e links da autora intencionais; o parâmetro `CaminhoDados` contém o caminho local da máquina de desenvolvimento (só aparece para quem abre o modelo) |
| Atualização no Serviço | A fonte é um CSV local: o relatório publica com os dados importados, mas atualização agendada exigiria um gateway ou mover o CSV para a nuvem (OneDrive/SharePoint ou GitHub). Como a base é estática, não é necessário |

### Passos para publicar
1. No Power BI Desktop (Store), abra o `.pbip`, clique em **Aplicar alterações externas** (ou reabra), depois em **Atualizar agora**, e salve.
2. **Página Inicial > Publicar > Meu workspace.**
3. Para um link público de portfólio: no Serviço, **Arquivo > Inserir relatório > Publicar na Web (público)**. Atenção: qualquer pessoa com o link vê os dados (aqui é uma base pública, então não há problema). Se a opção estiver bloqueada, é configuração de administrador do tenant.
4. Para o GitHub: o `.gitignore` já exclui o cache e as configurações locais. A foto (`ferramentas/assets/foto-mariana.jpg`) vai junto, porque gera os fundos.
