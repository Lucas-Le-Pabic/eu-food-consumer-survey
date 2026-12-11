"""Final figures of the project (README and report), drawn from the result tables in report/tables.

Main set: 1 criteria (top 5), 2 trust (top 5), 3 concerns (top 5), 4 segments, 5 cost under financial strain,
6 channels by age, 7 change 2022-2025. Full versions of charts 1 to 3 go to report/figures/additional/.
Run after notebooks 03, 03b, 04 and 06.
"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

T = "report/tables/"; OUT = "report/figures/"
import os; os.makedirs(OUT + "additional", exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#a0aec0",
                     "axes.titleweight": "bold", "axes.titlesize": 13, "font.family": "DejaVu Sans"})
C = {"France": "#1a365d", "Germany": "#8a97a8", "Spain": "#dd6b20"}
INK, MUTE = "#1a202c", "#718096"
def r0(v): return int(np.floor(v + 0.5))
COUNTRIES = ["France", "Germany", "Spain"]

def legend_top(ax, labels_colors, ncol=3, y=1.0):
    h = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c, markersize=9, label=l) for l, c in labels_colors]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0, y), ncol=ncol, frameon=False, handletextpad=0.3, columnspacing=1.4)

def dotplot(df, order, labels, highlight, fname, title, subtitle, xlabel, figsize, xmax=None, label_rows=None, dim_others=False, footnote=None, label_x=None, cols=None, xlim_right=None):
    fig, ax = plt.subplots(figsize=figsize)
    n = len(order); sp = 0.30; off = {"France": sp, "Germany": 0, "Spain": -sp}
    for i, key in enumerate(order[::-1]):
        if key in highlight: ax.axhspan(i - 0.5, i + 0.5, color="#fffbea", zorder=0)
    for i, key in enumerate(order[::-1]):
        for c in COUNTRIES:
            r = df[(df.country == c) & (df.variable == key)].iloc[0]
            y = i + off[c]
            strong = (key in highlight) or not dim_others
            a = 1.0 if strong else 0.38
            ax.plot([r.ci_low, r.ci_high], [y, y], color=C[c], lw=1.6 if strong else 1.2, alpha=a, zorder=2)
            ax.plot(r.pct, y, "o", color=C[c], ms=8.5 if strong else 6.5, alpha=a, zorder=3, mec="white", mew=0.8)
            if label_rows is not None and key in label_rows:
                ax.text((label_x if label_x is not None else r.ci_high + 1.2), y, f"{r0(r.pct)}%", va="center", fontsize=9.5, color=C[c], fontweight="bold")
    if cols is not None:
        for j, c in enumerate(COUNTRIES):
            ax.text(cols[j], n - 0.35, {"France": "FR", "Germany": "DE", "Spain": "ES"}[c], ha="center", va="center", fontsize=10.5, fontweight="bold", color=C[c])
        for i, key in enumerate(order[::-1]):
            for j, c in enumerate(COUNTRIES):
                r = df[(df.country == c) & (df.variable == key)].iloc[0]
                ax.text(cols[j], i, f"{r0(r.pct)}%", ha="center", va="center", fontsize=10.5, color=C[c], fontweight="bold" if key in highlight else "normal")
    ax.set_yticks(range(n)); ax.set_yticklabels([labels[k] for k in order[::-1]])
    for t in ax.get_yticklabels(): t.set_fontweight("bold")
    ax.set_ylim(-0.6, n + (0.1 if cols is not None else -0.4))
    ax.set_xlim(0, xlim_right or xmax or 100); ax.grid(axis="x", color="#e2e8f0", lw=0.8, zorder=0); ax.set_axisbelow(True)
    if cols is not None:
        ax.set_xticks([t for t in ax.get_xticks() if 0 <= t <= (xmax or 100)]); ax.spines["bottom"].set_bounds(0, xmax or 100)
    ax.set_xlabel(xlabel, color=MUTE)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    legend_top(ax, [(c, C[c]) for c in COUNTRIES], y=1.0)
    h_ = figsize[1]
    fig.text(0.01, 1 - 0.10 / h_, title, ha="left", va="top", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.01, 1 - 0.50 / h_, subtitle, ha="left", va="top", fontsize=10.5, color=MUTE)
    if footnote: fig.text(0.01, 0.005, footnote, ha="left", fontsize=9, color=MUTE)
    fig.tight_layout(rect=(0, 0.02 if footnote else 0, 1, 1 - 1.0 / h_))
    fig.savefig(OUT + fname, dpi=150); plt.close(fig)

# 1 Criteria
q1 = pd.read_csv(T + "q1_criteria_by_country.csv"); q1["variable"] = q1["variable"].str.replace("crit_", "")
order = ["cost", "taste", "safety", "origin", "nutrition", "environment", "ethics"]
lab = {k: k.capitalize() for k in order}
dotplot(q1, order, lab, {"origin", "nutrition"}, "additional/full_1_criteria_by_country.png",
        "Cost leads in every country; origin and nutrition set the markets apart",
        "Share of adults citing each criterion among their top three when buying food, 2025 (95% CI)",
        "% of adults", (10.2, 6.2), xmax=82, cols=(89, 96, 103), xlim_right=108)

# 2 Trust
tr = pd.read_csv(T + "q3_trust_by_country.csv"); tr["variable"] = tr["variable"].str.replace("trusts_", "")
names = {"doctors": "Doctors", "univ_scientists": "University scientists", "consumer_orgs": "Consumer organisations", "farmers": "Farmers",
         "ngo": "NGOs", "national_authorities": "National authorities", "eu_institutions": "EU institutions", "industry_scientists": "Industry scientists",
         "retailers": "Retailers", "journalists": "Journalists", "food_industry": "Food industry", "influencers": "Influencers"}
order_t = tr.groupby("variable")["pct"].mean().sort_values(ascending=False).index.tolist()
dotplot(tr, order_t, names, {"doctors", "food_industry"}, "additional/full_2_trust_by_source.png",
        "Doctors are trusted everywhere; the food industry only in Spain",
        "Share trusting each source on food risks, 2025 (95% CI). Gap doctors minus industry: France 61 pts, Germany 57, Spain 32",
        "% who trust the source (answers 'don't know' excluded)", (10.6, 8.8), xmax=100, dim_others=True, cols=(108, 116, 124), xlim_right=129)

# 3 Concerns
cn = pd.read_csv(T + "q2_concerns_by_country.csv"); cn = cn[cn.variable.str.startswith("concern_")].copy()
cn["variable"] = cn["label"]
top = cn.groupby("variable")["pct"].mean().sort_values(ascending=False).head(10).index.tolist()
cn = cn[cn.variable.isin(top)]
hl = {"Additives", "Antibiotic/hormone residues in meat", "Animal diseases"}
hl = {"Additives", "Antibiotic/hormone residues in meat", "Animal diseases"} & set(top)
dotplot(cn, top, {k: k for k in top}, hl, "additional/full_3_concerns_by_country.png",
        "Pesticide residues lead everywhere; each country has its own accent",
        "Share of adults citing each topic among their top five concerns, 2025 (95% CI); only topics they had heard of",
        "% of adults", (10.8, 7.6), xmax=62, dim_others=True, cols=(68, 74, 80), xlim_right=84)


# ---------- Vertical top-5 versions ----------
import textwrap
DARK = {"France": "#1a365d", "Germany": "#566170", "Spain": "#b8530f"}
def vbars(df, order, labels, highlight, fname, title, subtitle, footnote, figsize=(10.4, 5.6), wrap=15):
    fig, ax = plt.subplots(figsize=figsize); n = len(order); bw = 0.26; off = {"France": -0.28, "Germany": 0, "Spain": 0.28}
    ymax = 0
    for i, key in enumerate(order):
        if key in highlight: ax.axvspan(i - 0.5, i + 0.5, color="#fffbea", zorder=0)
        for c in COUNTRIES:
            r = df[(df.country == c) & (df.variable == key)].iloc[0]; x = i + off[c]
            ax.bar(x, r.pct, width=bw, color=C[c], zorder=2)
            ax.errorbar(x, r.pct, yerr=[[r.pct - r.ci_low], [r.ci_high - r.pct]], fmt="none", ecolor="#4a5568", elinewidth=1, capsize=2.5, zorder=3)
            ax.text(x, r.ci_high + 1.2, f"{r0(r.pct)}%", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=DARK[c])
            ymax = max(ymax, r.ci_high)
    ax.set_xticks(range(n)); ax.set_xticklabels([textwrap.fill(labels[k], wrap, break_long_words=False) for k in order], fontsize=11)
    for t in ax.get_xticklabels(): t.set_fontweight("bold")
    ax.set_xlim(-0.55, n - 0.45); ax.set_ylim(0, ymax + 12); ax.set_yticks(range(0, (101 if ymax > 90 else int(ymax) + 1), 20 if ymax > 70 else 10)); ax.tick_params(axis="x", length=0)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%")); ax.grid(axis="y", color="#e2e8f0", lw=0.8, zorder=0); ax.set_axisbelow(True)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=C[c]) for c in COUNTRIES], labels=COUNTRIES, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False)
    h_ = figsize[1]
    fig.text(0.01, 1 - 0.10 / h_, title, ha="left", va="top", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.01, 1 - 0.50 / h_, subtitle, ha="left", va="top", fontsize=10.5, color=MUTE)
    fig.text(0.01, 0.008, footnote, ha="left", fontsize=9, color=MUTE)
    fig.tight_layout(rect=(0, 0.04, 1, 1 - 0.95 / h_)); fig.savefig(OUT + fname, dpi=150); plt.close(fig)

top5c = ["cost", "taste", "safety", "origin", "nutrition"]
vbars(q1, top5c, lab, {"origin", "nutrition"}, "1_criteria_top5.png",
      "Cost leads in every country; origin and nutrition set the markets apart",
      "Share of adults citing each criterion among their top three when buying food, 2025 (95% CI)",
      "The five most cited criteria out of seven (environment and ethics are in the full chart).")
trust5 = ["doctors", "consumer_orgs", "farmers", "retailers", "food_industry"]
vbars(tr, trust5, names, {"doctors", "food_industry"}, "2_trust_top5.png",
      "Doctors are trusted everywhere; the food industry only in Spain",
      "Share trusting each source on food risks, 2025 (95% CI). Gap doctors minus industry: France 61 pts, Germany 57, Spain 32",
      "Five of twelve sources: the most trusted third parties, retailers and the food industry (the full chart shows all twelve).")
cn5 = ["Pesticide residues", "Microplastics", "Additives", "Antibiotic/hormone residues in meat", "Animal diseases"]
vbars(cn, cn5, {**{k: k for k in cn5}, "Antibiotic/hormone residues in meat": "Antibiotic and hormone residues in meat"}, {"Additives", "Antibiotic/hormone residues in meat", "Animal diseases"}, "3_concerns_top5.png",
      "Pesticide residues lead everywhere; each country has its own accent",
      "Share of adults citing each topic among their top five concerns, 2025 (95% CI); only topics they had heard of",
      "Five of fifteen topics: the five with the highest score in at least one country (the full chart shows ten, the table all fifteen).", wrap=17)

# 4 Segments
sz = pd.read_csv(T + "q4_segment_size_by_country.csv"); sz["segment"] = sz["variable"].str.replace("seg_", "")
SC = {"Price and taste": "#805ad5", "Origin and value": "#c05621", "Health-first": "#2f855a"}
fig, ax = plt.subplots(figsize=(9.5, 4.2))
for i, c in enumerate(COUNTRIES[::-1]):
    left = 0
    for s in ["Price and taste", "Origin and value", "Health-first"]:
        v = sz[(sz.country == c) & (sz.segment == s)]["pct"].iloc[0]
        ax.barh(i, v, left=left, color=SC[s], height=0.62, edgecolor="white")
        ax.text(left + v / 2, i, f"{r0(v)}%", ha="center", va="center", color="white", fontweight="bold", fontsize=12)
        left += v
    q = sz[(sz.country == c) & (sz.segment != "Price and taste")]["pct"].sum()
    ax.text(103, i, f"{r0(q)}%", va="center", fontsize=12, fontweight="bold", color=INK)
ax.text(103, 2.55, "Quality-oriented\nsegments", fontsize=9.5, color=MUTE, va="bottom")
ax.set_yticks(range(3)); ax.set_yticklabels(COUNTRIES[::-1], fontsize=12, fontweight="bold"); ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 118); ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.spines["left"].set_visible(False)
ax.set_ylim(-0.5, 3.1)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=SC[s]) for s in SC], labels=list(SC), loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False)
fig.suptitle("\"Price and taste\" is the largest segment, but never a majority", x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK, y=0.995)
fig.text(0.01, 0.905, "Share of adults by segment (built on purchase criteria), 2025", ha="left", fontsize=10.5, color=MUTE)
fig.tight_layout(rect=(0, 0, 1, 0.87)); fig.savefig(OUT + "4_segments_by_country.png", dpi=150); plt.close(fig)

# 5 Cost under strain
cb = pd.read_csv(T + "q1_cost_by_bills_group.csv")
fig, ax = plt.subplots(figsize=(8.6, 4.6)); w = 0.36
GC = {"Struggles to pay bills": "#c05621", "Almost never struggles": "#a0aec0"}
for k, g in enumerate(GC):
    s = cb[cb.group == g].set_index("country").loc[COUNTRIES]; x = np.arange(3) + (k - 0.5) * w
    ax.bar(x, s["pct"], width=w, color=GC[g], yerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]], capsize=3, error_kw={"lw": 1, "ecolor": "#4a5568"})
    for xi, v, hi in zip(x, s["pct"], s["ci_high"]): ax.text(xi, hi + 1.8, f"{r0(v)}%", ha="center", fontsize=11.5, fontweight="bold", color=GC[g] if k == 0 else MUTE)
gaps = [cb[(cb.country == c) & (cb.group == "Struggles to pay bills")]["pct"].iloc[0] - cb[(cb.country == c) & (cb.group == "Almost never struggles")]["pct"].iloc[0] for c in COUNTRIES]
for i, g_ in enumerate(gaps): ax.text(i, 99, f"+{r0(g_)} pts", ha="center", fontsize=11, color=INK, fontweight="bold")
ax.set_xticks(range(3)); ax.set_xticklabels(COUNTRIES, fontsize=12, fontweight="bold"); ax.set_ylim(0, 108); ax.set_yticks([0, 25, 50, 75, 100])
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%")); ax.grid(axis="y", color="#e2e8f0", lw=0.8); ax.set_axisbelow(True)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=GC[g]) for g in GC], labels=list(GC), loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False)
fig.suptitle("Cost is cited 13 to 21 points more by adults under financial strain", x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK, y=0.995)
fig.text(0.01, 0.905, "% citing cost among their top three purchase criteria, 2025 (95% CI)", ha="left", fontsize=10.5, color=MUTE)
fig.tight_layout(rect=(0, 0, 1, 0.86)); fig.savefig(OUT + "5_cost_under_financial_strain.png", dpi=150); plt.close(fig)

# 6 Channels by age
ca = pd.read_csv(T + "q3_channels_by_age.csv")
fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.6), sharey=True); AC = {"15-34": "#1a365d", "55+": "#a0aec0"}
for ax, src in zip(axes, ["Social media and blogs", "Television"]):
    for k, band in enumerate(AC):
        s = ca[(ca.source == src) & (ca.age_band == band)].set_index("country").loc[COUNTRIES]; x = np.arange(3) + (k - 0.5) * 0.36
        ax.bar(x, s["pct"], width=0.36, color=AC[band], yerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]], capsize=3, error_kw={"lw": 1, "ecolor": "#4a5568"})
        for xi, v, hi in zip(x, s["pct"], s["ci_high"]): ax.text(xi, hi + 1.5, f"{r0(v)}%", ha="center", fontsize=11, fontweight="bold", color=AC[band] if k == 0 else MUTE)
    ax.set_xticks(range(3)); ax.set_xticklabels(COUNTRIES, fontsize=11.5, fontweight="bold"); ax.set_title(src, fontsize=12, loc="left", color=INK)
    ax.set_ylim(0, 85); ax.grid(axis="y", color="#e2e8f0", lw=0.8); ax.set_axisbelow(True)
axes[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
axes[0].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=AC[b]) for b in AC], labels=["Aged 15-34", "Aged 55+"], loc="upper right", frameon=False)
fig.suptitle("Social media reaches the 15-34, television the 55+", x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK, y=0.995)
fig.text(0.01, 0.915, "% using each channel to learn about food risks, 2025 (95% CI)", ha="left", fontsize=10.5, color=MUTE)
fig.tight_layout(rect=(0, 0, 1, 0.88)); fig.savefig(OUT + "6_channels_by_age.png", dpi=150); plt.close(fig)

# 7 Slope 2022 -> 2025
ch = pd.read_csv(T + "q5_change_criteria.csv")
sel = {"crit_cost": ("Cost", "#1a365d"), "crit_origin": ("Origin", "#dd6b20"), "crit_nutrition": ("Nutrition", "#2f855a")}
fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.8), sharey=True)
for ax, c in zip(axes, COUNTRIES):
    for v, (lab_, col) in sel.items():
        r = ch[(ch.country == c) & (ch.variable == v)].iloc[0]; sig = bool(r["significant"])
        ax.plot([2022, 2025], [r.pct_2022, r.pct_2025], linestyle="-" if sig else (0, (4, 3)), color=col, lw=3 if sig else 1.6, marker="o", ms=7 if sig else 5.5, alpha=1 if sig else 0.6)
        ax.text(2021.88, r.pct_2022, f"{r0(r.pct_2022)}", ha="right", va="center", fontsize=10.5, color=col, fontweight="bold" if sig else "normal")
        txt = f"{r0(r.pct_2025)}" + (f"  ({r0(r.change_pts):+d})" if sig else "")
        ax.text(2025.12, r.pct_2025, txt, ha="left", va="center", fontsize=10.5, color=col, fontweight="bold" if sig else "normal")
    ax.set_xlim(2021.2, 2026.3); ax.set_xticks([2022, 2025]); ax.set_title(c, fontsize=12.5, loc="left", color=INK, pad=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%")); ax.grid(axis="y", color="#e2e8f0", lw=0.8); ax.set_axisbelow(True)
axes[0].set_ylim(20, 75)
h = [Line2D([0], [0], color=c, lw=3, label=l) for l, c in sel.values()]
fig.legend(handles=h, loc="upper left", ncol=3, frameon=False, bbox_to_anchor=(0.005, 0.875))
fig.suptitle("Price pressure rose in France and Germany; origin fell in Germany and Spain", x=0.01, ha="left", fontsize=14, fontweight="bold", color=INK, y=0.995)
fig.text(0.01, 0.915, "% of adults citing each criterion, 2022 vs 2025. Solid lines: significant change (Holm), shown in points; dashed: not significant", ha="left", fontsize=10.5, color=MUTE)
fig.tight_layout(rect=(0, 0, 1, 0.84)); fig.savefig(OUT + "7_change_2022_2025.png", dpi=150); plt.close(fig)
print("done")
