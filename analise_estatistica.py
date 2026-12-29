"""Data Analytics — Relatório de Vendas e Lucros (projeto DIO Power BI Analyst).

Recalcula as estatísticas da Financial Sample (média, mediana, desvio-padrão,
quartis, correlação de Pearson e outliers pelo critério IQR) e gera as três
páginas do relatório em imagens/ (1792x1008), no padrão visual do projeto
anterior: fundo claro, azul-petróleo, dourado e letra grande.

As páginas incorporam os pontos de experiência do usuário do enunciado:
posicionamento, contraste, proporção áurea (visual principal ≈ 62% da largura),
segmentação dos dados, menu/botões de navegação em cada página com a página
atual destacada, gráfico de área modificado e matriz de descrição de vendas.

Uso: python3 analise_estatistica.py
Requer: pandas, matplotlib, numpy, openpyxl.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parent
BG = "#eef4f6"
NAVY = "#12344d"
TEAL = "#0f7d86"
TEAL_L = "#3a9aa3"
GOLD = "#d9a84e"
RED = "#c65b54"
BLUE = "#2f5d8a"
PURPLE = "#8b6cc9"
GREY = "#5b7183"
SEG_COLORS = {
    "Government": TEAL,
    "Small Business": BLUE,
    "Enterprise": RED,
    "Midmarket": PURPLE,
    "Channel Partners": GOLD,
}
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": NAVY,
    "axes.edgecolor": "#c9d6dd",
    "axes.labelcolor": NAVY,
    "xtick.color": GREY,
    "ytick.color": NAVY,
    "figure.facecolor": BG,
    "axes.facecolor": "white",
})

df = pd.read_excel(BASE / "dados" / "Financial Sample.xlsx")
df.columns = [c.strip() for c in df.columns]
df["Date"] = pd.to_datetime(df["Date"])
df["Discount Band"] = df["Discount Band"].fillna("None")
df["margem_registro"] = df["Profit"] / df["Sales"] * 100
df["desconto_pct"] = df["Discounts"] / df["Gross Sales"] * 100


def br(v, dec=1):
    """Número no formato brasileiro: 118,7 / 1.234,5."""
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def mi(v, dec=1):
    return br(v / 1e6, dec)


def mil(v, dec=1):
    return br(v / 1e3, dec)


def pct(v, dec=1):
    return br(v, dec) + "%"


def outliers_iqr(s):
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum())


# ---------------------------------------------------------------- estatísticas
total_vendas = df["Sales"].sum()
total_lucro = df["Profit"].sum()
margem = total_lucro / total_vendas * 100
lucro = df["Profit"]
media_lucro, mediana_lucro = lucro.mean(), lucro.median()
desvio_lucro = lucro.std()
q1_lucro, q3_lucro = lucro.quantile([0.25, 0.75])
negativos = int((lucro < 0).sum())
zeros = int((lucro == 0).sum())
out_total = outliers_iqr(lucro)
assimetria = lucro.skew()
top10_share = lucro.nlargest(70).sum() / total_lucro * 100  # 10% dos registros

r_desconto_margem = df[["desconto_pct", "margem_registro"]].corr().iloc[0, 1]
r_vendas_lucro = df[["Sales", "Profit"]].corr().iloc[0, 1]
coef, intercepto = np.polyfit(df["desconto_pct"], df["margem_registro"], 1)
r_por_segmento = {
    seg: g[["desconto_pct", "margem_registro"]].corr().iloc[0, 1]
    for seg, g in df.groupby("Segment")
}

seg = df.groupby("Segment").agg(
    registros=("Profit", "size"),
    vendas=("Sales", "sum"),
    lucro=("Profit", "sum"),
    media_lucro=("Profit", "mean"),
    mediana_lucro=("Profit", "median"),
    desvio_lucro=("Profit", "std"),
    q1_lucro=("Profit", lambda s: s.quantile(0.25)),
    q3_lucro=("Profit", lambda s: s.quantile(0.75)),
    negativos=("Profit", lambda s: int((s < 0).sum())),
    desconto_medio=("desconto_pct", "mean"),
)
seg["margem"] = seg["lucro"] / seg["vendas"] * 100
seg["outliers_iqr"] = [outliers_iqr(g["Profit"]) for _, g in df.groupby("Segment")]
seg = seg.reindex(["Government", "Small Business", "Enterprise",
                   "Midmarket", "Channel Partners"])
lucro_positivo = seg.loc[seg["lucro"] > 0, "lucro"].sum()
gov_share = seg.loc["Government", "lucro"] / lucro_positivo * 100

faixas = df.groupby("Discount Band").agg(
    registros=("Profit", "size"), vendas=("Sales", "sum"),
    lucro=("Profit", "sum"), desconto_medio=("desconto_pct", "mean"))
faixas["margem"] = faixas["lucro"] / faixas["vendas"] * 100
faixas = faixas.reindex(["None", "Low", "Medium", "High"])

mensal = (df.groupby(df["Date"].dt.to_period("M"))
            .agg(vendas=("Sales", "sum"), lucro=("Profit", "sum")))
mensal.index = mensal.index.to_timestamp()
mensal["margem"] = mensal["lucro"] / mensal["vendas"] * 100
mensal["mm3_vendas"] = mensal["vendas"].rolling(3).mean()
mensal["mm3_lucro"] = mensal["lucro"].rolling(3).mean()
r_mensal = mensal[["vendas", "lucro"]].corr().iloc[0, 1]
meses_pt = {"Jan": "jan", "Feb": "fev", "Mar": "mar", "Apr": "abr",
            "May": "mai", "Jun": "jun", "Jul": "jul", "Aug": "ago",
            "Sep": "set", "Oct": "out", "Nov": "nov", "Dec": "dez"}
labels_mes = [meses_pt[d.strftime("%b")] + d.strftime("/%y")
              for d in mensal.index]

# ------------------------------------------------------------------- layout UX
PAGINAS = ["1  Distribuição", "2  Segmentos", "3  Tendência"]


def header(fig, pagina, title, subtitle):
    """Cabeçalho + menu de navegação (página atual destacada = focalizar)."""
    fig.text(0.035, 0.958, "DATA ANALYTICS   /   RELATÓRIO VENDAS E LUCROS",
             fontsize=15.5, fontweight="bold", color=TEAL)
    for i, nome in enumerate(PAGINAS):
        x = 0.618 + i * 0.117
        atual = (i == pagina - 1)
        ax = fig.add_axes([x, 0.938, 0.11, 0.042])
        ax.axis("off")
        ax.add_patch(FancyBboxPatch(
            (0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.14",
            facecolor=NAVY if atual else "white",
            edgecolor=NAVY if atual else "#b9cdd6", linewidth=1.4,
            transform=ax.transAxes))
        ax.text(0.5, 0.5, nome, ha="center", va="center", fontsize=12.5,
                fontweight="bold", color="white" if atual else GREY,
                transform=ax.transAxes)
    fig.text(0.035, 0.902, title, fontsize=33, fontweight="bold", color=NAVY)
    fig.text(0.035, 0.864, subtitle, fontsize=14.5, color=GREY)


def footer(fig, pagina):
    fig.text(0.035, 0.02,
             "Fonte: Financial Sample (amostra do curso, 700 registros, set/2013 a dez/2014). "
             "Valores em US$. Estatísticas calculadas dos registros; margem = lucro ÷ vendas.",
             fontsize=10.5, color=GREY)
    fig.text(0.965, 0.02, f"{pagina} / 3", fontsize=11, fontweight="bold",
             color=TEAL, ha="right")


def panel(fig, x, y, w, h, title):
    """Cartão branco com título — contraste e posicionamento consistentes."""
    ax = fig.add_axes([x, y, w, h])
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="white",
                               edgecolor="#d7e4ea", linewidth=1.2,
                               transform=ax.transAxes, zorder=0))
    fig.text(x + 0.014, y + h - 0.032, title, fontsize=16.5,
             fontweight="bold", color=NAVY)
    return ax


def style(ax, xlabel=None, ylabel=None, grid="y"):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid, color="#e3edf1", linewidth=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=12)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11.5, color=GREY)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11.5, color=GREY)


def kpi_cards(fig, kpis, y=0.735):
    for i, (label, value) in enumerate(kpis):
        x = 0.035 + i * 0.19
        card = fig.add_axes([x, y, 0.172, 0.095])
        card.axis("off")
        card.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor="white",
                                     edgecolor="#d7e4ea", linewidth=1.2,
                                     transform=card.transAxes))
        card.text(0.07, 0.68, label, fontsize=12, fontweight="bold",
                  color=TEAL, transform=card.transAxes)
        card.text(0.07, 0.16, value, fontsize=23, fontweight="bold",
                  color=NAVY, transform=card.transAxes)


# ------------------------------------------- Página 1: distribuição e desconto
fig = plt.figure(figsize=(17.92, 10.08), dpi=100)
header(fig, 1, "Distribuição do lucro: poucos registros puxam a média",
       f"Média de US\\$ {mil(media_lucro)} mil por registro contra mediana de "
       f"US\\$ {mil(mediana_lucro)} mil — distribuição assimétrica à direita "
       f"(assimetria {br(assimetria, 2)}).")
kpi_cards(fig, [
    ("VENDAS", f"US\\$ {mi(total_vendas)} mi"),
    ("LUCRO", f"US\\$ {mi(total_lucro)} mi"),
    ("MARGEM", pct(margem)),
    ("MÉDIA / REGISTRO", f"US\\$ {mil(media_lucro)} mil"),
    ("MEDIANA / REGISTRO", f"US\\$ {mil(mediana_lucro)} mil"),
])

# visual principal ≈ 62% da largura (proporção áurea)
panel(fig, 0.035, 0.075, 0.575, 0.625,
      "Histograma do lucro por registro (700 registros)")
ax = fig.add_axes([0.085, 0.18, 0.50, 0.415])
bins = np.arange(-50000, 280001, 10000)
contagens, bordas = np.histogram(lucro, bins=bins)
centros = (bordas[:-1] + bordas[1:]) / 1000
cores = [RED if c < 0 else (GOLD if c >= 100 else TEAL) for c in centros]
ax.bar(centros, contagens, width=9.2, color=cores, zorder=2)
ax.axvline(mediana_lucro / 1000, color=NAVY, linewidth=2.6,
           label=f"mediana  US\\$ {mil(mediana_lucro)} mil")
ax.axvline(media_lucro / 1000, color=GOLD, linewidth=2.6, linestyle="--",
           label=f"média  US\\$ {mil(media_lucro)} mil")
ax.axvline(0, color=GREY, linewidth=1)
ax.annotate(f"{negativos} registros\nnegativos\n(todos Enterprise)",
            xy=(-22, 34), fontsize=12, fontweight="bold", color=RED)
ax.annotate(f"cauda direita:\n{int((lucro > 100000).sum())} registros acima\nde US\\$ 100 mil",
            xy=(128, 30), fontsize=12, fontweight="bold", color=NAVY)
ax.legend(loc="upper right", fontsize=12, frameon=False)
ax.set_xlim(-55, 275)
style(ax, "lucro por registro (US\\$ mil)", "registros")
fig.text(0.049, 0.108,
         f"Q1 US\\$ {mil(q1_lucro)} mil · Q3 US\\$ {mil(q3_lucro)} mil · desvio-padrão US\\$ {mil(desvio_lucro)} mil · "
         f"{out_total} outliers (IQR).\nOs 10% maiores registros somam {pct(top10_share)} do lucro total.",
         fontsize=11.5, color=GREY)

panel(fig, 0.63, 0.40, 0.335, 0.30,
      "Desconto × margem por registro")
ax = fig.add_axes([0.685, 0.485, 0.26, 0.155])
for nome, g in df.groupby("Segment"):
    ax.scatter(g["desconto_pct"], g["margem_registro"], s=16, alpha=0.55,
               color=SEG_COLORS[nome], label=nome, edgecolors="none")
xs = np.array([0, 15])
ax.plot(xs, intercepto + coef * xs, color=GREY, linestyle="--", linewidth=1.6)
ax.axhline(0, color=GREY, linewidth=0.9)
ax.set_xlim(-0.5, 15.5)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
style(ax, "desconto sobre venda bruta (%)", "margem do registro")
fig.text(0.644, 0.415,
         f"Pearson geral r = {br(r_desconto_margem, 2)} (fraco): a mistura de segmentos "
         "esconde o efeito.\nDentro de cada segmento, r ≈ −1,00 (Government: "
         f"{br(r_por_segmento['Government'], 2)}).",
         fontsize=11.5, color=GREY)

panel(fig, 0.63, 0.075, 0.335, 0.30,
      "Margem ponderada por faixa de desconto")
ax = fig.add_axes([0.685, 0.165, 0.26, 0.165])
rotulos = {"None": "Sem desc.", "Low": "Low", "Medium": "Medium", "High": "High"}
bars = ax.bar([rotulos[i] for i in faixas.index], faixas["margem"],
              color=[TEAL, TEAL_L, GOLD, RED], width=0.62, zorder=2)
ax.bar_label(bars, labels=[pct(v) for v in faixas["margem"]], padding=4,
             fontsize=12.5, fontweight="bold", color=NAVY)
ax.set_ylim(0, faixas["margem"].max() * 1.22)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
style(ax, "faixa de desconto (Discount Band)")
fig.text(0.644, 0.09,
         "Sem desconto: 21,9% · High: 9,1%. Desconto maior, margem menor.",
         fontsize=11.5, color=GREY)
footer(fig, 1)
fig.savefig(BASE / "imagens" / "01_distribuicao_e_desconto.png", facecolor=BG)
plt.close(fig)

# --------------------------------------------- Página 2: segmentos e outliers
fig = plt.figure(figsize=(17.92, 10.08), dpi=100)
header(fig, 2, "Segmentos: média, mediana e outliers",
       f"Government gera {pct(gov_share)} do lucro positivo; Enterprise é o único "
       f"segmento no prejuízo (US\\$ {mi(seg.loc['Enterprise', 'lucro'], 2)} mi) "
       f"e concentra os {negativos} registros negativos.")
kpi_cards(fig, [
    ("GOVERNMENT", f"US\\$ {mi(seg.loc['Government', 'lucro'], 2)} mi"),
    ("ENTERPRISE", f"US\\$ {mi(seg.loc['Enterprise', 'lucro'], 2)} mi"),
    ("MELHOR MARGEM", pct(seg["margem"].max()) + "  Channel"),
    ("OUTLIERS (IQR)", f"{out_total} de 700"),
    ("REGISTROS NEGATIVOS", f"{negativos}"),
])

panel(fig, 0.035, 0.075, 0.575, 0.625,
      "Boxplot do lucro por registro, por segmento (outliers = pontos)")
ax = fig.add_axes([0.155, 0.175, 0.43, 0.44])
ordem = ["Channel Partners", "Midmarket", "Enterprise",
         "Small Business", "Government"]
dados = [df.loc[df["Segment"] == s, "Profit"] / 1000 for s in ordem]
bp = ax.boxplot(dados, vert=False, patch_artist=True, widths=0.55,
                labels=[f"{s}\n(n={len(d)})" for s, d in zip(ordem, dados)],
                medianprops=dict(color=NAVY, linewidth=2.4),
                whiskerprops=dict(color=GREY), capprops=dict(color=GREY),
                flierprops=dict(marker="o", markersize=4.5,
                                markerfacecolor=GOLD, markeredgecolor=NAVY,
                                markeredgewidth=0.5))
for caixa, nome in zip(bp["boxes"], ordem):
    caixa.set_facecolor(SEG_COLORS[nome])
    caixa.set_alpha(0.38)
    caixa.set_edgecolor(SEG_COLORS[nome])
    caixa.set_linewidth(1.8)
ax.axvline(0, color=RED, linewidth=1.2, linestyle="--")
ax.set_xlim(-55, 275)
style(ax, "lucro por registro (US\\$ mil)", grid="x")
fig.text(0.049, 0.108,
         "Government: 39 outliers altos puxam a média. Enterprise: caixa quase toda "
         "abaixo de zero.\nChannel Partners e Midmarket: nenhum outlier — resultado estável.",
         fontsize=11.5, color=GREY)

panel(fig, 0.63, 0.40, 0.335, 0.30,
      "Média × mediana do lucro por registro")
ax = fig.add_axes([0.745, 0.465, 0.20, 0.175])
ordem2 = seg.sort_values("media_lucro").index.tolist()
y = np.arange(len(ordem2))
ax.barh(y + 0.21, seg.loc[ordem2, "media_lucro"] / 1000, height=0.38,
        color=TEAL, label="média")
ax.barh(y - 0.21, seg.loc[ordem2, "mediana_lucro"] / 1000, height=0.38,
        color=GOLD, label="mediana")
for yi, nome in zip(y, ordem2):
    for valor, dy in [(seg.loc[nome, "media_lucro"], 0.21),
                      (seg.loc[nome, "mediana_lucro"], -0.21)]:
        v = valor / 1000
        ax.text(v + 1.2 if v >= 0 else v - 1.2, yi + dy, mil(valor, 0),
                va="center", ha="left" if v >= 0 else "right", fontsize=11,
                fontweight="bold", color=NAVY)
ax.set_yticks(y)
ax.set_yticklabels(ordem2, fontsize=11)
ax.axvline(0, color=NAVY, linewidth=1)
ax.set_xlim(-14, 56)
ax.legend(loc="lower right", fontsize=11, frameon=False)
style(ax, "US\\$ mil por registro", grid="x")

panel(fig, 0.63, 0.075, 0.335, 0.30, "Leitura estatística")
leituras = [
    f"• Government: média US\\$ {mil(seg.loc['Government', 'media_lucro'])} mil ≫ mediana "
    f"US\\$ {mil(seg.loc['Government', 'mediana_lucro'])} mil\n   → poucos registros gigantes sustentam o total.",
    f"• Enterprise: média US\\$ {mil(seg.loc['Enterprise', 'media_lucro'])} mil e mediana "
    f"US\\$ {mil(seg.loc['Enterprise', 'mediana_lucro'])} mil\n   → prejuízo típico, não acidente: {negativos} de 100 registros negativos.",
    f"• Channel Partners: média ≈ mediana (US\\$ {mil(seg.loc['Channel Partners', 'media_lucro'])} mil),\n"
    f"   margem de {pct(seg.loc['Channel Partners', 'margem'])} → pequeno, estável e o mais rentável.",
    f"• Vendas × lucro (registros): r = {br(r_vendas_lucro, 2)} — vender mais acompanha\n"
    "   lucrar mais, exceto no Enterprise (r = −0,18).",
]
fig.text(0.644, 0.315, "\n\n".join(leituras), fontsize=12, color=NAVY,
         va="top", linespacing=1.45)
footer(fig, 2)
fig.savefig(BASE / "imagens" / "02_segmentos_e_outliers.png", facecolor=BG)
plt.close(fig)

# ------------------------------------------- Página 3: tendência e matriz
fig = plt.figure(figsize=(17.92, 10.08), dpi=100)
header(fig, 3, "Tendência mensal e matriz de descrição de vendas",
       "Gráfico de área modificado: vendas mensais com média móvel de 3 meses; "
       f"vendas e lucro mensais andam juntos (r = {br(r_mensal, 2)}).")
kpi_cards(fig, [
    ("MÉDIA MENSAL VENDAS", f"US\\$ {mi(mensal['vendas'].mean())} mi"),
    ("MEDIANA MENSAL", f"US\\$ {mi(mensal['vendas'].median())} mi"),
    ("PICO VENDAS · OUT/14", f"US\\$ {mi(mensal['vendas'].max())} mi"),
    ("PICO LUCRO · DEZ/14", f"US\\$ {mi(mensal['lucro'].max(), 2)} mi"),
    ("MARGEM DO PERÍODO", pct(margem)),
])

panel(fig, 0.035, 0.36, 0.575, 0.34,
      "Área: vendas por mês + média móvel de 3 meses")
ax = fig.add_axes([0.075, 0.435, 0.515, 0.20])
x = np.arange(len(mensal))
ax.fill_between(x, mensal["vendas"] / 1e6, color=TEAL, alpha=0.28, zorder=1)
ax.plot(x, mensal["vendas"] / 1e6, color=TEAL, linewidth=2.6, marker="o",
        markersize=5, markerfacecolor=NAVY, label="vendas do mês", zorder=3)
ax.plot(x, mensal["mm3_vendas"] / 1e6, color=GOLD, linewidth=3.2,
        label="média móvel (3 meses)", zorder=4)
for xi in [mensal["vendas"].idxmax(), mensal.index[-1]]:
    pos = list(mensal.index).index(xi)
    ax.annotate(f"{mi(mensal.loc[xi, 'vendas'])} mi\n{labels_mes[pos]}",
                xy=(pos, mensal.loc[xi, "vendas"] / 1e6),
                xytext=(pos - 1.6, mensal["vendas"].max() / 1e6 * 1.02),
                fontsize=11.5, fontweight="bold", color=NAVY,
                arrowprops=dict(arrowstyle="-", color=GREY))
ax.set_xticks(x[::2])
ax.set_xticklabels(labels_mes[::2], fontsize=11, rotation=28, ha="left")
ax.set_ylim(0, mensal["vendas"].max() / 1e6 * 1.22)
ax.legend(loc="upper left", fontsize=11.5, frameon=False)
style(ax, ylabel="US\\$ milhões")

panel(fig, 0.63, 0.36, 0.335, 0.34,
      "Lucro mensal + média móvel de 3 meses")
ax = fig.add_axes([0.675, 0.435, 0.27, 0.20])
ax.fill_between(x, mensal["lucro"] / 1e6, color=GOLD, alpha=0.30, zorder=1)
ax.plot(x, mensal["lucro"] / 1e6, color=GOLD, linewidth=2.6, marker="o",
        markersize=5, markerfacecolor=NAVY, label="lucro do mês", zorder=3)
ax.plot(x, mensal["mm3_lucro"] / 1e6, color=TEAL, linewidth=3.2,
        label="média móvel (3 meses)", zorder=4)
ax.set_xticks(x[::3])
ax.set_xticklabels(labels_mes[::3], fontsize=11, rotation=28, ha="left")
ax.legend(loc="upper left", fontsize=11, frameon=False)
style(ax, ylabel="US\\$ milhões")

panel(fig, 0.035, 0.075, 0.93, 0.26,
      "Matriz de descrição de vendas — estatísticas por segmento")
colunas = ["Segmento", "Registros", "Vendas (US\\$ mi)", "Lucro (US\\$ mi)",
           "Margem", "Média (US\\$ mil)", "Mediana (US\\$ mil)",
           "Desvio (US\\$ mil)", "Outliers (IQR)", "Negativos"]
linhas = []
for nome, r in seg.iterrows():
    linhas.append([nome, f"{int(r['registros'])}", mi(r["vendas"]),
                   mi(r["lucro"], 2), pct(r["margem"]),
                   mil(r["media_lucro"]), mil(r["mediana_lucro"]),
                   mil(r["desvio_lucro"]), f"{int(r['outliers_iqr'])}",
                   f"{int(r['negativos'])}"])
linhas.append(["TOTAL", "700", mi(total_vendas), mi(total_lucro, 2),
               pct(margem), mil(media_lucro), mil(mediana_lucro),
               mil(desvio_lucro), f"{out_total}", f"{negativos}"])
ax = fig.add_axes([0.06, 0.10, 0.88, 0.175])
ax.axis("off")
tabela = ax.table(cellText=linhas, colLabels=colunas, loc="center",
                  cellLoc="center", colLoc="center",
                  colWidths=[0.155, 0.085, 0.115, 0.11, 0.085, 0.11, 0.115,
                             0.105, 0.085, 0.085])
tabela.auto_set_font_size(False)
tabela.set_fontsize(12)
tabela.scale(1, 1.68)
for (linha, coluna), celula in tabela.get_celld().items():
    celula.set_edgecolor("#d7e4ea")
    if linha == 0:
        celula.set_facecolor(NAVY)
        celula.set_text_props(color="white", fontweight="bold")
    elif linha == len(linhas):
        celula.set_facecolor("#e3edf1")
        celula.set_text_props(fontweight="bold", color=NAVY)
    else:
        celula.set_facecolor("white")
        if coluna == 0:
            celula.set_text_props(fontweight="bold", color=NAVY)
            celula._text.set_ha("left")
        if linhas[linha - 1][0] == "Enterprise" and coluna in (3, 4, 5, 6):
            celula.set_text_props(color=RED, fontweight="bold")
footer(fig, 3)
fig.savefig(BASE / "imagens" / "03_tendencia_e_matriz.png", facecolor=BG)
plt.close(fig)

# ------------------------------------------------------------ saída e resumo
seg.round(2).to_csv(BASE / "dados" / "resumo_segmentos.csv", sep=";",
                    decimal=",")
print(f"registros={len(df)} vendas={total_vendas:,.2f} "
      f"lucro={total_lucro:,.2f} margem={margem:.2f}%")
print(f"lucro/registro: media={media_lucro:,.2f} mediana={mediana_lucro:,.2f} "
      f"desvio={desvio_lucro:,.2f} Q1={q1_lucro:,.2f} Q3={q3_lucro:,.2f} "
      f"min={lucro.min():,.2f} max={lucro.max():,.2f} assimetria={assimetria:.2f}")
print(f"negativos={negativos} zeros={zeros} outliers_IQR={out_total} "
      f"top10%_share={top10_share:.1f}%")
print(f"Pearson desconto x margem (geral)={r_desconto_margem:.3f} | "
      f"por segmento=" +
      ", ".join(f"{k}:{v:.3f}" for k, v in r_por_segmento.items()))
print(f"Pearson vendas x lucro={r_vendas_lucro:.3f} | mensal={r_mensal:.3f} | "
      f"Government share lucro positivo={gov_share:.1f}%")
print(seg.round(1).to_string())
print(faixas.round(2).to_string())
print(mensal.round(0).to_string())
print("Imagens geradas em", BASE / "imagens")
