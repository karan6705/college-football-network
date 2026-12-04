"""Graph statistics for 2000, 2025 and 2026, and the small-world / power-law check.

For each season:
  - basic stats: nodes, edges, density, degree (min, max, mean, standard deviation)
  - average clustering and average shortest path, compared with random graphs
    (Erdős–Rényi G(n, m), same number of nodes and edges, 50 seeds)
  - small-world coefficient sigma = (C / C_random) / (L / L_random); sigma >> 1 means small world
  - degree distribution, to check for a power law (heavy tail)

Outputs (figures/):
  graph_stats.csv         one row per season
  degree_distribution.csv number of teams with each degree, per season
  fig_e_degree_distribution.png
  scale_free_reference.csv  Barabási–Albert graph used as the power-law reference in figure (e)

Usage (from the repo root):
    python figures/make_figures_stats.py
"""

import csv
import os
from collections import Counter
from statistics import mean, pstdev

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

from make_figures import DPI, load_graph

# This figures/ folder, where outputs are saved.
HERE = os.path.dirname(os.path.abspath(__file__))
# Graph file for each season.
SEASONS = {"2000": "data/football.gml", "2025": "data/football_2025.graphml", "2026": "data/football_2026.graphml"}
COLORS = {"2000": "#8a5a2b", "2025": "#a9b5ac", "2026": "#1f6b3a"}
# Seeds of the Erdős–Rényi random graphs used as the small-world baseline (50 graphs).
RANDOM_SEEDS = range(50)


def random_baseline(n, m):
    """Average clustering and average shortest path over Erdős–Rényi graphs G(n, m), one per seed; returns (C_rand, L_rand, connected_count)."""
    cs, ls = [], []
    for seed in RANDOM_SEEDS:
        R = nx.gnm_random_graph(n, m, seed=seed)
        cs.append(nx.average_clustering(R))
        if nx.is_connected(R):
            ls.append(nx.average_shortest_path_length(R))
    return mean(cs), mean(ls), len(ls)


def main():
    """Compute graph statistics and the small-world test for each season, save the CSVs, and draw figure (e)."""
    rows, dist = [], {}
    for season, path in SEASONS.items():
        G = load_graph(path)
        n, m = G.number_of_nodes(), G.number_of_edges()
        deg = [d for _, d in G.degree()]
        C = nx.average_clustering(G)
        L = nx.average_shortest_path_length(G)
        C_r, L_r, connected = random_baseline(n, m)
        sigma = (C / C_r) / (L / L_r)
        dist[season] = Counter(deg)
        rows.append({
            "season": season, "nodes": n, "edges": m, "density": round(nx.density(G), 4),
            "degree_min": min(deg), "degree_max": max(deg), "degree_mean": round(mean(deg), 2),
            "degree_std": round(pstdev(deg), 2), "max_over_mean_degree": round(max(deg) / mean(deg), 2),
            "avg_clustering": round(C, 3), "transitivity": round(nx.transitivity(G), 3),
            "random_avg_clustering": round(C_r, 3), "clustering_ratio": round(C / C_r, 2),
            "avg_shortest_path": round(L, 3), "random_avg_shortest_path": round(L_r, 3),
            "path_ratio": round(L / L_r, 2), "small_world_sigma": round(sigma, 2),
            "diameter": nx.diameter(G), "random_graphs": len(RANDOM_SEEDS), "random_graphs_connected": connected,
        })
        r = rows[-1]
        print(f"{season}: C={r['avg_clustering']} vs random {r['random_avg_clustering']} "
              f"(x{r['clustering_ratio']}), L={r['avg_shortest_path']} vs random {r['random_avg_shortest_path']} "
              f"(x{r['path_ratio']}), sigma={r['small_world_sigma']}, degree {r['degree_min']}-{r['degree_max']} "
              f"mean {r['degree_mean']} sd {r['degree_std']}")

    with open(os.path.join(HERE, "graph_stats.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(HERE, "degree_distribution.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["season", "degree", "teams", "share_of_teams"])
        for season, c in dist.items():
            total = sum(c.values())
            for k in sorted(c):
                w.writerow([season, k, c[k], round(c[k] / total, 4)])
    print("Saved figures/graph_stats.csv and figures/degree_distribution.csv")

    # Figure (e): degree distribution (bars), and log-log against a scale-free graph of similar size
    n26, m26 = rows[-1]["nodes"], rows[-1]["edges"]
    BA = nx.barabasi_albert_graph(n26, round(m26 / n26), seed=42)
    ba = Counter(d for _, d in BA.degree())
    print(f"Barabasi-Albert reference: {BA.number_of_nodes()} nodes, {BA.number_of_edges()} edges, "
          f"degree {min(ba)}-{max(ba)}")
    with open(os.path.join(HERE, "scale_free_reference.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "seed", "nodes", "edges", "degree_min", "degree_max"])
        w.writerow(["barabasi_albert", 42, BA.number_of_nodes(), BA.number_of_edges(), min(ba), max(ba)])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.6))
    ks_all = sorted(set().union(*[set(c) for c in dist.values()]))
    width = 0.27
    for i, (season, c) in enumerate(dist.items()):
        total = sum(c.values())
        ax1.bar([k + (i - 1) * width for k in ks_all], [c.get(k, 0) / total for k in ks_all], width=width,
                color=COLORS[season], label=season, edgecolor="white", linewidth=0.6)
    ax1.set_xticks(ks_all)
    ax1.set_xlabel("Degree (FBS opponents per team)", fontsize=12)
    ax1.set_ylabel("Share of teams", fontsize=12)
    ax1.set_title("Every team plays 7 to 12 FBS opponents; most play 11", fontsize=12)

    total_ba = sum(ba.values())
    kb = sorted(ba)
    ax2.plot(kb, [ba[k] / total_ba for k in kb], ls="--", marker="o", ms=4, lw=1.4, color="#888888",
             label=f"Scale-free reference (Barabási–Albert, {n26} nodes)")
    for season, c in dist.items():
        total = sum(c.values())
        ks = sorted(c)
        ax2.plot(ks, [c[k] / total for k in ks], marker="o", lw=2.2, ms=6, color=COLORS[season], label=season)
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ticks = [5, 7, 10, 12, 20, 30, 50]
    ax2.set_xticks([t for t in ticks if t <= max(kb)])
    ax2.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax2.set_xlabel("Degree (log scale)", fontsize=12)
    ax2.set_ylabel("Share of teams (log scale)", fontsize=12)
    ax2.set_title("Log-log: a power law has a long tail (dashed); the schedule does not", fontsize=12)
    for ax in (ax1, ax2):
        ax.grid(color="#e3e6e3", lw=0.6, axis="y")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(title="Season", frameon=False, fontsize=10)
    fig.suptitle("No hubs: the schedule's degree distribution is narrow, not a power law", fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(HERE, "fig_e_degree_distribution.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
