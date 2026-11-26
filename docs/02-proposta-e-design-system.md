# 2. Proposta de melhoria e design system

## Proposta em uma frase

Transformar um painel descritivo, com insights estáticos e parcialmente incorretos, num produto analítico que conduz da visão geral à evidência e às limitações. A V2 usa um modelo semântico documentado, uma identidade visual definida por tema (sem imagens de fundo) e números validados contra a versão original.

## Princípios

1. **Cada página responde a uma pergunta.** A pergunta aparece abaixo do título.
2. **Comparar, não só descrever.** Todo percentual de obesidade vem com uma linha de base (referência do filtro atual) ou com o grupo oposto.
3. **Honestidade sobre a base.** Balanceamento das classes, dados sintéticos e amostras pequenas aparecem dentro do painel, não só na documentação.
4. **Um mecanismo, muitos fatores.** Uma tabela de respostas em formato longo (`fRespostas`) permite analisar qualquer um dos 12 fatores com os mesmos visuais e medidas.
5. **Tudo no tema.** Cores, fontes, bordas e cartões vêm do tema JSON, e o layout pode ser ajustado sem redesenhar imagens.

## Narrativa (data storytelling)

| Ordem | Página | Pergunta | O que o usuário sai sabendo |
|---|---|---|---|
| 1 | Visão Geral | Quem são os respondentes e como se distribuem entre os níveis? | Tamanho e perfil da base, peso do histórico familiar, por que a distribuição não é prevalência, a anomalia de gênero × tipo |
| 2 | Hábitos Alimentares | Quais hábitos alimentares aparecem mais entre os respondentes em obesidade? | Diferença por categoria vs. linha de base, composição por grupo de peso, pergunta original |
| 3 | Estilo de Vida | O que acompanha os níveis mais altos de IMC? | Mesmo raciocínio para atividade física, telas, álcool, fumo e transporte |
| 4 | Fatores Combinados | Os hábitos pesam igual para todos? | Interação entre histórico, alimentação calórica e atividade física (matriz de calor e 4 perfis) |
| 5 | Insights | O que os dados sustentam e o que não sustentam? | 5 achados com números, ranking dos fatores, recomendações e próximos passos |
| 5 | Sobre os Dados | De onde vêm os dados e o que limita a análise? | Fonte, natureza sintética, preparação, checagens de qualidade, dicionário de fatores |
| — | Perfil do Nível (drill-through) | Como os hábitos deste nível diferem do conjunto? | Perfil completo de um nível, aberto com o botão direito na Visão Geral |
| — | Tooltips desenhados (7) | — | **Distribuição** (KPIs da Visão Geral: respondentes por nível); **Recorte** (histograma, gênero, faixa etária, histórico, gráficos do drill-through: respondentes, % da base, % em obesidade, IMC médio, composição); **Célula** (mapas de calor); **Fator** (ranking: pergunta original, amplitude e minigráfico por categoria); **Nível** (respondentes, % da base, IMC médio e faixa, idade média, gênero); **Categoria** (% em obesidade, diferença colorida vs. linha de base, n, IMC médio, composição por grupo de peso, aviso de amostra); **Combinação** (% em obesidade, n, IMC médio, idade média) |

## Design system

### Paleta

**Conceito (V2.2): monocromático.** Um único tom, verde-petróleo profundo, mais cinzas frios. A cor não decora: a intensidade do tom codifica a magnitude (IMC mais alto = mais escuro), e o tom escuro marca o que está acima da linha de base. A primeira proposta usava quatro matizes (azul, cinza, âmbar, terracota) e foi descartada por ser colorida demais.

**Interface**

| Token | HEX | Uso | Contraste sobre branco |
|---|---|---|---|
| Tinta (texto principal) | `#14272E` | Títulos, valores, rótulos | 15,5:1 |
| Tinta secundária | `#55666E` | Subtítulos, eixos, legendas | 6,0:1 |
| Tinta suave | `#7C8A91` | Notas, eixo de valores | 3,6:1 (uso ≥ 9 pt, não essencial) |
| Marca | `#245F64` | Botões, barras de magnitude, aba ativa | 7,3:1 |
| Marca clara | `#E5EEEE` | Blocos de ícone, hover | — |
| Barra lateral | `#0E2A2E` → `#173F45` | Degradê vertical do menu | — |
| Linha | `#E4E9EC` | Bordas de cartão | — |
| Tela | `#F2F5F6` | Fundo da página | — |
| Superfície | `#FFFFFF` | Cartões | — |

**Dados: escala sequencial de grupos de peso** (um matiz, do claro ao escuro na ordem do IMC)

| Grupo | HEX | Luminosidade (OKLab L) |
|---|---|---|
| Abaixo do peso | `#BFD5D6` | 0,86 |
| Peso normal | `#7AA6A9` | 0,69 |
| Sobrepeso | `#3A787D` | 0,53 |
| Obesidade | `#163E44` | 0,34 |

Validação (`validate_palette.js`, fundo branco): separação para daltonismo entre vizinhos com ΔE ≥ 15,4 e piso de visão normal com ΔE ≥ 16,2. Os testes de faixa de luminosidade e croma, próprios de paletas categóricas, não se aplicam a uma escala sequencial de um matiz. Os dois tons claros têm contraste menor que 3:1 sobre o branco, então todo gráfico com eles tem legenda e tooltip com os valores exatos.

**Comparação com a linha de base:** escuro `#163E44` = 2 p.p. ou mais acima; claro `#BFD5D6` = 2 p.p. ou mais abaixo; cinza `#A7B4B8` = faixa neutra.

**Mapas de calor:** a mesma escala, com `#F3F7F7` e `#DCE8E8` nos degraus mais baixos e texto branco a partir do terceiro tom.

### Tipografia

Segoe UI, a fonte nativa do Power BI, que renderiza igual no Desktop, no Service e no mobile sem incorporar fontes.

| Papel | Fonte | Tamanho | Cor |
|---|---|---|---|
| Título da página | Segoe UI Semibold | 18 pt | Tinta |
| Pergunta da página | Segoe UI | 10 pt | Tinta secundária |
| Marca (barra superior) | Segoe UI Semibold | 13 pt | Marca |
| Título de visual | Segoe UI Semibold | 11 pt | Tinta |
| Subtítulo de visual | Segoe UI | 9 pt | Tinta secundária |
| Rótulo de KPI | Segoe UI Semibold, caixa alta | 9 pt | Tinta secundária |
| Valor de KPI | Segoe UI Semibold | 22 pt | Tinta |
| Rótulos de dados e eixos | Segoe UI | 9 pt | Tinta / tinta secundária |

### Grid e espaçamento (V2.1)

- Tela de 1440 × 810 px (16:9), com barra lateral de 208 px e área de conteúdo de 1188 px (x 228 → 1416), margens de 24 px e espaçamento de 16 px entre cartões.
- Faixas verticais: cabeçalho 20–84 (título + pergunta, painel de filtros à direita); KPIs 100–192; seletor de fator 208–256; conteúdo até 790.
- Cartões: fundo branco, borda de 1 px `#E4E9EC`, raio de 14 px, sombra suave em 10 camadas (opacidade ≤ 2%), desenhados na **tela de fundo**. Os visuais ficam transparentes por cima, com recuo de 8 px.

### Telas de fundo

Os fundos não foram feitos à mão no PowerPoint nem no Figma. São PNG gerados por `ferramentas/renderizar_fundos.ps1` (GDI+, resolução 2x) a partir de `ferramentas/layout_fundos.json`, que o gerador do relatório escreve com **as mesmas coordenadas dos visuais**. Assim, card e visual nunca desalinham, e mudar o layout é mudar um número no script.

O fundo contém só o que é estático: barra lateral em degradê (`#0B2E31` → `#0F4A4C`) com marca, menu (item ativo com realce e barra de acento `#5CC8BE`) e rodapé da fonte; cards; blocos de ícone dos KPIs (ícones Segoe Fluent Icons, garfo e faca desenhados); rótulos dos KPIs; legendas fixas. Tudo o que depende dos dados é visual do Power BI.

### Anatomia do KPI

Bloco de ícone de 42 px (`#E3F0F0` com ícone `#0F6B6E`) à esquerda; à direita, rótulo em caixa alta (fundo), valor 19 pt Semibold (card) e subtítulo comparativo de uma linha (card com medida). As três camadas são separadas para que nada seja cortado.

### Componentes

| Componente | Especificação |
|---|---|
| Barra superior | Faixa branca com a marca "Obesidade em Dados" e um navegador de páginas nativo (`pageNavigator`) com estados padrão, hover e selecionado |
| Cabeçalho | Título + pergunta analítica; à direita, segmentações de Gênero e Faixa etária (sincronizadas entre páginas) e botão "Limpar filtros" (ação nativa *Clear all slicers*) |
| Card de KPI | Rótulo em caixa alta, valor grande e subtítulo dinâmico com a comparação relevante (ex.: "Obesidade: 56% com histórico vs 2% sem") |
| Seletor de fator | Segmentação horizontal de seleção única, filtrada pelo tema da página |
| Barra de comparação | Barras horizontais com cor condicional pela diferença em relação à linha de base e tooltip com n, Δ p.p., IMC médio e alerta de amostra |
| Composição | Barras 100% empilhadas por grupo de peso, com espaço de 2 px entre segmentos |
| Tabela de ranking | Barra SVG gerada em DAX dentro da célula |
| Cartão de texto | Textos explicativos com hierarquia (negrito para a conclusão, texto regular para a evidência) |

Não há emojis nem ícones decorativos: a hierarquia vem de tipografia, espaço e cor.

## Proposta visual por página (V2.1)

Todas as páginas compartilham a moldura: barra lateral escura com menu (botões de navegação transparentes sobre o fundo), título com a pergunta analítica e, nas páginas filtráveis, um painel branco com Gênero, Faixa etária e o botão primário "Limpar filtros".

```
┌──────────┬──────────────────────────────────────────────────────────────────────┐
│ ♥ Obesid.│ Visão geral                              [Gênero▾][Faixa▾][Limpar]   │
│  em Dados│ Quem são os respondentes…                                             │
│──────────│ [ícone|RESPONDENTES] [ícone|IMC] [ícone|OBESIDADE] [ícone|…] [ícone|…] │
│▌Visão G. │ ┌ Distribuição do IMC por grupo (histograma) ┐ ┌ Respondentes/nível ┐  │
│ Hábitos  │ │ colunas empilhadas por grupo de peso       │ │ barras + tooltip   │  │
│ Estilo   │ └────────────────────────────────────────────┘ └ + drill-through ──┘  │
│ Combin.  │ ┌ Grupo × gênero ┐ ┌ % obesidade × faixa ┐ ┌ % obesidade × histórico┐ │
│ Insights │ └────────────────┘ └─────────────────────┘ └────────────────────────┘ │
│ Sobre    │                                                                       │
│ FONTE …  │                                                                       │
└──────────┴──────────────────────────────────────────────────────────────────────┘
```

| Página | Conteúdo |
|---|---|
| Visão Geral | 5 KPIs com ícone; histograma do IMC por grupo de peso; respondentes por nível (tooltip **Nível** e drill-through); grupo de peso por gênero; % em obesidade por faixa etária e por histórico familiar |
| Hábitos Alimentares / Estilo de Vida | 5 KPIs; seletor de fator (seleção única, filtrado pelo tema); % em obesidade por categoria com cor pela diferença vs. linha de base (tooltip **Categoria**); card de **leitura automática** (texto gerado por DAX); **mapa de calor** categoria × nível (cada linha soma 100%) |
| Fatores Combinados | 4 KPIs de perfis; **matriz de calor** histórico × calóricos × atividade física (células com n < 30 em branco; tooltip **Combinação**); barras dos 4 perfis; card "Como ler" |
| Insights | 5 achados numerados em cards; ranking de fatores com barra SVG; recomendações e próximos passos |
| Sobre os Dados | Metodologia e limitações; 3 KPIs de qualidade; dispersão peso × altura colorida por grupo; dicionário de fatores |
| Perfil do Nível (drill-through) | Botão Voltar; 5 KPIs do nível; tabela de diferenças vs. todos os níveis; faixa etária e gênero no nível |

## Recursos avançados: o que entrou e por quê

| Recurso | Decisão | Justificativa |
|---|---|---|
| Tema JSON personalizado | Implementado | Cores, fontes e formatação padrão de todos os visuais |
| Telas de fundo geradas por script | Implementado | Visual premium (menu, cards, ícones) sem perder alinhamento nem manutenção: o fundo sai do mesmo grid dos visuais |
| Medidas DAX com descrições e pastas | Implementado | Manutenção e dicionário gerado automaticamente |
| KPIs com comparação | Implementado | Subtítulos dinâmicos com o grupo oposto |
| Títulos e subtítulos dinâmicos | Implementado | Título muda com o fator; subtítulo mostra a pergunta original e a linha de base |
| Tooltips personalizados | Implementado | 7 páginas de tooltip desenhadas (Distribuição, Recorte, Nível, Categoria, Célula, Combinação, Fator), ligadas a 20+ visuais |
| Drill-through | Implementado | Perfil de hábitos de um nível sob demanda |
| Navegação entre páginas | Implementado | Navegador nativo (atualiza sozinho ao criar páginas) |
| Botão limpar filtros | Implementado | Ação nativa, sem bookmark |
| Formatação condicional | Implementado | Cor pela diferença em relação à linha de base |
| SVG em DAX | Implementado | Barra de amplitude dentro da tabela de ranking |
| Segmentações sincronizadas | Implementado | Gênero e faixa etária mantidos entre páginas |
| Dicionário de medidas | Implementado | Gerado do TMDL por script |
| Field parameters | Não usado | A tabela longa `fRespostas` resolve o mesmo problema e ainda permite o ranking entre fatores, que field parameters não permitem |
| Bookmarks | Não usado | Nenhuma interação exigia estado salvo; o botão de limpar usa ação nativa |
| Modo claro/escuro | Não usado | Exigiria duplicar estados por bookmark em todas as páginas para um ganho pequeno num painel analítico; o tema foi desenhado para leitura em tela e impressão |
