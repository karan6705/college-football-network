"""Figures for the final report. Run from the rebuild folder after gn_check.py.
Every figure: title, legend or direct labels, 300 dpi, fixed layout seed 42."""
import json, collections, networkx as nx, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from networkx.algorithms.community import girvan_newman, modularity

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#888", "axes.labelcolor": "#333",
                     "xtick.color": "#555", "ytick.color": "#555", "axes.titleweight": "bold",
                     "axes.titlesize": 10})
SEASON = {"2026": "#257de0", "2025": "#f47230", "2000": "#00b894"}       # validated slots 1-3
CAT8 = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRAY = "#9a9a9a"
# Inputs: Girvan-Newman results and small-world statistics produced by gn_check.py and small_world.py.
res = json.load(open("gn_results.json"))
sw = {json.loads(l)["season"]: json.loads(l) for l in open("smallworld.jsonl")}

def load(s):
    """Return (simple graph, {team: conference name}) for a season, mapping Newman's 2000 codes to names."""
    if s == "2000":
        G = nx.read_gml("football.gml", label="label"); names = {
            0: "Atlantic Coast", 1: "Big East", 2: "Big Ten", 3: "Big 12", 4: "Conference USA",
            5: "Independents", 6: "Mid-American", 7: "Mountain West", 8: "Pacific Ten", 9: "SEC",
            10: "Sun Belt", 11: "Western Athletic"}
        return nx.Graph(G), {n: names[d["value"]] for n, d in G.nodes(data=True)}
    G = nx.read_graphml(f"football_{s}_sr.graphml")
    return nx.Graph(G), {n: ("Independents" if d["conference"] == "Ind" else d["conference"]) for n, d in G.nodes(data=True)}

def style_map(confs):
    """Color x marker composite encoding: 8 hues as circles, then the same hues as squares; Independents gray."""
    order = sorted(c for c in confs if c != "Independents")
    sm = {c: (CAT8[i % 8], "o" if i < 8 else "s") for i, c in enumerate(order)}
    sm["Independents"] = (GRAY, "D"); return sm

def network_panel(s, fname, title):
    """Draw the report's side-by-side network figure for one season (real conferences vs Girvan-Newman communities, misplaced teams outlined) and save it as fname."""
    G, truth = load(s); comms = res[s]["comms"]; sm = style_map(set(truth.values()))
    pos = nx.spring_layout(G, seed=42, k=0.35, iterations=200)
    bc = nx.betweenness_centrality(G); size = {n: 25 + 2200 * bc[n] for n in G}
    # community -> majority conference, so communities wear their conference's style
    maj = {}
    for c in set(comms.values()):
        members = [n for n in G if comms[n] == c]
        maj[c] = collections.Counter(truth[n] for n in members).most_common(1)[0][0]
    wrong = [n for n in G if maj[comms[n]] != truth[n]]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9))
    for ax, lab, sub in [(axes[0], truth, "Real conferences"), (axes[1], {n: maj[comms[n]] for n in G}, "Girvan-Newman communities")]:
        nx.draw_networkx_edges(G, pos, ax=ax, width=0.35, alpha=0.25, edge_color="#777")
        for c, (col, mk) in sm.items():
            ns = [n for n in G if lab[n] == c]
            if ns: nx.draw_networkx_nodes(G, pos, nodelist=ns, node_color=col, node_shape=mk, ax=ax,
                                          node_size=[size[n] for n in ns], edgecolors="white", linewidths=0.6)
        if ax is axes[1]:
            nx.draw_networkx_nodes(G, pos, nodelist=wrong, node_color="none", node_size=[size[n] * 2.6 for n in wrong],
                                   edgecolors="#111", linewidths=1.3, ax=ax)
        ax.set_title(sub); ax.axis("off")
    for n in sorted(G, key=lambda x: -bc[x])[:2]:
        axes[0].annotate(n.replace("-", " ").title() if s != "2000" else n, pos[n], xytext=(-10, -14),
                         textcoords="offset points", fontsize=7.5, color="#222")
    handles = [plt.Line2D([], [], marker=mk, ls="", color=col, markersize=7, label=c) for c, (col, mk) in sm.items()]
    handles.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor="none", markeredgecolor="#111", markersize=9,
                              label=f"Outside its conference's community ({len(wrong)})"))
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=7.5)
    fig.suptitle(title, fontweight="bold", fontsize=11)
    fig.tight_layout(rect=(0, 0.12, 1, 0.95)); fig.savefig(fname, dpi=300); plt.close(fig)
    return wrong

# Figures 1 and 5: network panels for 2026 and 2000 (each returns its misplaced teams).
w26 = network_panel("2026", "figs/fig1_2026_network.png", "2026 FBS network (node size = betweenness)")
w00 = network_panel("2000", "figs/fig5_2000_network.png", "2000 Division I-A network (node size = betweenness)")
print("misplaced 2026:", w26); print("misplaced 2000:", len(w00), w00)

# Fig 2: degree distributions, small multiples on one shared axis
fig, axes = plt.subplots(1, 3, figsize=(10, 2.8), sharey=True)
for ax, s in zip(axes, ["2000", "2025", "2026"]):
    G, _ = load(s); deg = [d for _, d in G.degree()]; cnt = collections.Counter(deg)
    ks = list(range(6, 14)); vals = [cnt.get(k, 0) for k in ks]
    ax.bar(ks, vals, color=SEASON[s], width=0.8)
    for k, v in zip(ks, vals):
        if v: ax.text(k, v + 2, str(v), ha="center", fontsize=7.5, color="#333")
    ax.set_title(f"{s}  (mean {np.mean(deg):.2f}, range {min(deg)}-{max(deg)})"); ax.set_xlabel("Degree (FBS opponents)")
    ax.set_xticks(ks); ax.grid(axis="y", color="#eee"); ax.set_axisbelow(True)
axes[0].set_ylabel("Number of teams")
fig.suptitle("Degree distributions: narrow and capped by the schedule, not heavy-tailed", fontweight="bold", fontsize=11)
fig.tight_layout(); fig.savefig("figs/fig2_degree.png", dpi=300); plt.close(fig)

# Fig 3: small world - clustering and path length vs random graphs with the same n and m
fig, axes = plt.subplots(1, 2, figsize=(10, 2.9))
# Bar positions for the three seasons and the bar width.
seasons = ["2000", "2025", "2026"]; x = np.arange(3); wdt = 0.36
for ax, (a, b, lab) in zip(axes, [("C", "C_rand", "Average clustering coefficient"), ("L", "L_rand", "Average shortest path (games)")]):
    real = [sw[s][a] for s in seasons]; rnd = [sw[s][b] for s in seasons]
    ax.bar(x - wdt / 2 - 0.01, real, wdt, color=[SEASON[s] for s in seasons], label="Football network")
    ax.bar(x + wdt / 2 + 0.01, rnd, wdt, color="#cfcfcf", label="Random graph, same n and m (mean of 100)")
    for i in range(3):
        ax.text(x[i] - wdt / 2, real[i], f"{real[i]:.3f}", ha="center", va="bottom", fontsize=7.5)
        ax.text(x[i] + wdt / 2, rnd[i], f"{rnd[i]:.3f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x, seasons); ax.set_title(lab); ax.grid(axis="y", color="#eee"); ax.set_axisbelow(True)
axes[0].set_ylim(0, 0.5); axes[1].set_ylim(0, 3.0)
fig.legend(handles=[plt.Rectangle((0,0),1,1,color="#555"), plt.Rectangle((0,0),1,1,color="#cfcfcf")],
           labels=["Football network (color = season)", "Random graph, same n and m (mean of 100)"],
           loc="lower center", ncol=2, frameon=False, fontsize=8)
fig.suptitle("Small-world test: clustering is about 4x random while paths stay about as short", fontweight="bold", fontsize=11)
fig.tight_layout(rect=(0, 0.08, 1, 1)); fig.savefig("figs/fig3_smallworld.png", dpi=300); plt.close(fig)

# Fig 4: modularity at each Girvan-Newman level
fig, ax = plt.subplots(figsize=(7.4, 3.1))
for s in seasons:
    lv = res[s]["levels"]; ks = [k for k, _ in lv]; qs = [q for _, q in lv]
    ax.plot(ks, qs, color=SEASON[s], lw=2, marker="o", ms=4)
    kb = res[s]["k"]; qb = res[s]["Q"]
    ax.plot([kb], [qb], marker="o", ms=9, mfc="none", mec="#111", mew=1.2)
    ax.annotate(f"{s} (best: {kb} groups, Q={qb:.3f})", (ks[-1], qs[-1]), xytext=(6, {"2026": 4, "2025": -6, "2000": 2}[s]),
                textcoords="offset points", fontsize=7.5, color="#222", va="center")
ax.set_xlabel("Number of communities"); ax.set_ylabel("Modularity Q"); ax.grid(color="#eee")
ax.set_title("Girvan-Newman: modularity at each split (circle = level kept)"); ax.set_xlim(1.5, 20.5); ax.set_xticks(range(2, 17, 2))
fig.tight_layout(); fig.savefig("figs/fig4_modularity.png", dpi=300); plt.close(fig)
print("done")

# Fig 6: median conference-game distance by conference (values from the team's figures/geography_by_conference.csv)
geo = [("Mountain West",611,912),("Big 12",766,837),("Pac-12",331,718),("American",686,657),("Conference USA",673,641),
       ("ACC",516,604),("Big Ten",623,550),("SEC",412,381),("Sun Belt",357,321),("Mid-American",199,231)]
# Figure 6 axes, bar positions (one row per conference) and bar height.
fig, ax = plt.subplots(figsize=(7.4, 3.3)); y = np.arange(len(geo))[::-1]; h = 0.38
ax.barh(y + h/2 + 0.01, [g[1] for g in geo], h, color=SEASON["2025"], label="2025")
ax.barh(y - h/2 - 0.01, [g[2] for g in geo], h, color=SEASON["2026"], label="2026")
for yi, g in zip(y, geo):
    ax.text(g[1] + 8, yi + h/2, str(g[1]), va="center", fontsize=7); ax.text(g[2] + 8, yi - h/2, str(g[2]), va="center", fontsize=7)
ax.set_yticks(y, [g[0] for g in geo]); ax.set_xlabel("Median conference-game distance (miles)")
ax.grid(axis="x", color="#eee"); ax.set_axisbelow(True); ax.legend(frameon=False, loc="lower right")
ax.set_title("Realignment stretched the Mountain West and Pac-12")
fig.tight_layout(); fig.savefig("figs/fig6_geography.png", dpi=300); plt.close(fig)
