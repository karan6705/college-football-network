"""Network metrics for one season.

Usage: python analysis/metrics.py <graph file> <season label> <conference attribute>
  e.g. python analysis/metrics.py data/football.gml 2000 value
Writes results/metrics_<season>.csv (columns: metric, value).
"""
import sys
import csv
import networkx as nx
from networkx.algorithms.community import modularity

from common import load_graph, conference_groups, results_path


def main(path, season, conf_attr):
    """Compute the required and extra metrics for one season and save them to results/metrics_<season>.csv."""
    G = load_graph(path, conf_attr)
    rows = []

    def add(metric, value):
        """Append one (metric, value) row to the output table."""
        rows.append((metric, value))

    add("season", season)
    add("nodes", G.number_of_nodes())
    add("edges", G.number_of_edges())
    comps = list(nx.connected_components(G))
    add("connected_components", len(comps))

    # Path-based metrics need a connected graph; if not, use the largest component.
    H = G.subgraph(max(comps, key=len)).copy()
    if len(comps) > 1:
        add("path_metrics_note", f"graph disconnected; computed on largest component ({H.number_of_nodes()} nodes)")
    add("diameter", nx.diameter(H))
    add("average_shortest_path", round(nx.average_shortest_path_length(H), 6))
    add("density", round(nx.density(G), 6))
    add("average_degree", round(2 * G.number_of_edges() / G.number_of_nodes(), 6))

    # Top 5 clustering coefficients and betweenness (ties broken by team name)
    cc = nx.clustering(G)
    for i, (t, v) in enumerate(sorted(cc.items(), key=lambda kv: (-kv[1], kv[0]))[:5], 1):
        add(f"top_clustering_{i}", f"{t} ({v:.6f})")
    bc = nx.betweenness_centrality(G)
    for i, (t, v) in enumerate(sorted(bc.items(), key=lambda kv: (-kv[1], kv[0]))[:5], 1):
        add(f"top_betweenness_{i}", f"{t} ({v:.6f})")

    # Real conference split
    groups = conference_groups(G)
    add("conferences_in_data", len(groups))
    add("modularity_real_conferences", round(modularity(G, list(groups.values())), 6))
    inside = sum(1 for u, v in G.edges() if G.nodes[u]["conference"] == G.nodes[v]["conference"])
    add("edges_inside_conferences", inside)
    add("share_edges_inside_conferences", round(inside / G.number_of_edges(), 6))

    out = results_path(f"metrics_{season}.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "value"])
        w.writerows(rows)
    for m, v in rows:
        print(f"{m:34s} {v}")
    print(f"\nSaved {out}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:4])
