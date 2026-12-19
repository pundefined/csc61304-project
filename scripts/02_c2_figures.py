"""C2 figures: rebuilds the notebook's cleaned data (B3 steps) and saves EDA charts to runs/c2_figures/.
Run from the project folder: .venv/bin/python scripts/02_c2_figures.py   (does not touch the notebook)"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

out = Path("runs/c2_figures"); out.mkdir(parents=True, exist_ok=True)
MADE, FAIL = "#2a6fb0", "#d9731a"          # blue / orange: colourblind-safe pair
plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 100})

# ---- same cleaning as notebook B3 ----
df = pd.read_csv("data_work/working_sample.csv.gz", low_memory=False)
cols = ["Squat1Kg","Squat2Kg","Squat3Kg","Bench1Kg","Bench2Kg","Bench3Kg","Deadlift1Kg","Deadlift2Kg","Deadlift3Kg"]
for c in cols:
    n = c.replace("Kg", "")
    df[n + "_abs"] = df[c].abs()
    df[n + "_made"] = np.where(df[c].isna(), np.nan, (df[c] > 0).astype(float))
df["made_d3"] = df["Deadlift3_made"].eq(1).astype(int)
df = df.drop_duplicates()
df = df[df["Age"].notna()]
df = df[~df["Equipment"].isin(["Straps", "Unlimited", "Multi-ply"])]
absc = [c.replace("Kg", "_abs") for c in cols]
df = df[~((df["Age"] < 10) | (df["BodyweightKg"] < 30) | (df[absc] < 20).any(axis=1))]
df["Tested"] = df["Tested"].fillna("No")
df["D3_D2_ratio"] = df["Deadlift3_abs"] / df["Deadlift2_abs"]
print("rows after cleaning:", len(df), "(expect 100,804)")
num = ["Age","BodyweightKg","Best3SquatKg","Best3BenchKg","Squat1_abs","Squat2_abs","Squat3_abs","Bench1_abs","Bench2_abs",
       "Bench3_abs","Deadlift1_abs","Deadlift2_abs","Deadlift3_abs","Squat1_made","Squat2_made","Squat3_made","Bench1_made",
       "Bench2_made","Bench3_made","Deadlift1_made","Deadlift2_made","D3_D2_ratio"]
made, fail = df[df.made_d3 == 1], df[df.made_d3 == 0]

def save(name):
    plt.tight_layout(); plt.savefig(out / name, dpi=200); plt.close()

# 1. Histograms
fig, ax = plt.subplots(2, 2, figsize=(9, 6))
for a, (c, lab) in zip(ax.ravel(), [("Age", "Age (years)"), ("BodyweightKg", "Bodyweight (kg)"),
                                    ("Deadlift3_abs", "Third deadlift attempt (kg)"), ("D3_D2_ratio", "Third / second deadlift weight (values above 1.2 pooled in last bin)")]):
    a.hist(df[c].dropna().clip(upper=1.2) if c == "D3_D2_ratio" else df[c].dropna(), bins=50, color=MADE, edgecolor="white", linewidth=0.3)
    a.axvline(df[c].median(), color="black", ls="--", lw=1, label=f"median {df[c].median():.1f}" if c != "D3_D2_ratio" else f"median {df[c].median():.3f}")
    a.set_xlabel(lab); a.set_ylabel("Rows"); a.legend(frameon=False)
save("c2_histograms.png")

# 2. Boxplots by outcome
fig, ax = plt.subplots(1, 4, figsize=(11, 4))
for a, (c, lab) in zip(ax, [("D3_D2_ratio", "Third / second deadlift"), ("Deadlift3_abs", "Third deadlift (kg)"),
                            ("Age", "Age (years)"), ("BodyweightKg", "Bodyweight (kg)")]):
    bp = a.boxplot([fail[c].dropna(), made[c].dropna()], tick_labels=["Failed", "Made"], patch_artist=True, widths=0.6,
                   flierprops={"markersize": 2, "alpha": 0.25}, medianprops={"color": "black"})
    for p, col in zip(bp["boxes"], [FAIL, MADE]): p.set_facecolor(col); p.set_alpha(0.8)
    a.set_title(lab, fontsize=10); a.grid(axis="x", visible=False)
    if c == "D3_D2_ratio": a.set_ylim(0.99, 1.25); a.set_title(lab + "\n(axis cut at 1.25)", fontsize=10)
save("c2_boxplots_by_outcome.png")

# 3. Correlation heatmap (Pearson, numeric features + target)
corr = df[num + ["made_d3"]].corr()
fig, ax = plt.subplots(figsize=(11, 9.5))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
names = [n.replace("_abs", " kg").replace("_made", " made").replace("Kg", "") for n in corr.columns]
ax.set_xticks(range(len(names)), names, rotation=90, fontsize=8); ax.set_yticks(range(len(names)), names, fontsize=8)
for i in range(len(names)):
    for j in range(len(names)):
        v = corr.iloc[i, j]
        if not np.isnan(v): ax.text(j, i, f"{v:.1f}".replace("0.", ".").replace("-.", "-."), ha="center", va="center", fontsize=5.5,
                                    color="white" if abs(v) > 0.6 else "#333")
ax.grid(False); plt.colorbar(im, shrink=0.7, label="Pearson r")
save("c2_correlation_heatmap.png")

# 4. Class distribution + made rate by key groups
fig, ax = plt.subplots(1, 3, figsize=(12, 3.8), gridspec_kw={"width_ratios": [1, 1, 1.3]})
n = df.made_d3.value_counts().sort_index()
b = ax[0].bar(["Failed", "Made"], n.values, color=[FAIL, MADE], width=0.6)
for r, v in zip(b, n.values): ax[0].text(r.get_x() + r.get_width()/2, v, f"{v:,}\n({v/len(df):.1%})", ha="center", va="bottom", fontsize=9)
ax[0].set_ylim(0, n.max() * 1.2); ax[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")); ax[0].set_ylabel("Rows"); ax[0].set_title("Target: third deadlift", fontsize=10); ax[0].grid(axis="x", visible=False)
g = df.groupby("Deadlift2_made").made_d3.agg(["mean", "size"])
ax[1].bar(["Failed 2nd", "Made 2nd"], g["mean"], color=MADE, width=0.6)
for i, (m, s) in enumerate(zip(g["mean"], g["size"])): ax[1].text(i, m, f"{m:.1%}\n(n={s:,})", ha="center", va="bottom", fontsize=9)
ax[1].axhline(df.made_d3.mean(), color="black", ls="--", lw=1); ax[1].set_ylim(0, 1.05); ax[1].set_title("Made rate by second deadlift", fontsize=10); ax[1].grid(axis="x", visible=False)
grp = pd.concat([df.groupby("Sex").made_d3.agg(["mean", "size"]).query("size>=1000").rename(lambda s: f"Sex: {s}"),
                 df.groupby("Equipment").made_d3.agg(["mean", "size"]).rename(lambda s: f"Equip: {s}"),
                 df.groupby("Tested").made_d3.agg(["mean", "size"]).rename(lambda s: f"Tested: {s}")])
ax[2].barh(grp.index[::-1], grp["mean"][::-1], color=MADE, height=0.6)
for i, (m, s) in enumerate(zip(grp["mean"][::-1], grp["size"][::-1])): ax[2].text(m, i, f" {m:.1%} (n={s:,})", va="center", fontsize=8)
ax[2].axvline(df.made_d3.mean(), color="black", ls="--", lw=1); ax[2].set_xlim(0, 1); ax[2].set_title("Made rate by group (dashed = overall)", fontsize=10); ax[2].grid(axis="y", visible=False)
save("c2_class_distribution.png")

# 5. Scatter plots
s = df.sample(6000, random_state=42)
fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
for a, (x, y, xl, yl) in zip(ax[:2], [("Deadlift2_abs", "Deadlift3_abs", "Second deadlift (kg)", "Third deadlift (kg)"),
                                      ("BodyweightKg", "Deadlift3_abs", "Bodyweight (kg)", "Third deadlift (kg)")]):
    for lab, col, sub in [("Failed", FAIL, s[s.made_d3 == 0]), ("Made", MADE, s[s.made_d3 == 1])]:
        a.scatter(sub[x], sub[y], s=5, alpha=0.35, color=col, label=lab, linewidths=0)
    a.set_xlabel(xl); a.set_ylabel(yl)
ax[0].plot([50, 450], [50, 450], color="black", lw=0.8, ls="--"); ax[0].legend(frameon=False, markerscale=3)
ax[0].set_title("Random 6,000 rows; dashed = no increase", fontsize=9)
bins = pd.cut(df.D3_D2_ratio, [1, 1.01, 1.02, 1.03, 1.04, 1.05, 1.06, 1.08, 1.10, 1.15, 5], include_lowest=True)
r = df.groupby(bins, observed=True).made_d3.agg(["mean", "size"])
ax[2].plot(range(len(r)), r["mean"], marker="o", color=MADE)
ax[2].set_xticks(range(len(r)), [f"{i.left:g}-{i.right:g}" if i.right < 5 else f">{i.left:g}" for i in r.index], rotation=45, fontsize=8)
ax[2].set_xlabel("Third / second deadlift weight"); ax[2].set_ylabel("Share made"); ax[2].set_ylim(0, 1)
ax[2].set_title("Made rate vs size of the jump", fontsize=9)
save("c2_scatter_plots.png")
print(pd.Series({"made_rate": df.made_d3.mean(), "r(D2,D3)": df.Deadlift2_abs.corr(df.Deadlift3_abs),
                 "r(ratio,target)": df.D3_D2_ratio.corr(df.made_d3), "r(D2made,target)": df.Deadlift2_made.corr(df.made_d3),
                 "r(Age,target)": df.Age.corr(df.made_d3)}).round(3))
print(r.round(3))
