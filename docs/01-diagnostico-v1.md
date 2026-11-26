# 1. Diagnóstico do projeto original (V1)

Arquivo auditado: `Documents/Estudos/FIAP Pos Tech/Fase 4 - Obesidade/Tech Challenge - Obesidade.pbix` (modificado em 20/10/2026, Power BI Desktop 2.142). O original não foi alterado. A leitura foi feita a partir de uma cópia: o layout foi extraído do pacote, e o modelo, as medidas e o Power Query vieram da instância local do Analysis Services via TOM.

## Estrutura encontrada

| Item | V1 |
|---|---|
| Páginas | Overview, Hábitos Alimentares, Estilo de Vida, Insights (1280 × 720) |
| Visuais | 49 (16 + 14 + 14 + 5) |
| Tabelas | `Obesidade` (20 colunas, 2.111 linhas) e `_Medidas` (15 medidas) |
| Relacionamentos | nenhum (modelo de tabela única) |
| Fonte | `C:\Users\Mariana\Downloads\Obesidade.csv` (caminho fixo) |
| Tema | padrão CY24SU10 + 5 imagens de fundo (PNG/JPG feitas no PowerPoint) |
| Navegação | 3 botões com ícones desenhados na imagem de fundo |

## Pontos fortes (preservados)

- **Cálculos básicos corretos.** Contagem, médias e medianas de idade, altura, peso e IMC, % de fumantes e transporte predominante. Todos foram recalculados na V2 com os mesmos resultados (ver relatório de alterações).
- **Arredondamento das escalas ordinais coerente.** A conversão para inteiro reproduz exatamente as categorias da versão rotulada da base (`Obesidade (1).csv`).
- **Recorte por gênero e faixa etária** presente em todas as páginas.
- **Tabela de medidas separada** e nomes de colunas traduzidos com a pergunta original.

## Problemas encontrados

### Críticos (consistência da informação)

1. **Insight incorreto sobre histórico familiar.** A página Insights afirma que "mais de 80% dos participantes **não** possuem histórico familiar de obesidade". Os dados mostram o oposto: **81,8% têm** histórico (1.726 de 2.111).
2. **Insight de transporte sem sustentação.** "Quem anda a pé ou de bicicleta pesa até 16 kg menos que quem usa carro ou moto." Na base, motocicleta (73,1 kg) pesa menos que bicicleta (76,7 kg), e os grupos têm 7 (bicicleta), 11 (moto) e 56 (caminhada) pessoas. Quem usa automóvel também é, em média, 9 anos mais velho, uma variável de confusão não tratada.
3. **Linguagem causal.** "Os dados reforçam que hábitos têm impacto direto na obesidade" e "o histórico sugere forte influência de hábitos de vida". A base é transversal e majoritariamente sintética, então não sustenta relação de causa e efeito.
4. **Insights estáticos em imagem.** O texto da página Insights está dentro de um JPG: não atualiza com os dados, não é acessível a leitores de tela e não pode ser revisado no modelo.
5. **Fonte de dados quebrada.** O CSV não existe mais em `Downloads`, então qualquer atualização falha.

### Analíticos

6. **Distribuição balanceada lida como prevalência.** Os 7 níveis têm de 12,9% a 16,6% dos registros por construção da base. Os gráficos de distribuição não alertam para isso.
7. **Médias de códigos ordinais.** "Consumo médio de vegetais = 2", "Média de atividade física = 1", "Consumo médio de água = 2": são médias de códigos (escala 0–3 ou 1–3) com formato inteiro, sem unidade interpretável.
8. **Eixos com códigos sem legenda.** Vegetais, refeições, água e atividade física aparecem como 0, 1, 2, 3 nos gráficos.
9. **Inconsistências de texto nos dados.** "A vezes" no consumo de álcool (só o campo de lanches foi corrigido); "Sobrepeso Level I" mistura idiomas; títulos com vírgula sobrando ("FUMANTES (%),").
10. **Ordem das categorias.** Os níveis de obesidade e as faixas etárias não têm coluna de ordenação, então aparecem em ordem alfabética ou de frequência.

### Visualização

11. **Gráficos de eixo duplo.** 8 gráficos de combinação comparam "% do total" (colunas) com "peso médio" (linha) em escalas diferentes, um dos principais anti-padrões de visualização e de leitura enganosa.
12. **Quatro gráficos de rosca** na Overview para variáveis binárias ou de poucas categorias, que comparam ângulos em vez de comprimentos.
13. **Identidade visual dependente de imagens.** Cards, ícones e menu estão desenhados no fundo. Qualquer ajuste de layout exige refazer a imagem no PowerPoint, e os botões ficam desalinhados dos ícones.
14. **Sem hierarquia de texto.** Não há perguntas analíticas, subtítulos, contexto de amostra nem notas de leitura.

### Técnicos

15. **Transformações frágeis no Power Query.** Trocas manuais de "." por "," e conversões de tipo repetidas (Altura vai de número para texto e volta para número) dependem da localidade do computador.
16. **Colunas calculadas em DAX** (IMC, faixa etária) que poderiam estar na origem.
17. **Sem descrições** em colunas e medidas, sem pastas de exibição e com auto data/time ativo sem nenhuma coluna de data.

## O que foi preservado, reformulado ou removido

| Decisão | Itens |
|---|---|
| Preservar | Fonte (o mesmo CSV), regras de idade (anos completos) e faixas etárias, arredondamento das escalas, IMC, todas as medidas de média e mediana, % fumantes, transporte predominante, recorte por gênero e faixa etária, as 4 páginas temáticas |
| Reformular | Power Query (cultura en-US, rótulos, ordenação), nomes de tabelas e colunas, medidas de média de códigos, página Insights (texto vivo e validado), gráficos de combinação, navegação |
| Remover | Imagens de fundo, gráficos de eixo duplo, gráficos de rosca, as três afirmações incorretas da página Insights |
