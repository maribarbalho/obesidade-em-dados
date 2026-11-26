# 3. Relatório de alterações e validações

Data: 25/11/2026. Ferramentas: Power BI Desktop 2.160 (Microsoft Store) para abrir e atualizar o projeto; TOM e ADOMD (bibliotecas do Power BI Desktop) para extrair o modelo da V1, validar o TMDL e rodar consultas DAX; Python para comparar as versões do CSV e gerar o relatório PBIR.

## Arquivos

| Caminho | Situação |
|---|---|
| `Estudos/FIAP Pos Tech/Fase 4 - Obesidade/Tech Challenge - Obesidade.pbix` | **Original, intocado** |
| `_origem/Tech Challenge - Obesidade (copia de leitura).pbix` | Cópia usada só para leitura da V1 |
| `Obesidade em Dados.pbip` | Novo projeto (PBIP com TMDL + PBIR) |
| `Dados/Obesidade.csv` | Cópia do mesmo CSV usado pela V1 (`Bases/Obesidade.csv`) |
| `tema/ObesidadeInsight.json` | Tema do design system |
| `ferramentas/gerar_relatorio.py` | Gera a camada de relatório (PBIR) |
| `ferramentas/gerar_dicionario_medidas.ps1` | Gera `docs/05-dicionario-de-medidas.md` a partir do TMDL |

Conversão PBIX → PBIP: o modelo da V1 foi lido da instância local do Analysis Services e serializado em TMDL (`TmdlSerializer`), servindo de referência. A V2 foi escrita como PBIP novo; nada foi salvo por cima do PBIX.

## Modelo semântico

| Antes (V1) | Depois (V2) |
|---|---|
| Tabela única `Obesidade` | `fRespondentes` (1 linha por respondente) + `fRespostas` (formato longo, 25.332 linhas = 2.111 × 12 fatores) + `dFator` (12 fatores) + `dNivelObesidade` (7 níveis) + `_Medidas` |
| Sem relacionamentos | `dNivelObesidade` 1→* `fRespondentes`; `fRespondentes` 1↔* `fRespostas` (filtro bidirecional, caminho único); `dFator` 1→* `fRespostas` |
| Caminho fixo em Downloads | Parâmetro `CaminhoDados` |
| "." → "," manual e conversões repetidas | Conversão numérica com cultura en-US numa etapa |
| Códigos 0–3 nos eixos | Rótulos ("Nenhuma… Alta", "Até 1 L… Mais de 2 L") com colunas de ordenação |
| "A vezes" corrigido só em lanches | Corrigido em lanches e álcool |
| "Sobrepeso Level I" | "Sobrepeso Nível I" |
| IMC e faixa etária em DAX | Calculados no Power Query (mesmo resultado) |
| — | Novas colunas: Classe IMC (OMS), Valores Fracionados na Origem, ID Respondente |
| 15 medidas sem descrição | 72 medidas em 8 pastas, todas com descrição; implícitas desativadas; auto data/time desligado |

### Medidas da V1 → V2

| V1 | V2 | Mudança |
|---|---|---|
| Total_Pessoas | Respondentes | renomeada |
| Media_Idade / Mediana_Idade | Idade Média / Idade Mediana | média com 1 casa decimal |
| Media_Altura / Mediana_Altura | Altura Média (m) / Altura Mediana (m) | formato 0,00 |
| Media_Peso / Mediana_Peso | Peso Médio (kg) / Peso Mediano (kg) | formato 0,0 |
| Media_IMC / Mediana_IMC | IMC Médio / IMC Mediano | formato 0,0 |
| Media_Refeicoes | Refeições Principais (média) | formato 0,0 (antes arredondava para inteiro) |
| Fumantes_Pct | % Fumantes | igual |
| Transporte_Mais_Utilizado | Meio de Transporte Predominante | ADDCOLUMNS/TOPN com desempate determinístico |
| Media_Vegetais, Media_Agua, Media_Atividade_Fisica | % Vegetais Sempre, % Água Mais de 2 L, % Sem Atividade Física | substituídas: média de código ordinal não tem unidade |

## Validações executadas

### 1. Regressão V1 × V2 (base completa)

Consultas DAX nas duas versões carregadas no Desktop:

| Indicador | V1 | V2 | Status |
|---|---|---|---|
| Respondentes | 2.111 | 2.111 | igual |
| Idade média | 23,973 | 23,973 | igual |
| Altura média | 1,702 | 1,702 | igual |
| Peso médio | 86,586 | 86,586 | igual |
| IMC médio | 29,700 | 29,700 | igual |
| % fumantes | 2,1% | 2,1% | igual |
| Transporte predominante | Transporte Público | Transporte Público | igual |
| Média de refeições | 2,688 | 2,688 | igual |
| Contagem por nível (7 níveis) | 272 / 287 / 290 / 290 / 351 / 297 / 324 | idem | igual |
| Distribuição FCVC, NCP, CH2O, FAF, TUE, CAEC, CALC | — | idêntica à V1 em todas as categorias | igual |

### 2. Integridade

- O TMDL foi desserializado sem erro pelo `TmdlSerializer`: 5 tabelas, 3 relacionamentos e 72 medidas.
- A atualização completa no Desktop terminou com as 5 partições em estado *Ready*, e todas as medidas ficaram em estado *Ready*.
- `fRespostas` tem exatamente 2.111 × 12 = 25.332 linhas.
- Medidas dinâmicas testadas: títulos, subtítulos, contexto de filtro (ex.: "903 respondentes · Feminino · Menor de 18, 18 a 30"), SVG e amplitude por fator.
- Rótulos ordinais conferidos contra a versão rotulada da base (`Obesidade (1).csv`): contagens idênticas em todas as categorias.

### 3. Relatório (PBIR)

- Os 86 visuais foram varridos: toda referência a tabela, coluna ou medida existe no modelo (0 erros).
- `report.json` e `page.json` foram conferidos contra os schemas oficiais (`report/3.3.0`, `page/2.1.0`): sem propriedades fora do schema e com os campos obrigatórios presentes.
- As 7 páginas da ordem conferem com as pastas; as referências do tooltip apontam para uma página existente.
- O projeto final abriu no Power BI Desktop 2.160 e o modelo carregou com 72 medidas.

### 4. Insights corrigidos

| Afirmação da V1 | Dado | V2 |
|---|---|---|
| "Mais de 80% não possuem histórico familiar" | 81,8% **têm** histórico | Corrigido: 55,9% de obesidade com histórico vs 2,1% sem |
| "A pé ou de bicicleta, até 16 kg a menos que carro ou moto" | Moto 73,1 kg < bicicleta 76,7 kg; grupos de 7 a 56 pessoas | Removido; transporte aparece com alerta de amostra |
| "Hábitos têm impacto direto na obesidade" | Base transversal e majoritariamente sintética | Reescrito como associação, com hipóteses e limitações |

## V2.1: redesign visual e análises novas (25/11/2026)

Segunda iteração de design: layout com telas de fundo, análise mais rica e tooltips desenhados.

### Visual
- Tela de 1440 × 810 com barra lateral de navegação, cards com sombra suave e blocos de ícone nos KPIs, desenhados em **telas de fundo PNG (2x)** geradas por `ferramentas/renderizar_fundos.ps1` a partir do mesmo grid dos visuais (`ferramentas/layout_fundos.json`).
- KPIs em três camadas (rótulo no fundo, valor e subtítulo em visuais separados) para que nada seja cortado.
- Botão primário "Limpar filtros" e "Voltar" no drill-through.

### Análises novas
- **Histograma do IMC** por grupo de peso (Visão Geral).
- **Mapa de calor categoria × nível** nas páginas de fator (cada linha soma 100%).
- **Leitura automática** do fator selecionado (texto gerado em DAX: menor e maior obesidade, amplitude, linha de base e alerta de amostras pequenas).
- **Página Fatores Combinados**: matriz histórico × calóricos × atividade física e 4 perfis. Achado: com histórico, os calóricos levam a obesidade de 11,6% para 59,9%; sem histórico, fica perto de 2% com ou sem calóricos; o perfil histórico + calóricos + nenhuma atividade chega a 68,1% (n = 558).
- **Dispersão peso × altura** por grupo (Sobre os Dados).
- Drill-through com faixa etária e gênero do nível. Revelou que os 324 respondentes de Obesidade Tipo III têm de 18 a 26 anos, 99,7% são mulheres e 100% dizem comer vegetais sempre (incorporado ao insight 5).

### Tooltips desenhados
- **Nível** (barras de nível): respondentes, % da base, IMC médio e faixa, idade média, barra de gênero.
- **Categoria** (barras das páginas de fator): % em obesidade, diferença vs. linha de base (colorida), n, IMC médio, composição por grupo de peso e aviso de amostra.
- **Combinação** (matriz e barras de Fatores Combinados): % em obesidade, n, IMC médio, idade média.

### Modelo
- 19 medidas novas (91 no total) e colunas novas no Power Query: Grupo Histórico, Grupo Calóricos, Combinação Histórico e Calóricos (com ordenação), Faixa de IMC e Nível Curto.
- `isKey` removido de `dNivelObesidade` e `dFator`: com ele, o Desktop ignorava a ordenação personalizada dos níveis.

### Validação visual no Power BI Desktop
Uma cópia do projeto foi aberta na pasta temporária, atualizada e inspecionada página a página, incluindo tooltips e drill-through. Problemas encontrados e corrigidos nesse ciclo:
- Valor dos KPIs cortado → KPI em três camadas.
- Níveis em ordem alfabética → remoção do `isKey`.
- Tooltip padrão no lugar da página desenhada → `visualTooltip.type` corrigido para `Canvas`.
- Matriz com erro "identical native reference name" → nome de exibição aplicado só à primeira linha.
- Cor `#FFFFFF` corrompida por um script de patch → corrigida e testada.
- Barras de composição vazias nos tooltips → eixo oculto e altura mínima.
- Subtítulos automáticos do Power BI e textos truncados → desligados e encurtados.

Prévias em `docs/img/`.

## V2.2: paleta monocromática e mais tooltips (25/11/2026)

- **Paleta:** a escala de 4 matizes foi trocada por um único verde-petróleo, do claro ao escuro (`#BFD5D6 → #7AA6A9 → #3A787D → #163E44`), validada para daltonismo. A terracota saiu de barras, destaques e mapas de calor. Barra lateral, logo e botões foram harmonizados.
- **Tooltips:** de 3 para 7 páginas. Novas: **Distribuição** (cards de KPI da Visão Geral), **Recorte** (histograma, gênero, faixa etária, histórico e gráficos do drill-through), **Célula** (mapas de calor) e **Fator** (linhas do ranking, com a pergunta original e um minigráfico por categoria). A tabela do drill-through passou a usar o tooltip de Categoria.
- **Modelo:** 6 medidas novas (97 no total) e a coluna constante `Recorte`. `% Obesidade` passou a retornar 0% (em vez de vazio) quando há respondentes, mas nenhum em obesidade.
- **Rótulos:** os rótulos internos das barras empilhadas foram desligados, porque o Power BI não aplica cor de rótulo por série e o texto branco sumia nos tons claros. Os valores ficam nos tooltips.
- **Validação:** revisado na tela, numa cópia do projeto: Visão Geral, Fatores Combinados, Insights e os tooltips Distribuição, Recorte e Fator.

## V2.3: autoria no menu (25/11/2026)

- Topo do menu: foto da autora recortada em círculo (de `ferramentas/assets/foto-mariana.jpg`; o recorte é configurável em `FOTO_RECORTE`), com o nome "Mariana Barbalho" e o texto "Ver portfólio ↗". Foto e nome levam a https://maribarbalho.github.io/.
- Rodapé do menu: ícone "in" com o texto "LinkedIn · Conecte-se comigo ↗", que leva a https://www.linkedin.com/in/mariana-barbalho-619254202. A fonte dos dados ficou numa linha discreta abaixo.
- Os links são botões transparentes do tipo URL Web sobre o fundo. No Desktop, use Ctrl+clique; no Serviço, clique simples.
- Revisado na tela, numa cópia do projeto.

## V2.4: capa e seletor de fator (26/11/2026)

- **Capa** (nova primeira página), inspirada na capa do projeto de logística: fundo escuro em degradê com brilho radial na paleta verde-petróleo, traço de destaque, título "Obesidade em Dados", subtítulo e o botão "Acessar dashboard →" (navega para a Visão Geral). No rodapé ficam foto, nome e "Data Analytics" (link para o portfólio), o LinkedIn e uma nota de que o projeto é de estudo e portfólio, com base pública e majoritariamente sintética.
- **Seletor "Fator analisado":** bloco de ícone, rótulo com texto de apoio ("Escolha o que comparar"), divisória e botões com contorno. Os botões usam a nova coluna `dFator[Fator Curto]` ("Calóricos", "Vegetais", "Atividade física", "Telas"…), então nenhum rótulo quebra linha. Títulos, leitura automática e matriz continuam usando o nome completo do fator.
- O Power BI não expõe a cor do item selecionado no slicer clássico; o destaque continua no tom escuro padrão.
- O renderizador de fundos passou a aceitar degradê de página, brilhos radiais e avatar fora da barra lateral.
- Validado na tela, numa cópia do projeto: capa, botão de navegação (Ctrl+clique no Desktop) e troca de fator (títulos, barras, leitura e mapa de calor atualizam).

## Limitações técnicas

1. **Validação visual.** Na V2.1 as páginas foram vistas renderizadas numa cópia do projeto. O ajuste final de fonte do KPI de transporte (11 pt) foi aplicado depois da última captura e não foi revisto na tela.
2. **Seleção padrão dos seletores de fator.** Está gravada no JSON (Consumo Frequente de Calóricos e Atividade Física). Se o Desktop não a aplicar, basta clicar no fator desejado e salvar.
3. **Cache de dados.** O PBIP foi criado sem `cache.abf`. Ao abrir, o Desktop pode mostrar as tabelas vazias até **Página Inicial > Atualizar**. Depois disso, salvar (Ctrl+S) grava o cache.
4. **Versão do Desktop.** O projeto usa o formato PBIR e o tema base Fluent2-CY26SU10 do Desktop 2.160 (Microsoft Store). O duplo clique em `.pbip` está associado ao Desktop 2.142 (instalador de abril/2025), que pode não abrir o projeto. Abra pelo Desktop da Store ou atualize o instalador.
5. **Gerador do relatório.** `gerar_relatorio.py` recria a pasta `definition` do zero. Depois de editar o relatório no Desktop, não rode o script de novo sem versionar as alterações.
6. **Arquivos gerados por script.** Se o relatório for regenerado com `gerar_relatorio.py` enquanto o projeto estiver aberto no Desktop, use **Aplicar alterações externas** (ou feche sem salvar e reabra); salvar a versão aberta gravaria o layout anterior por cima do novo.
7. **Arquivo PBIP órfão no cofre.** `Second Brain/Tech Challenge - Obesidade.pbip` aponta para uma pasta `.Report` que não existe (provavelmente um "Salvar como PBIP" interrompido). Ele não foi usado nem alterado.
