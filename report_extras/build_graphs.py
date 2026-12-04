"""Build regular-season FBS-vs-FBS GraphML files for 2025 and 2026 from the parsed Sports-Reference
game lists (independent cross-check of the team's API-built networks).
Rules match data/build_network.py: both teams FBS, no postseason, no conference championship games."""
import csv, json, networkx as nx, collections

CHAMP_2026 = {"2026-12-04", "2026-12-05"}       # championship weekend (Army-Navy on Dec 12 stays)
# Dates of the 2025 conference championship games, which are dropped.
CHAMP_2025 = {"Dec 5, 2025", "Dec 6, 2025"}

def build(year):
    """Build the Sports-Reference cross-check graph for one season with the same rules as data/build_network.py, write football_<year>_sr.graphml, and print its counts."""
    conf = json.load(open(f"conf{year}.json"))
    conf = {t: ("Sun Belt" if c.startswith("Sun Belt") else c) for t, c in conf.items()}
    if year == 2025:
        for t in ("oregon-state", "washington-state"): conf[t] = "Pac-12"
    G = nx.Graph()
    for t, c in conf.items(): G.add_node(t, conference=c)
    for r in csv.DictReader(open(f"games{year}.csv")):
        if r["a"].startswith("FCS") or r["b"].startswith("FCS"): continue
        if r["notes"]: continue                       # bowls, playoff, named championship games
        if year == 2026 and r["week"] == "15": continue
        if year == 2025 and r["date"] in CHAMP_2025: continue
        a, b = r["a"], r["b"]
        if G.has_edge(a, b): G[a][b]["games"] += 1
        else: G.add_edge(a, b, games=1, conf_game=int(conf.get(a) == conf.get(b)))
    nx.write_graphml(G, f"football_{year}_sr.graphml")
    inside = sum(d["conf_game"] for *_, d in G.edges(data=True))
    print(year, G.number_of_nodes(), G.number_of_edges(), f"inside={inside}",
          collections.Counter(c for _, c in G.nodes(data="conference")))
build(2026); build(2025)
