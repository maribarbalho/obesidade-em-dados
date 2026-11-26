"""Gera a camada de relatório (PBIR) e as telas de fundo do projeto Obesidade em Dados.

Uso:  py -I ferramentas/gerar_relatorio.py
1. Recria "Obesidade em Dados.Report/definition" (páginas, visuais, formatação).
2. Escreve ferramentas/layout_fundos.json com os cards, ícones e textos de cada fundo, no MESMO grid dos visuais.
3. Chama ferramentas/renderizar_fundos.ps1, que desenha os PNG (2x) em StaticResources/RegisteredResources.

Depois de editar o relatório no Power BI Desktop, NÃO rode o script de novo sem versionar as alterações:
ele sobrescreve a pasta definition.
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REPORT = RAIZ / "Obesidade em Dados.Report"
DEF = REPORT / "definition"
RES = REPORT / "StaticResources" / "RegisteredResources"
TEMA_ORIGEM = RAIZ / "tema" / "ObesidadeInsight.json"
SPEC_FUNDOS = Path(__file__).resolve().parent / "layout_fundos.json"
FOTO = Path(__file__).resolve().parent / "assets" / "foto-mariana.jpg"
FOTO_RECORTE = [530, 400, 580]  # centro x, centro y e lado (px) do recorte quadrado da foto original
URL_PORTFOLIO = "https://maribarbalho.github.io/"
URL_LINKEDIN = "https://www.linkedin.com/in/mariana-barbalho-619254202"

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
VC = f"{SCHEMA}/visualContainer/2.14.0/schema.json"
PAGE = f"{SCHEMA}/page/2.1.0/schema.json"

W, H = 1440, 810
SIDEBAR = 208
X0 = 228                 # início da área de conteúdo
CW = W - X0 - 24         # largura útil (1188)
GAP = 16
M = "_Medidas"

# Design system -------------------------------------------------------------
INK, INK2, MUTED = "#14272E", "#55666E", "#7C8A91"
BRAND, BRAND_TINT, LINE, CANVAS, WHITE = "#245F64", "#E5EEEE", "#E4E9EC", "#F2F5F6", "#FFFFFF"
CELL = "#F2F6F6"
GRUPOS = {"Abaixo do peso": "#BFD5D6", "Peso normal": "#7AA6A9", "Sobrepeso": "#3A787D", "Obesidade": "#163E44"}
GENERO = {"Feminino": "#163E44", "Masculino": "#7AA6A9"}


def texto_sobre(hexcor):
    """Cor de texto legível sobre um preenchimento (tinta em tons claros, branco em escuros)."""
    r, g, b_ = (int(hexcor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return INK if 0.2126 * r + 0.7152 * g + 0.0722 * b_ > 0.45 else WHITE
HEADER = {"c1": "#0E2A2E", "c2": "#1D4C52"}

NAV = [("Visão Geral", "F0E2"), ("Hábitos Alimentares", "forkknife"), ("Estilo de Vida", "E805"),
       ("Fatores Combinados", "E81E"), ("Insights", "EA80"), ("Sobre os Dados", "E946")]


# Helpers de expressão ------------------------------------------------------
def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def s(t):
    return lit("'" + str(t).replace("'", "''") + "'")


def b(x):
    return lit("true" if x else "false")


def d(x):
    return lit(f"{x}D")


def L(x):
    return lit(f"{x}L")


def color(h):
    return {"solid": {"color": s(h)}}


def mref(name, ent=M):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": name}}


def cref(ent, col):
    return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": col}}


def mexpr(name):
    return {"expr": mref(name)}


def fx_color(name):
    return {"solid": {"color": {"expr": mref(name)}}}


def qref(field):
    k = "Measure" if "Measure" in field else "Column"
    return f"{field[k]['Expression']['SourceRef']['Entity']}.{field[k]['Property']}"


def proj(field, display=None, active=False):
    k = "Measure" if "Measure" in field else "Column"
    p = {"field": field, "queryRef": qref(field), "nativeQueryRef": display or field[k]["Property"]}
    if display:
        p["displayName"] = display
    if active:
        p["active"] = True
    return p


def uid(*parts):
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:20]


def in_filter(ent, col, values, alias="t"):
    return {
        "Version": 2,
        "From": [{"Name": alias, "Entity": ent, "Type": 0}],
        "Where": [{"Condition": {"In": {
            "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": col}}],
            "Values": [[{"Literal": {"Value": "'" + v + "'"}}] for v in values],
        }}}],
    }


def series_selector(ent, col, value):
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": cref(ent, col), "Right": {"Literal": {"Value": "'" + value + "'"}}}}}]}


WILDCARD = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}


# Página --------------------------------------------------------------------
class Pagina:
    def __init__(self, chave, titulo, w=W, h=H, nav=None, tooltip=False, **extra):
        self.id = uid("page", chave)
        self.chave = chave
        self.titulo = titulo
        self.w, self.h = w, h
        self.extra = extra
        self.visuais = []
        self.z = 1000
        self.fundo = f"fundo_{chave}.png"
        self.bg = {"file": self.fundo, "w": w, "h": h, "canvas": WHITE if tooltip else CANVAS, "cards": [], "texts": [], "badges": []}
        if nav is not None:
            self.bg["sidebar"] = {"w": SIDEBAR, "active": nav, "y0": 116, "step": 46, "foto": str(FOTO), "crop": FOTO_RECORTE,
                                  "items": [{"label": l, "glyph": g} for l, g in NAV]}

    def add(self, nome, vtype, x, y, w, h, query=None, objects=None, vco=None, filters=None, extra_visual=None):
        self.z += 100
        visual = {"visualType": vtype}
        if query:
            visual["query"] = query
        if objects:
            visual["objects"] = objects
        if vco:
            visual["visualContainerObjects"] = vco
        visual["drillFilterOtherVisuals"] = True
        if extra_visual:
            visual.update(extra_visual)
        c = {"$schema": VC, "name": uid(self.chave, nome),
             "position": {"x": round(x, 1), "y": round(y, 1), "z": self.z, "height": round(h, 1), "width": round(w, 1), "tabOrder": self.z},
             "visual": visual}
        if filters:
            c["filterConfig"] = {"filters": filters}
        self.visuais.append(c)
        return c

    # elementos de fundo
    def card(self, x, y, w, h, **kw):
        c = {"x": x, "y": y, "w": w, "h": h, "r": kw.pop("r", 14), "shadow": kw.pop("shadow", True), "border": kw.pop("border", LINE)}
        c.update(kw)
        self.bg["cards"].append(c)
        return c

    def texto(self, x, y, w, texto, size=9, cor=INK2, bold=False, align="left"):
        self.bg["texts"].append({"x": x, "y": y, "w": w, "text": texto, "size": size, "color": cor, "bold": bold, "align": align})

    def badge(self, x, y, n, dia=30, fill=BRAND):
        self.bg["badges"].append({"x": x, "y": y, "d": dia, "text": str(n), "fill": fill, "color": WHITE})


# Formatação de contêiner -----------------------------------------------------
def limpo(titulo=None, medida=None, sub=None, sub_medida=None, header=True, pad=(6, 6, 8, 8)):
    out = {
        "background": [{"properties": {"show": b(False)}}],
        "border": [{"properties": {"show": b(False)}}],
        "dropShadow": [{"properties": {"show": b(False)}}],
        "padding": [{"properties": {"top": d(pad[0]), "bottom": d(pad[1]), "left": d(pad[2]), "right": d(pad[3])}}],
        "visualHeader": [{"properties": {"show": b(header)}}],
    }
    if titulo is None and medida is None:
        out["title"] = [{"properties": {"show": b(False)}}]
    else:
        out["title"] = [{"properties": {"show": b(True), "text": mexpr(medida) if medida else s(titulo)}}]
        if titulo:
            out["general"] = [{"properties": {"altText": s(titulo + (". " + sub if sub else ""))}}]
    if sub or sub_medida:
        out["subTitle"] = [{"properties": {"show": b(True), "text": mexpr(sub_medida) if sub_medida else s(sub)}}]
    else:
        out["subTitle"] = [{"properties": {"show": b(False)}}]
    return out


def run(texto, size=10, cor=INK, bold=False):
    return {"value": texto, "textStyle": {"fontFamily": "Segoe UI Semibold" if bold else "Segoe UI", "fontSize": f"{size}pt", "color": cor}}


def par(*runs, align="left"):
    return {"textRuns": list(runs), "horizontalTextAlignment": align}


def textbox(pg, nome, x, y, w, h, paragrafos):
    return pg.add(nome, "textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": paragrafos}}]},
                  vco=limpo(header=False, pad=(0, 0, 0, 0)))


def card_visual(pg, nome, x, y, w, h, medida, rotulo=None, sub_medida=None, sub=None, valor=20, cor_valor=INK, cor_fx=None,
                rotulo_cor=INK2, rotulo_size=8, wrap=False, valor_fonte="Segoe UI Semibold", tooltip_page=None):
    labels = {"fontSize": d(valor), "fontFamily": s(valor_fonte)}
    labels["color"] = fx_color(cor_fx) if cor_fx else color(cor_valor)
    objs = {"labels": [{"properties": labels}], "categoryLabels": [{"properties": {"show": b(False)}}]}
    if wrap:
        objs["wordWrap"] = [{"properties": {"show": b(True)}}]
    vco = limpo(rotulo, sub=sub, sub_medida=sub_medida, header=False, pad=(4, 2, 4, 4))
    if rotulo:
        vco["title"][0]["properties"].update({"fontSize": d(rotulo_size), "fontColor": color(rotulo_cor), "fontFamily": s("Segoe UI Semibold"), "alignment": s("center")})
    if sub or sub_medida:
        vco["subTitle"][0]["properties"].update({"fontSize": d(8), "fontColor": color(INK2), "alignment": s("center")})
    if tooltip_page:
        vco["visualTooltip"] = tooltip_vco(tooltip_page)
    return pg.add(nome, "card", x, y, w, h, query={"queryState": {"Values": {"projections": [proj(mref(medida))]}}},
                  objects=objs, vco=vco)


def celula_valor(pg, nome, x, y, w, h, medida, rotulo, sub_medida=None, sub=None, valor=19, cor_fx=None, cor_valor=INK, tooltip_page=None):
    """Rótulo desenhado no fundo + valor e subtítulo em visuais separados (nada é cortado)."""
    pg.texto(x, y + 2, w, rotulo, 7.5, INK2, True, "center")
    vh = valor * 1.9
    card_visual(pg, nome, x, y + 15, w, vh, medida, valor=valor, cor_fx=cor_fx, cor_valor=cor_valor, tooltip_page=tooltip_page)
    if sub_medida:
        card_visual(pg, nome + "_sub", x, y + 15 + vh - 2, w, 30, sub_medida, valor=7.5, valor_fonte="Segoe UI", cor_valor=INK2, wrap=True)
    elif sub:
        pg.texto(x, y + 17 + vh, w, sub, 7.5, INK2, False, "center")


def kpi(pg, nome, x, y, w, h, medida, rotulo, glifo, sub_medida=None, sub=None, tooltip_page=None):
    pg.card(x, y, w, h, icon={"glyph": glifo, "bg": BRAND_TINT, "color": BRAND, "tile": 42, "size": 14})
    valor = 11 if medida == "Meio de Transporte Predominante" else 19
    celula_valor(pg, nome, x + 64, y + 10, w - 72, h - 14, medida, rotulo, sub_medida=sub_medida, sub=sub, valor=valor, tooltip_page=tooltip_page)


def linha_kpis(pg, specs, y=100, h=92, tooltip_page=None):
    n = len(specs)
    w = (CW - GAP * (n - 1)) / n
    for i, sp in enumerate(specs):
        medida, rotulo, glifo, sub_m = sp
        kpi(pg, f"kpi_{i}", X0 + i * (w + GAP), y, w, h, medida, rotulo, glifo, sub_medida=sub_m, tooltip_page=tooltip_page)


def botao(pg, nome, x, y, w, h, texto, tipo, destino=None, primario=False):
    link = {"show": b(True), "type": s(tipo)}
    if destino:
        link["navigationSection"] = s(destino)
    vco = limpo(header=False, pad=(0, 0, 0, 0))
    vco["visualLink"] = [{"properties": link}]
    fg, bg_, hov = (WHITE, BRAND, "#0B5558") if primario else (BRAND, WHITE, BRAND_TINT)
    return pg.add(nome, "actionButton", x, y, w, h, objects={
        "icon": [{"properties": {"show": b(False)}}],
        "text": [{"properties": {"show": b(True)}},
                 {"properties": {"text": s(texto), "fontColor": color(fg), "fontSize": d(9), "fontFamily": s("Segoe UI Semibold"), "horizontalAlignment": s("center")}, "selector": {"id": "default"}}],
        "fill": [{"properties": {"show": b(True)}},
                 {"properties": {"fillColor": color(bg_), "transparency": d(0)}, "selector": {"id": "default"}},
                 {"properties": {"fillColor": color(hov), "transparency": d(0)}, "selector": {"id": "hover"}}],
        "outline": [{"properties": {"show": b(not primario)}},
                    {"properties": {"lineColor": color(LINE), "weight": d(1)}, "selector": {"id": "default"}}],
        "shape": [{"properties": {"tileShape": s("rectangleRounded"), "roundEdge": L(8)}}],
    }, vco=vco)


def botao_nav(pg, nome, x, y, w, h, destino):
    """Botão transparente sobre o item do menu desenhado no fundo."""
    vco = limpo(header=False, pad=(0, 0, 0, 0))
    vco["visualLink"] = [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(destino)}}]
    return pg.add(nome, "actionButton", x, y, w, h, objects={
        "icon": [{"properties": {"show": b(False)}}],
        "text": [{"properties": {"show": b(False)}}],
        "fill": [{"properties": {"show": b(True)}},
                 {"properties": {"fillColor": color(WHITE), "transparency": d(100)}, "selector": {"id": "default"}},
                 {"properties": {"fillColor": color(WHITE), "transparency": d(90)}, "selector": {"id": "hover"}},
                 {"properties": {"fillColor": color(WHITE), "transparency": d(85)}, "selector": {"id": "selected"}}],
        "outline": [{"properties": {"show": b(False)}}],
        "shape": [{"properties": {"tileShape": s("rectangleRounded"), "roundEdge": L(10)}}],
    }, vco=vco)


def botao_web(pg, nome, x, y, w, h, url, dica):
    """Área clicável transparente com link externo (Ctrl+clique no Desktop; clique simples no Serviço)."""
    vco = limpo(header=False, pad=(0, 0, 0, 0))
    vco["visualLink"] = [{"properties": {"show": b(True), "type": s("WebUrl"), "webUrl": s(url), "tooltip": s(dica)}}]
    return pg.add(nome, "actionButton", x, y, w, h, objects={
        "icon": [{"properties": {"show": b(False)}}],
        "text": [{"properties": {"show": b(False)}}],
        "fill": [{"properties": {"show": b(True)}},
                 {"properties": {"fillColor": color(WHITE), "transparency": d(100)}, "selector": {"id": "default"}},
                 {"properties": {"fillColor": color(WHITE), "transparency": d(92)}, "selector": {"id": "hover"}}],
        "outline": [{"properties": {"show": b(False)}}],
        "shape": [{"properties": {"tileShape": s("rectangleRounded"), "roundEdge": L(10)}}],
    }, vco=vco)


def slicer(pg, nome, x, y, w, h, field, rotulo, sync=None, horizontal=False, selecao=None, filtros=None, single=False, contorno=False):
    objs = {
        "data": [{"properties": {"mode": s("Basic" if horizontal else "Dropdown")}}],
        "header": [{"properties": {"show": b(not horizontal), "text": s(rotulo), "fontColor": color(INK2), "textSize": d(8), "fontFamily": s("Segoe UI Semibold")}}],
        "general": [{"properties": {"orientation": d(1 if horizontal else 0), "outlineColor": color(LINE)}}],
        "items": [{"properties": {"fontColor": color(BRAND if horizontal else INK), "textSize": d(9.5 if contorno else 9), "background": color(WHITE),
                                  "fontFamily": s("Segoe UI Semibold" if contorno else "Segoe UI"),
                                  "outline": s("Frame" if (contorno or not horizontal) else "None"), "outlineColor": color(LINE)}}],
    }
    if single:
        objs["selection"] = [{"properties": {"singleSelect": b(True), "strictSingleSelect": b(True)}}]
    if selecao:
        ent = field["Column"]["Expression"]["SourceRef"]["Entity"]
        objs["general"][0]["properties"]["filter"] = {"filter": in_filter(ent, field["Column"]["Property"], selecao, "s")}
    extra = {"syncGroup": {"groupName": sync, "fieldChanges": True, "filterChanges": True}} if sync else None
    return pg.add(nome, "slicer", x, y, w, h, query={"queryState": {"Values": {"projections": [proj(field, active=True)]}}},
                  objects=objs, vco=limpo(header=False, pad=(0, 0, 0, 0)), filters=filtros, extra_visual=extra)


def filtro_visual(nome, ent, col, valores):
    return {"name": uid("f", nome), "field": cref(ent, col), "type": "Categorical", "filter": in_filter(ent, col, valores, "f")}


def tooltip_vco(pagina):
    return [{"properties": {"show": b(True), "type": s("Canvas"), "section": s(pagina.id)}}]


def eixos(categoria=True, rotulos=True, valor_eixo=False):
    return {
        "categoryAxis": [{"properties": {"show": b(categoria), "showAxisTitle": b(False), "labelColor": color(INK2), "fontSize": d(9)}}],
        "valueAxis": [{"properties": {"show": b(valor_eixo), "showAxisTitle": b(False), "gridlineShow": b(valor_eixo), "labelColor": color(MUTED), "fontSize": d(8)}}],
        "labels": [{"properties": {"show": b(rotulos), "color": color(INK), "fontSize": d(9)}}],
    }


def barras(pg, nome, x, y, w, h, cat_field, medida, titulo=None, titulo_m=None, sub=None, sub_m=None, cor_medida=None, cor_fixa=None,
           vtype="clusteredBarChart", tooltips=(), tooltip_page=None, sort_cat=True):
    qs = {"Category": {"projections": [proj(cat_field, active=True)]}, "Y": {"projections": [proj(mref(medida))]}}
    if tooltips:
        qs["Tooltips"] = {"projections": [proj(mref(t)) for t in tooltips]}
    query = {"queryState": qs}
    if sort_cat:
        query["sortDefinition"] = {"sort": [{"field": cat_field, "direction": "Ascending"}], "isDefaultSort": True}
    objs = eixos()
    objs["labels"][0]["properties"]["labelPosition"] = s("OutsideEnd")
    if cor_medida:
        objs["dataPoint"] = [{"properties": {"fill": fx_color(cor_medida)}, "selector": WILDCARD}]
    elif cor_fixa:
        objs["dataPoint"] = [{"properties": {"fill": color(cor_fixa)}}]
    vco = limpo(titulo, medida=titulo_m, sub=sub, sub_medida=sub_m)
    if tooltip_page:
        vco["visualTooltip"] = tooltip_vco(tooltip_page)
    return pg.add(nome, vtype, x, y, w, h, query=query, objects=objs, vco=vco)


def empilhado(pg, nome, x, y, w, h, cat_field, serie_ent, serie_col, cores, titulo=None, titulo_m=None, sub=None, sub_m=None,
              vtype="hundredPercentStackedBarChart", rotulos=True, legenda=True, tooltip_page=None, medida="Respondentes", cat=True):
    qs = {"Series": {"projections": [proj(cref(serie_ent, serie_col))]}, "Y": {"projections": [proj(mref(medida))]}}
    query = {"queryState": qs}
    if cat_field is not None:
        qs["Category"] = {"projections": [proj(cat_field, active=True)]}
        query["sortDefinition"] = {"sort": [{"field": cat_field, "direction": "Ascending"}], "isDefaultSort": True}
    objs = eixos(categoria=cat, rotulos=rotulos)
    # rótulos desligados: na escala monocromática o Power BI não aplica cor de rótulo por série;
    # os valores exatos ficam nos tooltips desenhados
    objs["labels"] = [{"properties": {"show": b(False)}}]
    objs["legend"] = [{"properties": {"show": b(legenda), "position": s("Top"), "showTitle": b(False), "fontSize": d(8)}}]
    objs["dataPoint"] = [{"properties": {"fill": color(c)}, "selector": series_selector(serie_ent, serie_col, g)} for g, c in cores.items()]
    if not cat:
        objs["categoryAxis"][0]["properties"]["innerPadding"] = d(5)
    vco = limpo(titulo, medida=titulo_m, sub=sub, sub_medida=sub_m)
    if not cat:
        vco["padding"] = [{"properties": {"top": d(0), "bottom": d(0), "left": d(2), "right": d(2)}}]
    if tooltip_page:
        vco["visualTooltip"] = tooltip_vco(tooltip_page)
    return pg.add(nome, vtype, x, y, w, h, query=query, objects=objs, vco=vco)


def tabela(pg, nome, x, y, w, h, colunas, titulo=None, titulo_m=None, sub=None, sort=None, formatos=None, larguras=None, imagem=False, tooltip_page=None, sem_quebra=False):
    query = {"queryState": {"Values": {"projections": [proj(f, disp) for f, disp in colunas]}}}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
    objs = {}
    if formatos:
        objs["values"] = formatos
    if larguras:
        objs["columnWidth"] = [{"properties": {"value": d(v)}, "selector": {"metadata": k}} for k, v in larguras.items()]
    if sem_quebra:
        objs.setdefault("values", []).append({"properties": {"wordWrap": b(False)}})
    if imagem:
        objs["grid"] = [{"properties": {"imageHeight": d(14), "imageWidth": d(90), "rowPadding": d(5)}}]
    vco = limpo(titulo, medida=titulo_m, sub=sub)
    if tooltip_page:
        vco["visualTooltip"] = tooltip_vco(tooltip_page)
    return pg.add(nome, "tableEx", x, y, w, h, query=query, objects=objs or None, vco=vco)


def matriz_calor(pg, nome, x, y, w, h, linhas, coluna, medida, cor_fundo, cor_texto, titulo=None, sub=None, tooltip_page=None, tooltips=(), largura_col=None, nome_linha=None, espaco=8, fonte=11):
    qs = {"Rows": {"projections": [proj(f, nome_linha if i == 0 else None, active=True) for i, f in enumerate(linhas)]},
          "Columns": {"projections": [proj(coluna, active=True)]},
          "Values": {"projections": [proj(mref(medida))]}}
    if tooltips:
        qs["Tooltips"] = {"projections": [proj(mref(t)) for t in tooltips]}
    qmeas = qref(mref(medida))
    objs = {
        "values": [
            {"properties": {"backColor": fx_color(cor_fundo)}, "selector": {**WILDCARD, "metadata": qmeas}},
            {"properties": {"fontColor": fx_color(cor_texto)}, "selector": {**WILDCARD, "metadata": qmeas}},
            {"properties": {"fontSize": d(fonte), "fontFamily": s("Segoe UI Semibold")}},
        ],
        "subTotals": [{"properties": {"rowSubtotals": b(False), "columnSubtotals": b(False)}}],
        "rowTotal": [{"properties": {"show": b(False)}}],
        "columnTotal": [{"properties": {"show": b(False)}}],
        "grid": [{"properties": {"gridVertical": b(True), "gridVerticalColor": color(WHITE), "gridVerticalWeight": d(3),
                                 "gridHorizontal": b(True), "gridHorizontalColor": color(WHITE), "gridHorizontalWeight": d(3), "rowPadding": d(espaco)}}],
        "columnHeaders": [{"properties": {"alignment": s("Center"), "fontColor": color(INK2), "fontSize": d(9), "wordWrap": b(True)}}],
        "rowHeaders": [{"properties": {"fontColor": color(INK), "fontSize": d(9), "stepped": b(True)}}],
        "columnFormatting": [{"properties": {"alignment": s("Center")}, "selector": {"metadata": qmeas}}],
    }
    if largura_col:
        objs["columnWidth"] = [{"properties": {"value": d(largura_col)}, "selector": {"metadata": qmeas}}]
    vco = limpo(titulo, sub=sub)
    if tooltip_page:
        vco["visualTooltip"] = tooltip_vco(tooltip_page)
    return pg.add(nome, "pivotTable", x, y, w, h, query={"queryState": qs}, objects=objs, vco=vco)


def cor_fonte_fx(medida_cor, coluna_qref):
    return {"properties": {"fontColor": fx_color(medida_cor)}, "selector": {**WILDCARD, "metadata": coluna_qref}}


# Estrutura das páginas ----------------------------------------------------------
TT_NIVEL = Pagina("tt_nivel", "Tooltip Nível", w=340, h=316, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_CAT = Pagina("tt_categoria", "Tooltip Categoria", w=340, h=350, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_REC = Pagina("tt_recorte", "Tooltip Recorte", w=340, h=318, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_CEL = Pagina("tt_celula", "Tooltip Célula", w=320, h=226, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_FATOR = Pagina("tt_fator", "Tooltip Fator", w=360, h=372, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_DIST = Pagina("tt_distribuicao", "Tooltip Distribuição", w=320, h=290, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")
TT_COMB = Pagina("tt_combinacao", "Tooltip Combinação", w=320, h=226, tooltip=True, type="Tooltip", visibility="HiddenInViewMode", displayOption="ActualSize")

P_GERAL = Pagina("visao_geral", "Visão Geral", nav=0)
P_HAB = Pagina("habitos", "Hábitos Alimentares", nav=1)
P_EST = Pagina("estilo", "Estilo de Vida", nav=2)
P_COMB = Pagina("combinados", "Fatores Combinados", nav=3)
P_INS = Pagina("insights", "Insights", nav=4)
P_SOBRE = Pagina("sobre", "Sobre os Dados", nav=5)
P_DT = Pagina("perfil_nivel", "Perfil do Nível", nav=0, visibility="HiddenInViewMode")
MENU = [P_GERAL, P_HAB, P_EST, P_COMB, P_INS, P_SOBRE]


def moldura(pg, titulo, pergunta, filtros=True, voltar=False, nota=None):
    """Menu lateral (botões sobre o fundo), título, painel de filtros."""
    sb = pg.bg["sidebar"]
    for i, destino in enumerate(MENU):
        botao_nav(pg, f"nav_{i}", 12, sb["y0"] + i * sb["step"], SIDEBAR - 24, 40, destino.id)
    botao_web(pg, "link_portfolio", 12, 16, SIDEBAR - 24, 58, URL_PORTFOLIO, "Portfólio de Mariana Barbalho")
    botao_web(pg, "link_linkedin", 12, H - 82, SIDEBAR - 24, 50, URL_LINKEDIN, "LinkedIn de Mariana Barbalho")
    textbox(pg, "titulo", X0, 20, 720, 64, [par(run(titulo, 20, INK, True)), par(run(pergunta, 10, INK2))])
    if filtros or voltar:
        largura = 420 if filtros else 140
        px = W - 24 - largura
        pg.card(px, 18, largura, 64, r=12)
        if filtros:
            slicer(pg, "seg_genero", px + 12, 24, 128, 52, cref("fRespondentes", "Gênero"), "Gênero", sync="sync_genero")
            slicer(pg, "seg_faixa", px + 148, 24, 128, 52, cref("fRespondentes", "Faixa Etária"), "Faixa etária", sync="sync_faixa")
            botao(pg, "limpar", px + 290, 36, 118, 32, "Limpar filtros", "ClearAllSlicers", primario=True)
        else:
            botao(pg, "voltar", px + 12, 34, largura - 24, 32, "← Voltar", "Back", primario=True)
    if nota:
        pg.card(W - 24 - 470, 26, 470, 48, r=12, fill=BRAND_TINT, border=None, shadow=False,
                icon={"glyph": "E946", "bg": WHITE, "color": BRAND, "tile": 30, "size": 11, "dx": 10})
        textbox(pg, "nota", W - 24 - 470 + 50, 32, 410, 38, nota)


# 1. Visão Geral -------------------------------------------------------------------
p = P_GERAL
moldura(p, "Visão geral", "Quem são os respondentes e como eles se distribuem entre os níveis de obesidade?")
linha_kpis(p, [
    ("Respondentes", "RESPONDENTES", "E716", "Sub KPI Respondentes"),
    ("IMC Médio", "IMC MÉDIO", "EC4A", "Sub KPI IMC"),
    ("% Obesidade", "EM OBESIDADE", "E95E", "Sub KPI Obesidade"),
    ("% Excesso de Peso", "COM EXCESSO DE PESO", "E9D2", "Sub KPI Excesso de Peso"),
    ("% Histórico Familiar", "COM HISTÓRICO FAMILIAR", "E902", "Sub KPI Histórico"),
], tooltip_page=TT_DIST)
y2, h2 = 208, 292
p.card(X0, y2, 744, h2)
empilhado(p, "histograma", X0 + 8, y2 + 8, 728, h2 - 16, cref("fRespondentes", "Faixa de IMC"), "dNivelObesidade", "Grupo de Peso", GRUPOS,
          titulo="Distribuição do IMC por grupo de peso",
          sub="Cada barra = 1 ponto de IMC. As faixas se sobrepõem pouco: o rótulo da base segue os cortes da OMS (18,5 · 25 · 30) em 95% dos adultos.",
          vtype="columnChart", rotulos=False, tooltip_page=TT_REC)
p.card(X0 + 760, y2, CW - 760, h2)
barras(p, "dist_nivel", X0 + 768, y2 + 8, CW - 776, h2 - 16, cref("dNivelObesidade", "Nível de Obesidade"), "Respondentes",
       titulo="Respondentes por nível",
       sub="Base balanceada por construção (13% a 17% por nível): não é prevalência. Botão direito → Perfil do nível.",
       cor_medida="Cor Grupo de Peso", tooltip_page=TT_NIVEL)
y3, h3 = 516, 274
w3 = (CW - 2 * GAP) / 3
p.card(X0, y3, w3, h3)
empilhado(p, "comp_genero", X0 + 8, y3 + 8, w3 - 16, h3 - 16, cref("fRespondentes", "Gênero"), "dNivelObesidade", "Grupo de Peso", GRUPOS,
          titulo="Grupo de peso por gênero",
          sub="46% de cada gênero em obesidade; mas Tipo II é 99% masculino e Tipo III, 99,7% feminino.", tooltip_page=TT_REC)
p.card(X0 + w3 + GAP, y3, w3, h3)
barras(p, "obes_faixa", X0 + w3 + GAP + 8, y3 + 8, w3 - 16, h3 - 16, cref("fRespondentes", "Faixa Etária"), "% Obesidade (n ≥ 10)", vtype="clusteredColumnChart",
       titulo="% em obesidade por faixa etária", sub="46 a 60 anos reúne só 12 respondentes; acima de 60 (1 pessoa) fica em branco.",
       cor_fixa=BRAND, tooltip_page=TT_REC)
p.card(X0 + 2 * (w3 + GAP), y3, w3, h3)
barras(p, "obes_hist", X0 + 2 * (w3 + GAP) + 8, y3 + 8, w3 - 16, h3 - 16, cref("fRespondentes", "Histórico Familiar"), "% Obesidade", vtype="clusteredColumnChart",
       titulo="% em obesidade por histórico familiar", sub="Familiar com excesso de peso: a maior diferença da base.",
       cor_fixa="#163E44", tooltip_page=TT_REC, sort_cat=False)


# 2 e 3. Páginas de fator -------------------------------------------------------------
def pagina_fator(pg, titulo, pergunta, tema, padrao, kpis):
    moldura(pg, titulo, pergunta)
    linha_kpis(pg, kpis)
    # seletor de fator: bloco de ícone + rótulo com texto de apoio + botões com nomes curtos
    pg.card(X0, 208, CW, 60, r=12, icon={"glyph": "E9E9", "bg": BRAND_TINT, "color": BRAND, "tile": 36, "size": 12, "dx": 14})
    pg.texto(X0 + 62, 220, 170, "FATOR ANALISADO", 7.5, BRAND, True)
    pg.texto(X0 + 62, 236, 170, "Escolha o que comparar", 8.5, INK2)
    pg.bg["cards"].append({"x": X0 + 222, "y": 220, "w": 1, "h": 36, "r": 0, "shadow": False, "border": None, "fill": LINE})
    slicer(pg, "seg_fator", X0 + 238, 219, CW - 252, 38, cref("dFator", "Fator Curto"), "Fator", horizontal=True, single=True,
           selecao=[padrao], filtros=[filtro_visual(pg.chave + "tema", "dFator", "Tema", [tema])], contorno=True)
    cat = cref("fRespostas", "Categoria")
    yl, wl = 284, 572
    pg.card(X0, yl, wl, 340)
    barras(pg, "obes_categoria", X0 + 8, yl + 8, wl - 16, 324, cat, "% Obesidade", titulo_m="Título Fator", sub_m="Subtítulo Referência",
           cor_medida="Cor Δ Obesidade", tooltip_page=TT_CAT)
    pg.card(X0, 640, wl, 150, accent=BRAND, icon={"glyph": "F4A5", "bg": BRAND_TINT, "color": BRAND, "tile": 36, "size": 12, "dx": 20, "dy": 18})
    pg.texto(X0 + 68, 654, 300, "LEITURA AUTOMÁTICA", 7.5, BRAND, True)
    card_visual(pg, "leitura", X0 + 64, 672, wl - 84, 110, "Leitura do Fator", valor=10.5, valor_fonte="Segoe UI", wrap=True)
    xr = X0 + wl + GAP
    pg.card(xr, yl, CW - wl - GAP, 506)
    matriz_calor(pg, "calor", xr + 8, yl + 8, CW - wl - GAP - 16, 490, [cat], cref("dNivelObesidade", "Nível Curto"),
                 "% da Categoria no Nível (n ≥ 30)", "Cor Calor Participação", "Cor Texto Calor Participação",
                 titulo="Como cada categoria se distribui entre os níveis", largura_col=62, nome_linha="Categoria",
                 sub="Cada linha soma 100%; quanto mais escura, maior a concentração. Categorias com menos de 30 respondentes ficam ocultas.",
                 tooltip_page=TT_CEL)


pagina_fator(P_HAB, "Hábitos alimentares", "Quais hábitos alimentares aparecem com mais frequência entre os respondentes em obesidade?",
             "Alimentação", "Calóricos", [
                 ("Respondentes", "RESPONDENTES", "E716", "Sub KPI Filtros"),
                 ("% Consumo Frequente de Calóricos", "CONSOMEM CALÓRICOS", "ED56", "Sub KPI Calóricos"),
                 ("% Monitora Calorias", "MONITORAM CALORIAS", "E9F9", "Sub KPI Monitora"),
                 ("% Vegetais Sempre", "COMEM VEGETAIS SEMPRE", "EB51", "Sub KPI Vegetais"),
                 ("Refeições Principais (média)", "REFEIÇÕES POR DIA", "forkknife", "Sub KPI Refeições"),
             ])
pagina_fator(P_EST, "Estilo de vida", "Atividade física, telas, álcool, fumo e transporte: o que acompanha os níveis mais altos de IMC?",
             "Estilo de vida", "Atividade física", [
                 ("Respondentes", "RESPONDENTES", "E716", "Sub KPI Filtros"),
                 ("% Sem Atividade Física", "SEM ATIVIDADE FÍSICA", "E805", "Sub KPI Sem Atividade"),
                 ("% Consome Álcool", "CONSOMEM ÁLCOOL", "E9D2", "Sub KPI Álcool"),
                 ("% Fumantes", "FUMANTES", "E7BA", "Sub KPI Fumantes"),
                 ("Meio de Transporte Predominante", "TRANSPORTE PREDOMINANTE", "E806", "Sub KPI Transporte"),
             ])

# 4. Fatores combinados -----------------------------------------------------------------
p = P_COMB
moldura(p, "Fatores combinados", "Os hábitos pesam igual para todos? Histórico familiar, alimentação e atividade física juntos.")
linha_kpis(p, [
    ("% Obesidade | Histórico e Calóricos", "HISTÓRICO + CALÓRICOS", "E902", "Sub n Histórico e Calóricos"),
    ("% Obesidade | Histórico sem Calóricos", "HISTÓRICO, SEM CALÓRICOS", "ED56", "Sub n Histórico sem Calóricos"),
    ("% Obesidade | Sem Histórico Familiar", "SEM HISTÓRICO FAMILIAR", "E716", "Sub n Sem Histórico"),
    ("% Obesidade | Histórico, Calóricos e Sem Atividade", "HISTÓRICO, CALÓRICOS, SEDENTÁRIO", "E7BA", "Sub n Histórico, Calóricos e Sem Atividade"),
])
p.card(X0, 208, 744, 582)
matriz_calor(p, "matriz_comb", X0 + 8, 216, 728, 566,
             [cref("fRespondentes", "Grupo Histórico"), cref("fRespondentes", "Grupo Calóricos")], cref("fRespondentes", "Atividade Física"),
             "% Obesidade (n ≥ 30)", "Cor Calor Obesidade", "Cor Texto Calor Obesidade",
             titulo="% em obesidade por combinação de fatores",
             sub="Linhas: histórico familiar e consumo de calóricos. Colunas: frequência de atividade física. Células com menos de 30 respondentes ficam em branco.",
             tooltip_page=TT_COMB, largura_col=128, nome_linha="Perfil", espaco=16, fonte=13)
p.card(X0 + 760, 208, CW - 760, 300)
barras(p, "barras_comb", X0 + 768, 216, CW - 776, 284, cref("fRespondentes", "Combinação Histórico e Calóricos"), "% Obesidade",
       titulo="Histórico familiar × alimentos calóricos", sub="% em obesidade em cada um dos 4 perfis.",
       cor_medida="Cor Calor Obesidade", tooltip_page=TT_COMB)
p.card(X0 + 760, 524, CW - 760, 266, accent=BRAND)
B = lambda t: run(t, 10, INK, True)
N = lambda t: run(t, 10, INK2)
textbox(p, "como_ler", X0 + 784, 540, CW - 800, 236, [
    par(run("COMO LER", 7.5, BRAND, True)),
    par(B("Os hábitos só fazem diferença entre quem tem histórico familiar. "), N("Com histórico, o consumo frequente de calóricos leva a obesidade de 11,6% para 59,9%. Sem histórico, ela fica perto de 2% com ou sem calóricos.")),
    par(run(" ", 5)),
    par(B("O perfil mais concentrado "), N("(histórico + calóricos + nenhuma atividade física) chega a 68,1% em obesidade, em 558 respondentes.")),
    par(run(" ", 5)),
    par(N("Leitura descritiva desta amostra: não estima risco individual nem separa causa de consequência.")),
])

# 5. Insights -----------------------------------------------------------------------------
p = P_INS
moldura(p, "Insights", "O que os dados sustentam, o que não sustentam e o que vale investigar a seguir.", filtros=False,
        nota=[par(run("Síntese da base completa: 2.111 respondentes, sem filtros. ", 9, INK2), run("Associação não é causalidade.", 9, INK, True))])
ACHADOS = [
    ("Histórico familiar é o fator que mais separa os grupos.",
     "Com familiar com excesso de peso, 55,9% estão em obesidade; sem, 2,1% (amplitude de 53,8 p.p.). Ressalva: só 385 respondentes (18%) não têm histórico."),
    ("Alimentação calórica acompanha a obesidade, sobretudo com histórico.",
     "Consumo frequente de calóricos: 51,1% em obesidade, contra 7,8% sem esse hábito. Com histórico familiar, o hábito leva de 11,6% para 59,9%."),
    ("Atividade física tem o gradiente mais coerente.",
     "A obesidade cai a cada nível de frequência: 53,8% (nenhuma), 45,9% (baixa), 41,1% (moderada) e 21,0% (alta)."),
    ("Vários padrões contrariam o senso comum.",
     "Lanchar “frequentemente” (3,3%) e fazer 4+ refeições (6,0%) aparecem com menos obesidade; mais de 2 L de água (57,6%) e vegetais sempre (54,2%), com mais. Hipóteses: causalidade reversa ou geração sintética."),
    ("O gênero muda o tipo de obesidade, não a proporção.",
     "46% das mulheres e dos homens estão em obesidade, mas o Tipo II é 99,3% masculino e o Tipo III, 99,7% feminino, todo entre 18 e 30 anos. Homogeneidade típica de dado sintético: não generalizar."),
]
hc = (690 - 4 * 14) / 5
for i, (tit, txt) in enumerate(ACHADOS):
    y = 100 + i * (hc + 14)
    p.card(X0, y, 600, hc)
    p.badge(X0 + 18, y + 18, i + 1)
    textbox(p, f"achado_{i}", X0 + 62, y + 14, 522, hc - 20, [par(run(tit, 11.5, INK, True)), par(run(" ", 3)), par(run(txt, 10, INK2))])
xr = X0 + 616
p.card(xr, 100, CW - 616, 420)
tabela(p, "ranking_fatores", xr + 8, 108, CW - 632, 404, sem_quebra=True, colunas=[
    (cref("dFator", "Fator Curto"), "Fator"),
    (mref("Amplitude de Obesidade (p.p.)"), "p.p."),
    (mref("SVG Amplitude"), "Amplitude"),
    (mref("Maior Obesidade em"), "Mais obesidade em"),
    (mref("Menor Obesidade em"), "Menos obesidade em"),
], titulo="Quanto cada fator separa os grupos",
   sub="Diferença entre a categoria com mais e a com menos obesidade (só categorias com 30+ respondentes). Força da separação, não direção nem causa.",
   sort=(mref("Amplitude de Obesidade (p.p.)"), "Descending"), imagem=True, tooltip_page=TT_FATOR,
   larguras={"dFator.Fator Curto": 112, "_Medidas.Amplitude de Obesidade (p.p.)": 36, "_Medidas.SVG Amplitude": 96, "_Medidas.Maior Obesidade em": 138, "_Medidas.Menor Obesidade em": 138})
p.card(xr, 536, CW - 616, 254, accent=BRAND)
textbox(p, "proximos_passos", xr + 24, 552, CW - 656, 226, [
    par(run("RECOMENDAÇÕES E PRÓXIMOS PASSOS", 7.5, BRAND, True)),
    par(B("Triagem: "), N("histórico familiar, consumo frequente de calóricos e sedentarismo como perguntas candidatas, a validar com dados clínicos.")),
    par(B("Validação: "), N("repetir a análise em base real e representativa antes de estimar prevalência ou orientar políticas.")),
    par(B("Modelagem: "), N("estimar efeitos ajustados (ex.: regressão logística com idade, gênero e histórico).")),
    par(B("Coleta: "), N("registrar quando o hábito começou em relação ao diagnóstico, para tratar a causalidade reversa.")),
])

# 6. Sobre os dados ------------------------------------------------------------------------
p = P_SOBRE
moldura(p, "Sobre os dados", "De onde vêm os dados, como foram tratados e o que limita a análise.", filtros=False)
S9 = lambda t: run(t, 10.5, INK2)
H5 = lambda t: par(run(t, 11.5, INK, True))
ESP = lambda: par(run(" ", 5))
p.card(X0, 100, 560, 690)
textbox(p, "metodologia", X0 + 24, 118, 512, 656, [
    H5("Fonte"),
    par(S9("Estimation of Obesity Levels Based on Eating Habits and Physical Condition (UCI Machine Learning Repository; Palechor e De la Hoz Manotas, 2019), em versão traduzida usada no Tech Challenge da Fase 4 da Pós Tech em Data Analytics (FIAP). São 2.111 registros e 17 variáveis de pessoas de 14 a 61 anos do México, Peru e Colômbia.")),
    ESP(), H5("Natureza da base"),
    par(S9("Segundo a documentação, 77% dos registros foram gerados sinteticamente (SMOTE) e 23% vieram de um questionário on-line. No arquivo, 75,6% dos registros têm idade ou escala ordinal com casas decimais, o que é coerente com isso. As classes foram balanceadas: a distribuição de níveis não representa prevalência.")),
    ESP(), H5("Preparação (Power Query)"),
    par(S9("Conversão numérica com cultura en-US; idade em anos completos; escalas ordinais (FCVC, NCP, CH2O, FAF, TUE) arredondadas ao código mais próximo e rotuladas; correção de “A vezes”; IMC, faixas e combinações calculados na origem; tabela longa de respostas (fRespostas) e dimensões de fatores e de níveis.")),
    ESP(), H5("Checagens"),
    par(S9("O rótulo de nível coincide com a classe de IMC da OMS em 95,3% dos adultos. 113 respondentes têm menos de 18 anos, para quem os cortes adultos não se aplicam. 24 linhas são duplicatas exatas na origem e foram mantidas, como na versão anterior.")),
    ESP(), H5("Limitações"),
    par(S9("Dados declarados e majoritariamente sintéticos; corte transversal, sem ordem temporal; sem variáveis clínicas ou socioeconômicas; grupos pequenos (bicicleta: 7, motocicleta: 11, fumantes: 44, 46 anos ou mais: 13). Os resultados descrevem associações nesta amostra, não causas nem prevalência.")),
])
xr = X0 + 576
wr = CW - 576
wk = (wr - 2 * GAP) / 3
for i, (med, rot, gl, sub) in enumerate([
        ("% Registros com Valores Fracionados", "VALORES FRACIONADOS", "E7BA", "indício de dado sintético"),
        ("% Rótulo Consistente com IMC (adultos)", "RÓTULO = CLASSE OMS", "E73E", "adultos (18+)"),
        ("Respondentes Menores de 18", "MENORES DE 18 ANOS", "E716", "cortes adultos não se aplicam")]):
    kpi(p, f"qualidade_{i}", xr + i * (wk + GAP), 100, wk, 92, med, rot, gl, sub=sub)
p.card(xr, 208, wr, 300)
dispersao = p.add("dispersao", "scatterChart", xr + 8, 216, wr - 16, 284, query={"queryState": {
    "Category": {"projections": [proj(cref("fRespondentes", "ID Respondente"), active=True)]},
    "Series": {"projections": [proj(cref("dNivelObesidade", "Grupo de Peso"))]},
    "X": {"projections": [proj(mref("Altura Média (m)"), "Altura (m)")]},
    "Y": {"projections": [proj(mref("Peso Médio (kg)"), "Peso (kg)")]},
}}, objects={
    "dataPoint": [{"properties": {"fill": color(c)}, "selector": series_selector("dNivelObesidade", "Grupo de Peso", g)} for g, c in GRUPOS.items()]
    + [{"properties": {"transparency": d(40)}}],
    "bubbles": [{"properties": {"bubbleSize": d(-55)}}],
    "legend": [{"properties": {"show": b(True), "position": s("Top"), "showTitle": b(False), "fontSize": d(8)}}],
    "categoryAxis": [{"properties": {"show": b(True), "showAxisTitle": b(True), "gridlineShow": b(False), "fontSize": d(8), "labelColor": color(MUTED)}}],
    "valueAxis": [{"properties": {"show": b(True), "showAxisTitle": b(True), "gridlineShow": b(True), "gridlineColor": color("#EEF1F3"), "fontSize": d(8), "labelColor": color(MUTED)}}],
}, vco=limpo("Peso × altura de cada respondente", sub="Os grupos formam faixas diagonais (IMC constante), o que confirma a coerência entre rótulo, peso e altura."))
p.card(xr, 524, wr, 266)
tabela(p, "dicionario", xr + 8, 532, wr - 16, 250, [
    (cref("dFator", "Fator"), "Fator"),
    (cref("dFator", "Código Original"), "Código"),
    (cref("dFator", "Pergunta Original"), "Pergunta original"),
    (cref("dFator", "Escala"), "Escala"),
], titulo="Dicionário de fatores", sort=(cref("dFator", "Fator"), "Ascending"),
   larguras={"dFator.Fator": 116, "dFator.Código Original": 86, "dFator.Pergunta Original": 196, "dFator.Escala": 136})

# 7. Drill-through: perfil do nível ----------------------------------------------------------
p = P_DT
FILTRO_DT = uid("dt", "nivel")
p.extra.update({
    "type": "Drillthrough",
    "filterConfig": {"filters": [{"name": FILTRO_DT, "field": cref("dNivelObesidade", "Nível de Obesidade"), "type": "Categorical", "howCreated": "Drillthrough"}]},
    "pageBinding": {"name": uid("binding", "nivel"), "type": "Drillthrough", "referenceScope": "Default",
                    "parameters": [{"name": uid("param", "nivel"), "boundFilter": FILTRO_DT, "fieldExpr": cref("dNivelObesidade", "Nível de Obesidade")}]},
})
moldura(p, "Perfil do nível", "Como os hábitos deste nível diferem do conjunto de respondentes?", filtros=False, voltar=True)
linha_kpis(p, [
    ("Respondentes", "RESPONDENTES", "E716", "Nível Selecionado"),
    ("% da Base", "DA BASE", "E9D2", None),
    ("IMC Médio", "IMC MÉDIO", "EC4A", "Sub KPI IMC Nível"),
    ("Idade Média", "IDADE MÉDIA", "E787", None),
    ("% Feminino", "MULHERES", "E77B", None),
])
p.card(X0, 208, 780, 582)
tabela(p, "perfil", X0 + 8, 216, 764, 566, [
    (cref("dFator", "Fator"), "Fator"),
    (cref("fRespostas", "Categoria"), "Categoria"),
    (mref("% na Categoria"), "% no nível"),
    (mref("% na Categoria (Todos os Níveis)"), "% em todos"),
    (mref("Δ Perfil vs Todos os Níveis (p.p.)"), "Diferença (p.p.)"),
    (mref("Respondentes"), "n no nível"),
], titulo_m="Título Perfil",
   sub="Participação de cada resposta dentro do nível vs. conjunto, ordenada pela diferença. Em destaque: 5 p.p. ou mais acima do conjunto.",
   sort=(mref("Δ Perfil vs Todos os Níveis (p.p.)"), "Descending"), tooltip_page=TT_CAT,
   formatos=[cor_fonte_fx("Cor Δ Perfil", "_Medidas.Δ Perfil vs Todos os Níveis (p.p.)")],
   larguras={"dFator.Fator": 220, "fRespostas.Categoria": 150})
xr = X0 + 796
p.card(xr, 208, CW - 796, 283)
barras(p, "faixa_nivel", xr + 8, 216, CW - 812, 267, cref("fRespondentes", "Faixa Etária"), "% do Total", vtype="clusteredColumnChart",
       titulo="Faixa etária no nível", cor_fixa=BRAND, tooltip_page=TT_REC)
p.card(xr, 507, CW - 796, 283)
barras(p, "genero_nivel", xr + 8, 515, CW - 812, 267, cref("fRespondentes", "Gênero"), "% do Total",
       titulo="Gênero no nível", cor_fixa=BRAND, tooltip_page=TT_REC)


# Tooltips desenhados ------------------------------------------------------------------------------
def tooltip_base(tp, rotulo, titulo_medida, celulas, y0=66, ch=66):
    tp.card(0, 0, tp.w, tp.h, r=0, shadow=False, border=None, header={"h": 56, **HEADER})
    tp.texto(0, 10, tp.w, rotulo, 7, "#9CC3C1", True, "center")
    card_visual(tp, "titulo", 8, 22, tp.w - 16, 32, titulo_medida, valor=12, cor_valor=WHITE)
    cw = (tp.w - 36) / 2
    for i, (med, rot, extra) in enumerate(celulas):
        x = 12 + (i % 2) * (cw + 12)
        y = y0 + (i // 2) * (ch + 8)
        tp.card(x, y, cw, ch, r=10, fill=CELL, border=None, shadow=False)
        celula_valor(tp, f"cel_{i}", x + 4, y + 6, cw - 8, ch - 8, med, rot, valor=extra.get("valor", 15), cor_fx=extra.get("fx"),
                     sub_medida=extra.get("sub_m"))
    return y0 + ((len(celulas) + 1) // 2) * (ch + 8)


# Nível
y = tooltip_base(TT_NIVEL, "NÍVEL DE OBESIDADE", "Nível Selecionado", [
    ("Respondentes", "RESPONDENTES", {}), ("% da Base", "DA BASE", {}),
    ("IMC Médio", "IMC MÉDIO", {"sub_m": "Sub KPI IMC Nível"}), ("Idade Média", "IDADE MÉDIA", {})])
TT_NIVEL.texto(14, y + 2, 200, "GÊNERO", 7, MUTED, True)
empilhado(TT_NIVEL, "genero", 6, y + 12, TT_NIVEL.w - 12, TT_NIVEL.h - y - 16, cref("dNivelObesidade", "Nível de Obesidade"), "fRespondentes", "Gênero",
          GENERO, cat=False)

# Categoria
y = tooltip_base(TT_CAT, "FATOR · CATEGORIA", "Título Tooltip Categoria", [
    ("% Obesidade", "EM OBESIDADE", {"valor": 18}), ("Δ Obesidade (texto)", "VS. LINHA DE BASE", {"valor": 15, "fx": "Cor Δ Texto"}),
    ("Respondentes", "RESPONDENTES", {}), ("IMC Médio", "IMC MÉDIO", {})])
TT_CAT.texto(14, y + 2, 300, "COMPOSIÇÃO POR GRUPO DE PESO", 7, MUTED, True)
empilhado(TT_CAT, "composicao", 6, y + 10, TT_CAT.w - 12, 76, cref("fRespostas", "Categoria"), "dNivelObesidade", "Grupo de Peso", GRUPOS, cat=False, legenda=False)
for i_, (g_, c_) in enumerate(GRUPOS.items()):
    TT_CAT.texto(14 + i_ * 80, y + 88, 90, "■", 9, c_, True)
    TT_CAT.texto(25 + i_ * 80, y + 90, 90, g_, 7, INK2)
card_visual(TT_CAT, "aviso", 8, TT_CAT.h - 26, TT_CAT.w - 16, 22, "Aviso Tooltip", valor=7.5, valor_fonte="Segoe UI", cor_valor=MUTED)

# Combinação
tooltip_base(TT_COMB, "COMBINAÇÃO DE FATORES", "Título Tooltip Combinação", [
    ("% Obesidade", "EM OBESIDADE", {"valor": 18}), ("Respondentes", "RESPONDENTES", {}),
    ("IMC Médio", "IMC MÉDIO", {}), ("Idade Média", "IDADE MÉDIA", {})], ch=64)




def legenda_fundo(tp, y, itens, passo=80):
    lx = 14
    for g_, c_ in itens.items():
        tp.texto(lx, y, 90, "■", 9, c_, True)
        tp.texto(lx + 11, y + 2, 90, g_, 7, INK2)
        lx += passo


# Recorte (genérico)
y = tooltip_base(TT_REC, "RECORTE", "Título Tooltip Recorte", [
    ("Respondentes", "RESPONDENTES", {}), ("% da Base Total", "DA BASE", {}),
    ("% Obesidade", "EM OBESIDADE", {}), ("IMC Médio", "IMC MÉDIO", {})])
TT_REC.texto(14, y + 2, 300, "COMPOSIÇÃO POR GRUPO DE PESO", 7, MUTED, True)
empilhado(TT_REC, "composicao", 6, y + 10, TT_REC.w - 12, 70, cref("fRespondentes", "Recorte"), "dNivelObesidade", "Grupo de Peso", GRUPOS, cat=False, legenda=False)
legenda_fundo(TT_REC, y + 82, GRUPOS)

# Célula do mapa de calor
tooltip_base(TT_CEL, "CATEGORIA · NÍVEL", "Título Tooltip Célula", [
    ("% da Categoria no Nível", "DA CATEGORIA NO NÍVEL", {"valor": 18}), ("Respondentes", "RESPONDENTES", {}),
    ("IMC Médio", "IMC MÉDIO", {}), ("Idade Média", "IDADE MÉDIA", {})], ch=64)

# Fator (ranking)
TT_FATOR.card(0, 0, TT_FATOR.w, TT_FATOR.h, r=0, shadow=False, border=None, header={"h": 56, **HEADER})
TT_FATOR.texto(0, 10, TT_FATOR.w, "FATOR", 7, "#9CC3C1", True, "center")
card_visual(TT_FATOR, "titulo", 8, 22, TT_FATOR.w - 16, 32, "Título Tooltip Fator", valor=12, cor_valor=WHITE)
card_visual(TT_FATOR, "pergunta", 10, 62, TT_FATOR.w - 20, 34, "Pergunta Tooltip Fator", valor=8, valor_fonte="Segoe UI", cor_valor=INK2, wrap=True)
cwf = (TT_FATOR.w - 36) / 2
for i, (med, rot, val) in enumerate([("Amplitude de Obesidade (p.p.)", "AMPLITUDE (P.P.)", 17), ("Respondentes", "RESPONDENTES", 17)]):
    xf = 12 + i * (cwf + 12)
    TT_FATOR.card(xf, 102, cwf, 62, r=10, fill=CELL, border=None, shadow=False)
    celula_valor(TT_FATOR, f"cel_{i}", xf + 4, 106, cwf - 8, 56, med, rot, valor=val)
TT_FATOR.texto(14, 174, 330, "% EM OBESIDADE POR CATEGORIA", 7, MUTED, True)
barras(TT_FATOR, "categorias", 6, 186, TT_FATOR.w - 12, TT_FATOR.h - 192, cref("fRespostas", "Categoria"), "% Obesidade", cor_medida="Cor Δ Obesidade")

# Distribuição (KPIs da visão geral)
TT_DIST.card(0, 0, TT_DIST.w, TT_DIST.h, r=0, shadow=False, border=None, header={"h": 56, **HEADER})
TT_DIST.texto(0, 10, TT_DIST.w, "DISTRIBUIÇÃO POR NÍVEL", 7, "#9CC3C1", True, "center")
card_visual(TT_DIST, "titulo", 8, 22, TT_DIST.w - 16, 32, "Contexto do Filtro", valor=11, cor_valor=WHITE)
barras(TT_DIST, "niveis", 6, 62, TT_DIST.w - 12, TT_DIST.h - 68, cref("dNivelObesidade", "Nível de Obesidade"), "Respondentes", cor_medida="Cor Grupo de Peso")


# Capa ---------------------------------------------------------------------------------------------
P_CAPA = Pagina("capa", "Capa")
CAPA_TXT, CAPA_SUAVE, CAPA_ACENTO, CAPA_BOTAO = "#FFFFFF", "#8FA9AD", "#7FC4BE", "#2E8C92"
P_CAPA.bg.update({"canvas": "#0C2226", "gradient": {"c1": "#0B1F23", "c2": "#11343A", "angle": 25},
                  "glows": [{"x": 1260, "y": 110, "r": 560, "color": "#2A6E74", "alpha": 85},
                            {"x": 1380, "y": 30, "r": 280, "color": "#3E9096", "alpha": 45},
                            {"x": 206, "y": 466, "r": 150, "color": CAPA_BOTAO, "alpha": 55}],
                  "foto": str(FOTO), "crop": FOTO_RECORTE, "avatars": [{"x": 96, "y": 722, "d": 44}]})
P_CAPA.texto(96, 62, 400, "DATA ANALYTICS   ·   PORTFÓLIO", 8.5, CAPA_ACENTO, True)
P_CAPA.texto(W - 96 - 200, 62, 200, "Power BI", 9, CAPA_SUAVE, False, "right")
P_CAPA.card(96, 190, 56, 3, r=1.5, shadow=False, border=None, fill=CAPA_ACENTO)
P_CAPA.texto(90, 200, 900, "Obesidade", 56, CAPA_TXT, True)
P_CAPA.texto(90, 282, 900, "em Dados", 56, CAPA_TXT, True)
P_CAPA.texto(96, 392, 1200, "Hábitos alimentares, estilo de vida e perfil de 2.111 respondentes: o que se associa aos níveis de obesidade.", 13, "#B5C7CA")
P_CAPA.card(96, 700, W - 192, 1, r=0, shadow=False, border=None, fill="#FFFFFF", alpha=28)
P_CAPA.texto(152, 723, 200, "Mariana Barbalho", 11, CAPA_TXT, True)
P_CAPA.texto(152, 744, 200, "Data Analytics", 9, CAPA_SUAVE)
P_CAPA.card(318, 724, 1, 40, r=0, shadow=False, border=None, fill="#FFFFFF", alpha=28)
P_CAPA.texto(340, 731, 30, "in", 12.5, CAPA_TXT, True)
P_CAPA.texto(364, 734, 120, "LinkedIn", 10, "#D6E2E4", True)
P_CAPA.texto(W - 96 - 470, 724, 470, "Projeto desenvolvido para fins de estudo e portfólio. Base pública (UCI) com registros majoritariamente sintéticos: os resultados não representam uma população real.", 8, CAPA_SUAVE, False, "right")
_vco = limpo(header=False, pad=(0, 0, 0, 0))
_vco["visualLink"] = [{"properties": {"show": b(True), "type": s("PageNavigation"), "navigationSection": s(P_GERAL.id)}}]
P_CAPA.add("acessar", "actionButton", 96, 440, 232, 54, objects={
    "icon": [{"properties": {"show": b(False)}}],
    "text": [{"properties": {"show": b(True)}},
             {"properties": {"text": s("Acessar dashboard   →"), "fontColor": color(WHITE), "fontSize": d(11), "fontFamily": s("Segoe UI Semibold"), "horizontalAlignment": s("center")}, "selector": {"id": "default"}}],
    "fill": [{"properties": {"show": b(True)}},
             {"properties": {"fillColor": color(CAPA_BOTAO), "transparency": d(0)}, "selector": {"id": "default"}},
             {"properties": {"fillColor": color("#3AA3A9"), "transparency": d(0)}, "selector": {"id": "hover"}}],
    "outline": [{"properties": {"show": b(False)}}],
    "shape": [{"properties": {"tileShape": s("rectangleRounded"), "roundEdge": L(12)}}],
}, vco=_vco)
botao_web(P_CAPA, "link_portfolio", 88, 714, 222, 60, URL_PORTFOLIO, "Portfólio de Mariana Barbalho")
botao_web(P_CAPA, "link_linkedin", 330, 718, 120, 52, URL_LINKEDIN, "LinkedIn de Mariana Barbalho")


# Escrita ---------------------------------------------------------------------------------------
def escrever_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def fundo_obj(pg):
    return {"background": [{"properties": {
                "image": {"image": {"name": s(pg.fundo), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": pg.fundo}}},
                                    "scaling": s("Fit")}},
                "transparency": d(0)}}],
            "outspace": [{"properties": {"color": color(CANVAS), "transparency": d(0)}}]}


def gerar(paginas):
    if DEF.exists():
        shutil.rmtree(DEF)
    RES.mkdir(parents=True, exist_ok=True)
    for f in RES.glob("fundo_*.png"):
        f.unlink()
    tema_nome = "ObesidadeInsight.json"
    shutil.copy(TEMA_ORIGEM, RES / tema_nome)
    escrever_json(SPEC_FUNDOS, {"scale": 2, "pages": [pg.bg for pg in paginas]})
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(Path(__file__).resolve().parent / "renderizar_fundos.ps1")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or "fundo:" not in r.stdout:
        raise SystemExit("Falha ao renderizar fundos:\n" + r.stdout + r.stderr)
    escrever_json(DEF / "version.json", {"$schema": f"{SCHEMA}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    imagens = [{"name": pg.fundo, "path": pg.fundo, "type": "Image"} for pg in paginas]
    escrever_json(DEF / "report.json", {
        "$schema": f"{SCHEMA}/report/3.3.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "Fluent2-CY26SU10", "reportVersionAtImport": {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"},
            "customTheme": {"name": tema_nome, "reportVersionAtImport": {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"}, "type": "RegisteredResources"},
        },
        "objects": {"outspacePane": [{"properties": {"expanded": b(False), "visible": b(False)}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "Fluent2-CY26SU10", "path": "BaseThemes/Fluent2-CY26SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": tema_nome, "path": tema_nome, "type": "CustomTheme"}] + imagens},
        ],
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True},
    })
    escrever_json(DEF / "pages" / "pages.json", {"$schema": f"{SCHEMA}/pagesMetadata/1.1.0/schema.json",
                                                "pageOrder": [pg.id for pg in paginas], "activePageName": paginas[0].id})
    for pg in paginas:
        page = {"$schema": PAGE, "name": pg.id, "displayName": pg.titulo,
                "displayOption": pg.extra.get("displayOption", "FitToPage"), "height": pg.h, "width": pg.w, "objects": fundo_obj(pg)}
        for k in ("type", "visibility", "pageBinding", "filterConfig"):
            if k in pg.extra:
                page[k] = pg.extra[k]
        escrever_json(DEF / "pages" / pg.id / "page.json", page)
        for v in pg.visuais:
            escrever_json(DEF / "pages" / pg.id / "visuals" / v["name"] / "visual.json", v)
    escrever_json(REPORT / "definition.pbir", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": "../Obesidade em Dados.SemanticModel"}}})
    escrever_json(REPORT / ".platform", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": "Obesidade em Dados"},
        "config": {"version": "2.0", "logicalId": "8c1f2a77-3b6d-4e0a-9d52-6a1e0f4b9c21"}})
    print(f"Relatório gerado: {len(paginas)} páginas, {sum(len(pg.visuais) for pg in paginas)} visuais, {len(paginas)} fundos")


if __name__ == "__main__":
    gerar([P_CAPA] + MENU + [P_DT, TT_NIVEL, TT_CAT, TT_COMB, TT_REC, TT_CEL, TT_FATOR, TT_DIST])
