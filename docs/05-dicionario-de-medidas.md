# Dicionário de medidas

Gerado automaticamente a partir do modelo TMDL por `ferramentas/gerar_dicionario_medidas.ps1`. Não edite à mão: altere a descrição da medida no modelo e gere de novo.

Total: 103 medidas.

## 01 Base

### Altura Média (m)

Equivale a Media_Altura da V1.

Formato: `0.00`

```dax
AVERAGE(fRespondentes[Altura (m)])
```

### Altura Mediana (m)

Equivale a Mediana_Altura da V1.

Formato: `0.00`

```dax
MEDIAN(fRespondentes[Altura (m)])
```

### Idade Média

Idade média em anos completos. Equivale a Media_Idade da V1.

Formato: `0.0`

```dax
AVERAGE(fRespondentes[Idade])
```

### Idade Mediana

Equivale a Mediana_Idade da V1.

Formato: `0`

```dax
MEDIAN(fRespondentes[Idade])
```

### IMC Mediano

Equivale a Mediana_IMC da V1.

Formato: `0.0`

```dax
MEDIAN(fRespondentes[IMC])
```

### IMC Médio

Média dos IMCs individuais (não é o IMC do peso médio). Equivale a Media_IMC da V1.

Formato: `0.0`

```dax
AVERAGE(fRespondentes[IMC])
```

### Peso Mediano (kg)

Equivale a Mediana_Peso da V1.

Formato: `0.0`

```dax
MEDIAN(fRespondentes[Peso (kg)])
```

### Peso Médio (kg)

Equivale a Media_Peso da V1.

Formato: `0.0`

```dax
AVERAGE(fRespondentes[Peso (kg)])
```

### Refeições Principais (média)

Número médio de refeições principais por dia (escala 1 a 4). Equivale a Media_Refeicoes da V1, agora com uma casa decimal.

Formato: `0.0`

```dax
AVERAGE(fRespondentes[Refeições Principais (nº)])
```

### Respondentes

Quantidade de respondentes (linhas de fRespondentes) no contexto atual. Equivale a Total_Pessoas da V1.

Formato: `#,0`

```dax
COUNTROWS(fRespondentes)
```


## 02 Prevalência

### % da Base

Participação no total de respondentes, ignorando o filtro de nível (usada no drill-through e no tooltip).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE([Respondentes], CALCULATE([Respondentes], REMOVEFILTERS(dNivelObesidade)))
```

### % da Base Total

Participação no total de 2.111 respondentes, ignorando todos os filtros (usada nos tooltips).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE ( [Respondentes], CALCULATE ( [Respondentes], REMOVEFILTERS ( fRespondentes ), REMOVEFILTERS ( dNivelObesidade ), REMOVEFILTERS ( fRespostas ), REMOVEFILTERS ( dFator ) ) )
```

### % do Total

Participação no total visível do visual (respeita segmentações). Substitui o "Percentual do total geral" da V1.

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE([Respondentes], CALCULATE([Respondentes], ALLSELECTED()))
```

### % Excesso de Peso

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE([Respondentes com Excesso de Peso], [Respondentes])
```

### % Obesidade

Participação de respondentes com obesidade (Tipos I a III) no contexto atual. Atenção: a base tem classes balanceadas, então o valor não estima prevalência populacional.

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE([Respondentes com Obesidade] + 0, [Respondentes])
```

### Respondentes com Excesso de Peso

Respondentes com sobrepeso (Níveis I e II) ou obesidade (Tipos I a III).

Formato: `#,0`

```dax
CALCULATE([Respondentes], KEEPFILTERS(dNivelObesidade[Grupo de Peso] IN {"Sobrepeso", "Obesidade"}))
```

### Respondentes com Obesidade

Respondentes classificados em Obesidade Tipo I, II ou III.

Formato: `#,0`

```dax
CALCULATE([Respondentes], KEEPFILTERS(dNivelObesidade[Grupo de Peso] = "Obesidade"))
```


## 03 Comparação

### % da Categoria no Nível

Na matriz Categoria x Nível: participação dos respondentes da categoria em cada nível (soma 100% na linha).

Formato: `0%;-0%;0%`

```dax
DIVIDE ( [Respondentes], CALCULATE ( [Respondentes], REMOVEFILTERS ( dNivelObesidade ) ) )
```

### % da Categoria no Nível (n ≥ 30)

Mapa de calor: participação da categoria no nível, oculta quando a categoria tem menos de 30 respondentes.

Formato: `0%;-0%;0%`

```dax
VAR _N = CALCULATE ( [Respondentes], REMOVEFILTERS ( dNivelObesidade ) )
RETURN
    IF ( _N >= 30, [% da Categoria no Nível] )
```

### % Obesidade (n ≥ 10)

% de obesidade exibido só para grupos com 10+ respondentes (gráfico de faixa etária).

Formato: `0.0%;-0.0%;0.0%`

```dax
IF ( [Respondentes] >= 10, [% Obesidade] )
```

### % Obesidade (n ≥ 30)

% de obesidade exibido só quando a célula tem 30+ respondentes (evita conclusões sobre grupos pequenos).

Formato: `0%;-0%;0%`

```dax
IF ( [Respondentes] >= 30, [% Obesidade] )
```

### % Obesidade (Referência)

% de obesidade de todos os respondentes do filtro atual (Gênero, Faixa Etária), ignorando o fator e a categoria analisados. É a linha de base das comparações.

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], REMOVEFILTERS(fRespostas), REMOVEFILTERS(dFator))
```

### Alerta de Amostra

Sinaliza categorias com menos de 30 respondentes, cujas diferenças são instáveis.

Formato: texto

```dax
IF ( [Respondentes] < 30, "n < 30", "" )
```

### Amplitude de Obesidade (p.p.)

Por fator: diferença, em p.p., entre a categoria com MAIS e a com MENOS obesidade, considerando só categorias com 30+ respondentes. Mede o quanto o fator separa os grupos, não a direção.

Formato: `0.0`

```dax
VAR _Categorias =
    FILTER (
        ADDCOLUMNS ( VALUES ( fRespostas[Categoria] ), "@n", [Respondentes], "@p", [% Obesidade] ),
        [@n] >= 30
    )
RETURN
    IF ( COUNTROWS ( _Categorias ) >= 2, ( MAXX ( _Categorias, [@p] ) - MINX ( _Categorias, [@p] ) ) * 100 )
```

### IMC Médio (Referência)

Formato: `0.0`

```dax
CALCULATE([IMC Médio], REMOVEFILTERS(fRespostas), REMOVEFILTERS(dFator))
```

### Maior Obesidade em

Categoria do fator com maior % de obesidade (entre categorias com 30+ respondentes).

Formato: texto

```dax
VAR _Categorias =
    FILTER (
        ADDCOLUMNS ( VALUES ( fRespostas[Categoria] ), "@n", [Respondentes], "@p", [% Obesidade] ),
        [@n] >= 30
    )
VAR _Top = TOPN ( 1, _Categorias, [@p], DESC, fRespostas[Categoria], ASC )
RETURN
    MAXX ( _Top, fRespostas[Categoria] & " (" & FORMAT ( [@p], "0%" ) & ")" )
```

### Menor Obesidade em

Categoria do fator com menor % de obesidade (entre categorias com 30+ respondentes).

Formato: texto

```dax
VAR _Categorias =
    FILTER (
        ADDCOLUMNS ( VALUES ( fRespostas[Categoria] ), "@n", [Respondentes], "@p", [% Obesidade] ),
        [@n] >= 30
    )
VAR _Top = TOPN ( 1, _Categorias, [@p], ASC, fRespostas[Categoria], ASC )
RETURN
    MAXX ( _Top, fRespostas[Categoria] & " (" & FORMAT ( [@p], "0%" ) & ")" )
```

### Δ IMC

Formato: `+0.0;-0.0;0.0`

```dax
VAR _Atual = [IMC Médio]
RETURN
    IF ( NOT ISBLANK ( _Atual ), _Atual - [IMC Médio (Referência)] )
```

### Δ Obesidade (p.p.)

Diferença, em pontos percentuais, entre o % de obesidade da categoria e a linha de base. Positivo indica mais obesidade que a referência.

Formato: `+0.0;-0.0;0.0`

```dax
VAR _Atual = [% Obesidade]
VAR _Ref = [% Obesidade (Referência)]
RETURN
    IF ( NOT ISBLANK ( _Atual ), ( _Atual - _Ref ) * 100 )
```


## 04 Indicadores de Hábito

### % Água Mais de 2 L

Respondentes que bebem mais de 2 L de água por dia (CH2O = 3).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Cód Água] = 3), [Respondentes])
```

### % Consome Álcool

Respondentes que consomem álcool com qualquer frequência (Às vezes, Frequentemente ou Sempre).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Cód Álcool] >= 1), [Respondentes])
```

### % Consumo Frequente de Calóricos

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Consumo Frequente de Calóricos] = "Sim"), [Respondentes])
```

### % Feminino

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Gênero] = "Feminino"), [Respondentes])
```

### % Fumantes

Equivale a Fumantes_Pct da V1.

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Fumante] = "Sim"), [Respondentes], 0)
```

### % Histórico Familiar

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Histórico Familiar] = "Sim"), [Respondentes])
```

### % Meio de Transporte Predominante

Formato: `0.0%;-0.0%;0.0%`

```dax
VAR _Modo = [Meio de Transporte Predominante]
RETURN
    DIVIDE ( CALCULATE ( [Respondentes], fRespondentes[Meio de Transporte] = _Modo ), [Respondentes] )
```

### % Monitora Calorias

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Monitora Calorias] = "Sim"), [Respondentes])
```

### % Obesidade | Atividade Moderada ou Alta

Atividade física moderada ou alta (FAF 2 ou 3).

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Cód Atividade Física] >= 2)
```

### % Obesidade | Com Histórico Familiar

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Histórico Familiar] = "Sim")
```

### % Obesidade | Consome Calóricos

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Consumo Frequente de Calóricos] = "Sim")
```

### % Obesidade | Histórico e Calóricos

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE ( [% Obesidade], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Sim" )
```

### % Obesidade | Histórico sem Calóricos

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE ( [% Obesidade], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Não" )
```

### % Obesidade | Histórico, Calóricos e Sem Atividade

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE ( [% Obesidade], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Sim", fRespondentes[Cód Atividade Física] = 0 )
```

### % Obesidade | Monitora Calorias

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Monitora Calorias] = "Sim")
```

### % Obesidade | Não Consome Calóricos

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Consumo Frequente de Calóricos] = "Não")
```

### % Obesidade | Não Monitora Calorias

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Monitora Calorias] = "Não")
```

### % Obesidade | Sem Atividade Física

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Cód Atividade Física] = 0)
```

### % Obesidade | Sem Histórico Familiar

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% Obesidade], fRespondentes[Histórico Familiar] = "Não")
```

### % Sem Atividade Física

Respondentes sem atividade física (FAF = 0).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Cód Atividade Física] = 0), [Respondentes])
```

### % Vegetais Sempre

Respondentes que comem vegetais "Sempre" (FCVC = 3).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Cód Vegetais] = 3), [Respondentes])
```

### Meio de Transporte Predominante

Meio de transporte com mais respondentes no contexto. Em caso de empate, retorna o primeiro em ordem alfabética. Equivale a Transporte_Mais_Utilizado da V1.

Formato: texto

```dax
VAR _Contagem =
    ADDCOLUMNS ( VALUES ( fRespondentes[Meio de Transporte] ), "@Qtd", [Respondentes] )
VAR _Top =
    TOPN ( 1, _Contagem, [@Qtd], DESC, fRespondentes[Meio de Transporte], ASC )
RETURN
    MAXX ( _Top, fRespondentes[Meio de Transporte] )
```


## 05 Perfil do Nível

### % na Categoria

Dentro do recorte atual (ex.: um nível de obesidade), participação de cada categoria no seu fator.

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE([Respondentes], CALCULATE([Respondentes], REMOVEFILTERS(fRespostas[Categoria], fRespostas[Ordem Categoria])))
```

### % na Categoria (Todos os Níveis)

A mesma participação calculada para todos os níveis de obesidade (base de comparação do drill-through).

Formato: `0.0%;-0.0%;0.0%`

```dax
CALCULATE([% na Categoria], REMOVEFILTERS(dNivelObesidade))
```

### Faixa de IMC

Formato: texto

```dax
FORMAT(MIN(fRespondentes[IMC]), "0.0") & " a " & FORMAT(MAX(fRespondentes[IMC]), "0.0")
```

### Δ Perfil vs Todos os Níveis (p.p.)

Formato: `+0.0;-0.0;0.0`

```dax
VAR _Nivel = [% na Categoria]
RETURN
    IF ( NOT ISBLANK ( _Nivel ), ( _Nivel - [% na Categoria (Todos os Níveis)] ) * 100 )
```


## 06 Textos Dinâmicos

### Aviso Tooltip

Formato: texto

```dax
IF ( [Respondentes] < 30, "Amostra pequena (n < 30): leia com cautela.", "Comparado a todos os respondentes do filtro atual." )
```

### Contexto do Filtro

Descreve a base e os filtros ativos de Gênero e Faixa Etária.

Formato: texto

```dax
VAR _Genero =
    IF ( ISFILTERED ( fRespondentes[Gênero] ), " · " & CONCATENATEX ( VALUES ( fRespondentes[Gênero] ), fRespondentes[Gênero], ", " ) )
VAR _Faixa =
    IF ( ISFILTERED ( fRespondentes[Faixa Etária] ), " · " & CONCATENATEX ( SUMMARIZE ( fRespondentes, fRespondentes[Faixa Etária], fRespondentes[Ordem Faixa Etária] ), fRespondentes[Faixa Etária], ", ", fRespondentes[Ordem Faixa Etária], ASC ) )
RETURN
    FORMAT ( [Respondentes], "#,0" ) & " respondentes" & _Genero & _Faixa
```

### Leitura do Fator

Leitura automática do fator selecionado: categoria com mais e com menos obesidade, distância e alerta de amostra.

Formato: texto

```dax
VAR _Fator = SELECTEDVALUE ( dFator[Fator] )
VAR _Ref = [% Obesidade (Referência)]
VAR _Maior = [Maior Obesidade em]
VAR _Menor = [Menor Obesidade em]
VAR _Amp = [Amplitude de Obesidade (p.p.)]
VAR _Pequenas =
    COUNTROWS ( FILTER ( ADDCOLUMNS ( VALUES ( fRespostas[Categoria] ), "@n", [Respondentes] ), [@n] < 30 ) )
RETURN
    IF (
        NOT ISBLANK ( _Fator ),
        "Em " & LOWER ( _Fator ) & ", a obesidade vai de " & _Menor & " a " & _Maior
            & ": diferença de " & FORMAT ( _Amp, "0" ) & " p.p. A linha de base do filtro é " & FORMAT ( _Ref, "0%" ) & "."
            & IF ( _Pequenas > 0, " " & _Pequenas & " categoria(s) com menos de 30 respondentes ficaram fora da comparação.", "" )
    )
```

### Nível Selecionado

Formato: texto

```dax
SELECTEDVALUE(dNivelObesidade[Nível de Obesidade], "Vários níveis")
```

### Pergunta Tooltip Fator

Formato: texto

```dax
SELECTEDVALUE ( dFator[Código Original] ) & " · " & SELECTEDVALUE ( dFator[Pergunta Original] )
```

### Sub KPI Álcool

Formato: texto

```dax
"Com qualquer frequência"
```

### Sub KPI Calóricos

Formato: texto

```dax
"Obesidade: " & FORMAT([% Obesidade | Consome Calóricos], "0%") & " sim × " & FORMAT([% Obesidade | Não Consome Calóricos], "0%") & " não"
```

### Sub KPI Excesso de Peso

Formato: texto

```dax
"Sobrepeso + obesidade"
```

### Sub KPI Filtros

Subtítulo do KPI de respondentes nas páginas de fator: descreve os filtros ativos.

Formato: texto

```dax
VAR _G = IF ( ISFILTERED ( fRespondentes[Gênero] ), CONCATENATEX ( VALUES ( fRespondentes[Gênero] ), fRespondentes[Gênero], ", " ) )
VAR _F = IF ( ISFILTERED ( fRespondentes[Faixa Etária] ), CONCATENATEX ( VALUES ( fRespondentes[Faixa Etária] ), fRespondentes[Faixa Etária], ", " ) )
VAR _Partes = FILTER ( { _G, _F }, NOT ISBLANK ( [Value] ) )
RETURN
    IF ( COUNTROWS ( _Partes ) = 0, "Base completa · sem filtros", "Filtro: " & CONCATENATEX ( _Partes, [Value], " · " ) )
```

### Sub KPI Fumantes

Formato: texto

```dax
FORMAT(CALCULATE([Respondentes], fRespondentes[Fumante] = "Sim"), "#,0") & " pessoas · grupo pequeno"
```

### Sub KPI Histórico

Formato: texto

```dax
"Obesidade: " & FORMAT([% Obesidade | Com Histórico Familiar], "0%") & " com × " & FORMAT([% Obesidade | Sem Histórico Familiar], "0%") & " sem"
```

### Sub KPI IMC

Formato: texto

```dax
"Mediana " & FORMAT([IMC Mediano], "0.0")
```

### Sub KPI IMC Nível

Formato: texto

```dax
"Faixa " & [Faixa de IMC]
```

### Sub KPI Monitora

Formato: texto

```dax
"Obesidade: " & FORMAT([% Obesidade | Monitora Calorias], "0%") & " sim × " & FORMAT([% Obesidade | Não Monitora Calorias], "0%") & " não"
```

### Sub KPI Obesidade

Formato: texto

```dax
"Tipos I a III · " & FORMAT([Respondentes com Obesidade], "#,0") & " pessoas"
```

### Sub KPI Refeições

Formato: texto

```dax
"Média · escala de 1 a 4"
```

### Sub KPI Respondentes

Formato: texto

```dax
"Idade média " & FORMAT([Idade Média], "0") & " · " & FORMAT([% Feminino], "0%") & " mulheres"
```

### Sub KPI Sem Atividade

Formato: texto

```dax
"Obesidade: " & FORMAT([% Obesidade | Sem Atividade Física], "0%") & " × " & FORMAT([% Obesidade | Atividade Moderada ou Alta], "0%") & " ativos"
```

### Sub KPI Transporte

Formato: texto

```dax
FORMAT([% Meio de Transporte Predominante], "0%") & " dos respondentes"
```

### Sub KPI Vegetais

Formato: texto

```dax
"Responderam “sempre”"
```

### Sub n Histórico e Calóricos

Formato: texto

```dax
"n = " & FORMAT ( CALCULATE ( [Respondentes], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Sim" ), "#,0" ) & " respondentes"
```

### Sub n Histórico sem Calóricos

Formato: texto

```dax
"n = " & FORMAT ( CALCULATE ( [Respondentes], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Não" ), "#,0" ) & " respondentes"
```

### Sub n Histórico, Calóricos e Sem Atividade

Formato: texto

```dax
"n = " & FORMAT ( CALCULATE ( [Respondentes], fRespondentes[Histórico Familiar] = "Sim", fRespondentes[Consumo Frequente de Calóricos] = "Sim", fRespondentes[Cód Atividade Física] = 0 ), "#,0" ) & " respondentes"
```

### Sub n Sem Histórico

Formato: texto

```dax
"n = " & FORMAT ( CALCULATE ( [Respondentes], fRespondentes[Histórico Familiar] = "Não" ), "#,0" ) & " respondentes"
```

### Subtítulo Pergunta

Formato: texto

```dax
VAR _Codigo = SELECTEDVALUE ( dFator[Código Original] )
VAR _Pergunta = SELECTEDVALUE ( dFator[Pergunta Original] )
RETURN
    IF ( NOT ISBLANK ( _Pergunta ), "Pergunta original (" & _Codigo & "): " & _Pergunta )
```

### Subtítulo Referência

Formato: texto

```dax
"Linha de base do filtro: " & FORMAT([% Obesidade (Referência)], "0.0%") & " em obesidade. Escuras: 2 p.p. ou mais acima; claras: 2 p.p. ou mais abaixo; cinza-claro: menos de 30 respondentes."
```

### Título Composição

Formato: texto

```dax
"Composição por grupo de peso · " & SELECTEDVALUE(dFator[Fator], "selecione um fator")
```

### Título Fator

Formato: texto

```dax
"% em obesidade por categoria · " & SELECTEDVALUE(dFator[Fator], "selecione um fator")
```

### Título Perfil

Formato: texto

```dax
"Perfil do nível · " & SELECTEDVALUE(dNivelObesidade[Nível de Obesidade], "todos os níveis")
```

### Título Tooltip Categoria

Formato: texto

```dax
SELECTEDVALUE ( dFator[Fator] ) & " · " & SELECTEDVALUE ( fRespostas[Categoria] )
```

### Título Tooltip Célula

Formato: texto

```dax
SELECTEDVALUE ( fRespostas[Categoria] ) & " · " & SELECTEDVALUE ( dNivelObesidade[Nível de Obesidade] )
```

### Título Tooltip Combinação

Formato: texto

```dax
VAR _H = SELECTEDVALUE ( fRespondentes[Grupo Histórico] )
VAR _C = SELECTEDVALUE ( fRespondentes[Grupo Calóricos] )
VAR _A = SELECTEDVALUE ( fRespondentes[Atividade Física] )
VAR _Partes = FILTER ( { _H, _C, IF ( NOT ISBLANK ( _A ), "atividade " & LOWER ( _A ) ) }, NOT ISBLANK ( [Value] ) )
RETURN
    CONCATENATEX ( _Partes, [Value], " · " )
```

### Título Tooltip Fator

Formato: texto

```dax
SELECTEDVALUE ( dFator[Fator] )
```

### Título Tooltip Recorte

Título do tooltip genérico: descreve o recorte sob o mouse (nível ou grupo, faixa de IMC, gênero, faixa etária, histórico).

Formato: texto

```dax
VAR _N = IF ( HASONEVALUE ( dNivelObesidade[Nível de Obesidade] ), SELECTEDVALUE ( dNivelObesidade[Nível de Obesidade] ), SELECTEDVALUE ( dNivelObesidade[Grupo de Peso] ) )
VAR _I = IF ( HASONEVALUE ( fRespondentes[Faixa de IMC] ), "IMC " & SELECTEDVALUE ( fRespondentes[Faixa de IMC] ) & " a " & ( SELECTEDVALUE ( fRespondentes[Faixa de IMC] ) + 1 ) )
VAR _G = SELECTEDVALUE ( fRespondentes[Gênero] )
VAR _F = IF ( HASONEVALUE ( fRespondentes[Faixa Etária] ), "idade " & SELECTEDVALUE ( fRespondentes[Faixa Etária] ) )
VAR _H = IF ( HASONEVALUE ( fRespondentes[Histórico Familiar] ), IF ( SELECTEDVALUE ( fRespondentes[Histórico Familiar] ) = "Sim", "com histórico familiar", "sem histórico familiar" ) )
VAR _Partes = FILTER ( { _N, _I, _G, _F, _H }, NOT ISBLANK ( [Value] ) )
RETURN
    IF ( COUNTROWS ( _Partes ) = 0, "Todos os respondentes", CONCATENATEX ( _Partes, [Value], " · " ) )
```

### Δ Obesidade (texto)

Formato: texto

```dax
VAR _D = [Δ Obesidade (p.p.)]
RETURN
    IF ( NOT ISBLANK ( _D ), FORMAT ( _D, "+0.0;-0.0;0.0" ) & " p.p." )
```


## 07 Formatação

### Cor Calor Obesidade

Escala sequencial terracota para % de obesidade em matrizes.

Formato: texto

```dax
VAR _P = [% Obesidade (n ≥ 30)]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _P ), "#FFFFFF", _P < 0.10, "#F3F7F7", _P < 0.25, "#DCE8E8", _P < 0.40, "#BFD5D6", _P < 0.55, "#7AA6A9", _P < 0.65, "#3A787D", "#163E44" )
```

### Cor Calor Participação

Escala sequencial verde-petróleo para a matriz Categoria x Nível.

Formato: texto

```dax
VAR _P = [% da Categoria no Nível (n ≥ 30)]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _P ), "#FFFFFF", _P < 0.05, "#F3F7F7", _P < 0.10, "#DCE8E8", _P < 0.20, "#BFD5D6", _P < 0.30, "#7AA6A9", _P < 0.45, "#3A787D", "#163E44" )
```

### Cor Gênero

Cor fixa por gênero nos tooltips (identidade, não magnitude).

Formato: texto

```dax
IF ( SELECTEDVALUE ( fRespondentes[Gênero] ) = "Feminino", "#163E44", "#7AA6A9" )
```

### Cor Grupo de Peso

Cor do grupo de peso do nível no contexto (formatação condicional de barras).

Formato: texto

```dax
SELECTEDVALUE(dNivelObesidade[Cor Grupo], "#7AA6A9")
```

### Cor Texto Calor Obesidade

Formato: texto

```dax
IF ( [% Obesidade (n ≥ 30)] >= 0.55, "#FFFFFF", "#14272E" )
```

### Cor Texto Calor Participação

Formato: texto

```dax
IF ( [% da Categoria no Nível (n ≥ 30)] >= 0.30, "#FFFFFF", "#14272E" )
```

### Cor Δ Obesidade

Terracota se a categoria está 2 p.p. ou mais acima da referência, verde-petróleo se 2 p.p. ou mais abaixo, cinza no intervalo neutro.

Formato: texto

```dax
VAR _D = [Δ Obesidade (p.p.)]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _D ), "#A7B4B8", [Respondentes] < 30, "#DDE3E6", _D >= 2, "#163E44", _D <= -2, "#BFD5D6", "#A7B4B8" )
```

### Cor Δ Perfil

Formato: texto

```dax
VAR _D = [Δ Perfil vs Todos os Níveis (p.p.)]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _D ), "#7C8A91", _D >= 5, "#163E44", _D <= -5, "#8A9AA0", "#55666E" )
```

### Cor Δ Texto

Cor de texto da diferença vs. linha de base (escuro acima, cinza abaixo).

Formato: texto

```dax
VAR _D = [Δ Obesidade (p.p.)]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _D ), "#7C8A91", _D >= 2, "#163E44", _D <= -2, "#7C8A91", "#55666E" )
```

### SVG Amplitude

Barra horizontal em SVG proporcional à amplitude (escala fixa de 0 a 60 p.p.) para a tabela de ranking de fatores.

Formato: texto · categoria de dados: ImageUrl

```dax
VAR _A = [Amplitude de Obesidade (p.p.)]
VAR _Largura = MIN ( _A, 60 ) / 60 * 116
RETURN
    IF (
        NOT ISBLANK ( _A ),
        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='20' viewBox='0 0 120 20'>"
            & "<rect x='2' y='6' width='116' height='8' rx='4' fill='%23EEF1F3'/>"
            & "<rect x='2' y='6' width='" & FORMAT ( MAX ( _Largura, 2 ), "0.0", "en-US" ) & "' height='8' rx='4' fill='%23163E44'/></svg>"
    )
```


## 08 Qualidade dos Dados

### % Registros com Valores Fracionados

Participação de registros cuja idade ou escala ordinal veio fracionada na origem (indício de geração sintética).

Formato: `0.0%;-0.0%;0.0%`

```dax
DIVIDE(CALCULATE([Respondentes], fRespondentes[Valores Fracionados na Origem] = TRUE()), [Respondentes])
```

### % Rótulo Consistente com IMC (adultos)

Entre adultos (18+), participação dos registros cujo rótulo "Nível de Obesidade" coincide com a classe de IMC da OMS calculada a partir de peso e altura.

Formato: `0.0%;-0.0%;0.0%`

```dax
VAR _Adultos = FILTER ( fRespondentes, fRespondentes[Idade] >= 18 )
VAR _Consistentes =
    COUNTROWS ( FILTER ( _Adultos, fRespondentes[Classe IMC (OMS)] = RELATED ( dNivelObesidade[Classe OMS Equivalente] ) ) )
RETURN
    DIVIDE ( _Consistentes, COUNTROWS ( _Adultos ) )
```

### Respondentes Menores de 18

Formato: `#,0`

```dax
CALCULATE([Respondentes], fRespondentes[Idade] < 18)
```

