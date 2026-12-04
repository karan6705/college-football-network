"""
small_world.py - small-world and degree-distribution tests for one season's network.

Answers two questions from the instructor's feedback on our presentation:
  1. Is the network a small world? (high clustering AND short paths, compared with random graphs)
  2. Is the degree distribution a power law?

Usage (from the repo root):
    python analysis/small_world.py data/football_2026.graphml 2026
    python analysis/small_world.py data/football_2025.graphml 2025
    python analysis/small_world.py data/football.gml 2000

Output:
    - one JSON line of statistics printed to stdout (also appended to results/small_world.jsonl)
    - results/degrees_<season>.txt, the degree of every team (one number per line)

Requires: networkx, numpy, powerlaw  (pip install powerlaw)
"""
import json
import os
import statistics
import sys

import networkx as nx
import numpy as np

N_RANDOM = 100      # number of random graphs used as the baseline for each season
# Output folder for small_world.jsonl and degrees_<season>.txt.
RESULTS_DIR = "results"


def load_graph(path):
    """Read a GraphML file (2025, 2026) or Newman's GML file (2000) and return a simple undirected graph.

    nx.Graph(...) collapses any repeated games between the same two teams onto one edge, so the graph
    matches the one used for the required metrics.
    """
    if path.endswith(".gml"):
        graph = nx.read_gml(path, label="id")
    else:
        graph = nx.read_graphml(path)
    return nx.Graph(graph)


def random_baseline(n_nodes, n_edges, n_graphs=N_RANDOM):
    """Return the mean clustering and mean shortest path of n_graphs Erdos-Renyi G(n, m) graphs.

    Each random graph has the same number of nodes and edges as the football network. If a random graph is
    disconnected, its largest connected component is used so the average shortest path is defined.
    The seed of graph i is i, so the baseline is the same on every run.
    """
    clustering_values, path_values = [], []
    for seed in range(n_graphs):
        rand_graph = nx.gnm_random_graph(n_nodes, n_edges, seed=seed)
        if not nx.is_connected(rand_graph):
            largest = max(nx.connected_components(rand_graph), key=len)
            rand_graph = rand_graph.subgraph(largest)
        clustering_values.append(nx.average_clustering(rand_graph))
        path_values.append(nx.average_shortest_path_length(rand_graph))
    return statistics.mean(clustering_values), statistics.mean(path_values)


def power_law_test(degrees):
    """Fit a discrete power law to the degrees and compare it with exponential and lognormal fits.

    Uses the powerlaw package (Alstott et al., 2014), which follows Clauset, Shalizi and Newman (2009).
    xmin is fixed at the smallest degree so the whole distribution is tested (with only 3-6 distinct degree
    values, letting the package search for xmin leaves too few points to fit).
    distribution_compare returns R (log-likelihood ratio, normalized) and p. R < 0 with small p means the
    power law fits WORSE than the alternative.
    """
    import powerlaw
    fit = powerlaw.Fit(degrees, discrete=True, xmin=int(degrees.min()), verbose=False)
    r_exp, p_exp = fit.distribution_compare("power_law", "exponential", normalized_ratio=True)
    r_logn, p_logn = fit.distribution_compare("power_law", "lognormal", normalized_ratio=True)
    return dict(alpha=round(fit.power_law.alpha, 2), pl_vs_exp_R=round(r_exp, 2), pl_vs_exp_p=round(p_exp, 4),
                pl_vs_logn_R=round(r_logn, 2), pl_vs_logn_p=round(p_logn, 4))


def main(path, season):
    """Compute every statistic for one season, print it as JSON and save it under results/."""
    graph = load_graph(path)
    n_nodes, n_edges = graph.number_of_nodes(), graph.number_of_edges()

    clustering = nx.average_clustering(graph)              # mean of the local clustering coefficients (C)
    transitivity = nx.transitivity(graph)                  # global clustering: 3 x triangles / connected triples
    avg_path = nx.average_shortest_path_length(graph)      # L, in games
    clustering_rand, avg_path_rand = random_baseline(n_nodes, n_edges)
    sigma = (clustering / clustering_rand) / (avg_path / avg_path_rand)   # small-world index; > 1 = small world

    degrees = np.array([deg for _, deg in graph.degree()])  # number of FBS opponents of each team
    stats = dict(season=season, n=n_nodes, m=n_edges, diameter=nx.diameter(graph),
                 density=round(nx.density(graph), 4),
                 assortativity=round(nx.degree_assortativity_coefficient(graph), 3),
                 C=round(clustering, 3), transitivity=round(transitivity, 3), L=round(avg_path, 3),
                 C_rand=round(clustering_rand, 3), L_rand=round(avg_path_rand, 3),
                 C_ratio=round(clustering / clustering_rand, 1), sigma=round(sigma, 1),
                 deg_min=int(degrees.min()), deg_max=int(degrees.max()), deg_mean=round(degrees.mean(), 2),
                 deg_cv=round(degrees.std() / degrees.mean(), 3))   # coefficient of variation of degree
    stats.update(power_law_test(degrees))

    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(os.path.join(RESULTS_DIR, "small_world.jsonl"), "a") as out:
        out.write(json.dumps(stats) + "\n")
    np.savetxt(os.path.join(RESULTS_DIR, f"degrees_{season}.txt"), degrees, fmt="%d")
    print(json.dumps(stats))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python analysis/small_world.py <graph file> <season label>")
    main(sys.argv[1], sys.argv[2])
