"""Our own Girvan-Newman loop, scored against the real conferences.

Usage: python analysis/girvan_newman.py <graph file> <season label> <conference attribute>
  e.g. python analysis/girvan_newman.py data/football.gml 2000 value

Algorithm
  1. Compute (unnormalized) edge betweenness on the current graph.
  2. Remove the edge with the highest betweenness.
  3. Repeat until the number of connected components goes up. That is one split / level.
  4. Keep splitting until the number of communities reaches the number of real
     conferences (override with the optional 4th argument, max communities).
  5. Modularity of every level is computed on the ORIGINAL graph; keep the best level.

Tie-breaking (fixed and documented): edges whose betweenness is equal within 1e-9 are
tied. Among tied edges we remove the one whose endpoint-name pair, each pair sorted
alphabetically, comes first alphabetically. Every removal logs how many edges were tied.

Outputs (results/): gn_<season>_removed_edges.csv, gn_<season>_communities.csv,
gn_<season>_levels.csv, gn_<season>_summary.csv
"""
import sys
import csv
import networkx as nx
from networkx.algorithms.community import modularity, girvan_newman as nx_girvan_newman
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from common import load_graph, conference_groups, results_path

# Edges whose betweenness differs by less than TOL are treated as tied.
TOL = 1e-9


def pick_edge(G):
    """Return (edge, betweenness, tied_edges) for the highest-betweenness edge, with fixed tie-break."""
    eb = nx.edge_betweenness_centrality(G, normalized=False)
    top = max(eb.values())
    tied = sorted(tuple(sorted(e)) for e, v in eb.items() if top - v <= TOL)
    return tied[0], top, tied


def tiebreak_most_valuable_edge(G):
    """Same rule, shaped for networkx's girvan_newman(most_valuable_edge=...)."""
    return pick_edge(G)[0]


def partition_key(parts):
    """Return a hashable, order-free key for a partition (a set of node groups), used to compare partitions."""
    return frozenset(frozenset(p) for p in parts)


def main(path, season, conf_attr, max_comms=None):
    """Run our Girvan-Newman loop on one season up to max_comms communities (default: number of conference groups), keep the best-modularity level, score it with ARI/NMI, check the first split against NetworkX, and save all results."""
    G0 = load_graph(path, conf_attr)
    real = conference_groups(G0)
    n_conf = len(real)
    target = int(max_comms) if max_comms else n_conf
    print(f"{season}: {G0.number_of_nodes()} nodes, {G0.number_of_edges()} edges, "
          f"{n_conf} real conferences; splitting until {target} communities")

    G = G0.copy()
    removed_rows, level_rows, partitions = [], [], {}
    n_comp = nx.number_connected_components(G)
    level = 0
    step = 0
    first_split_ties = None

    while n_comp < target and G.number_of_edges() > 0:
        level += 1
        while nx.number_connected_components(G) == n_comp:
            (u, v), b, tied = pick_edge(G)
            step += 1
            removed_rows.append({
                "level": level, "step": step, "team_a": u, "team_b": v,
                "betweenness": round(b, 6), "n_tied": len(tied),
                "tie_broken": "yes" if len(tied) > 1 else "no",
                "tied_edges": "; ".join(f"{a}-{c}" for a, c in tied) if len(tied) > 1 else "",
            })
            G.remove_edge(u, v)
        parts = sorted(nx.connected_components(G), key=lambda c: (-len(c), min(c)))
        n_comp = len(parts)
        partitions[level] = parts
        q = modularity(G0, parts)
        level_rows.append({"level": level, "communities": n_comp, "modularity": round(q, 6),
                           "edges_removed_so_far": step})
        print(f"  level {level:3d}: {n_comp:3d} communities, modularity {q:.4f}, edges removed so far {step}")

    best = max(level_rows, key=lambda r: (r["modularity"], -r["level"]))
    best_parts = partitions[best["level"]]
    print(f"Best level: {best['level']} ({best['communities']} communities, modularity {best['modularity']})")

    # ---- check first split against networkx ----
    nodes = sorted(G0.nodes())
    first_ours = partition_key(partitions[1])
    first_nx_default = partition_key(next(nx_girvan_newman(G0)))
    first_nx_same_tb = partition_key(next(nx_girvan_newman(G0, most_valuable_edge=tiebreak_most_valuable_edge)))
    matches_default = first_ours == first_nx_default
    matches_same_tb = first_ours == first_nx_same_tb
    n_ties_first = next(r["n_tied"] for r in removed_rows if r["level"] == 1)
    print(f"First split matches networkx (default tie handling): {matches_default}")
    print(f"First split matches networkx (using our tie-break):  {matches_same_tb}")

    # ---- scoring ----
    comm_of = {}
    for i, p in enumerate(best_parts, 1):
        for t in p:
            comm_of[t] = i
    true_labels = [G0.nodes[t]["conference"] for t in nodes]
    pred_labels = [comm_of[t] for t in nodes]
    ari = adjusted_rand_score(true_labels, pred_labels)
    nmi = normalized_mutual_info_score(true_labels, pred_labels)
    print(f"ARI {ari:.4f}   NMI {nmi:.4f}")

    # ---- write files ----
    with open(results_path(f"gn_{season}_removed_edges.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(removed_rows[0].keys()))
        w.writeheader(); w.writerows(removed_rows)
    with open(results_path(f"gn_{season}_communities.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["team", "community", "conference"])
        for t in nodes:
            w.writerow([t, comm_of[t], G0.nodes[t]["conference"]])
    with open(results_path(f"gn_{season}_levels.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(level_rows[0].keys()))
        w.writeheader(); w.writerows(level_rows)
    with open(results_path(f"gn_{season}_summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["season", "communities", "modularity", "ARI", "NMI", "matches_networkx",
                    "matches_networkx_same_tiebreak", "best_level", "real_conferences",
                    "first_split_tied_edges"])
        w.writerow([season, best["communities"], best["modularity"], round(ari, 6), round(nmi, 6),
                    matches_default, matches_same_tb, best["level"], n_conf, n_ties_first])
    print("Saved gn_%s_{removed_edges,communities,levels,summary}.csv in results/" % season)


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
