"""Re-run Girvan-Newman on each season, keep the best-modularity level, and score it against the
real conferences with ARI and NMI. Also prints the top-5 betweenness and clustering nodes."""
import json, networkx as nx
from networkx.algorithms.community import girvan_newman, modularity
from sklearn.metrics import adjusted_rand_score as ari, normalized_mutual_info_score as nmi

def load(f):
    """Read a cross-check GraphML or Newman's GML and return (simple graph, {team: conference})."""
    if f.endswith(".graphml"):
        G = nx.read_graphml(f); key = "conference"
    else:
        G = nx.read_gml(f, label="label"); key = "value"
    return nx.Graph(G), {n: str(d[key]) for n, d in G.nodes(data=True)}

# Girvan-Newman results per season (written to gn_results.json).
res = {}
for f, s in [("football_2026_sr.graphml", "2026"), ("football_2025_sr.graphml", "2025"), ("football.gml", "2000")]:
    G, truth = load(f)
    best, levels = None, []
    for comms in girvan_newman(G):                 # each step = one more component
        q = modularity(G, comms); levels.append((len(comms), round(q, 4)))
        if best is None or q > best[1]: best = (comms, q)
        if len(comms) >= 16: break
    lab = {n: i for i, c in enumerate(best[0]) for n in c}
    nodes = list(G)
    y_true, y_pred = [truth[n] for n in nodes], [lab[n] for n in nodes]
    # "misplaced" here = teams outside their CONFERENCE's majority community (a strict per-conference view).
    # The count reported in the paper (2 / 4 / 19) uses the presentation's rule instead: label each COMMUNITY
    # with its majority conference and count teams whose conference differs (see make_report_figs.py).
    from collections import Counter
    maj = {c: Counter(lab[n] for n in nodes if truth[n] == c).most_common(1)[0][0] for c in set(y_true)}
    wrong = sorted(n for n in nodes if lab[n] != maj[truth[n]])
    bc = nx.betweenness_centrality(G); cc = nx.clustering(G)
    res[s] = dict(levels=levels, k=len(best[0]), Q=round(best[1], 3), ARI=round(ari(y_true, y_pred), 3),
                  NMI=round(nmi(y_true, y_pred), 3), misplaced=wrong,
                  Q_true=round(modularity(G, [{n for n in nodes if truth[n] == c} for c in set(y_true)]), 3),
                  top_bc=[(n, round(v, 4)) for n, v in sorted(bc.items(), key=lambda x: -x[1])[:5]],
                  top_cc=[(n, round(v, 3)) for n, v in sorted(cc.items(), key=lambda x: -x[1])[:5]],
                  comms={n: lab[n] for n in nodes})
    print(s, {k: v for k, v in res[s].items() if k not in ("comms", "levels")})
json.dump(res, open("gn_results.json", "w"))
