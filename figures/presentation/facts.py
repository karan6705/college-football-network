"""Collect every number used in the final presentation from the repo's data and results.

The deck builder (build_deck.js) reads figures/presentation/facts.json, so no number
in the slides is typed by hand. Run from the repo root:

    python figures/presentation/facts.py
"""

import csv
import json
import os
import sys

import networkx as nx

# Repo root (the script is run from there).
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "figures"))
from make_figures_cd import miles  # noqa: E402

# Output file read by build_deck.js.
OUT = os.path.join(ROOT, "figures", "presentation", "facts.json")


def read_kv(path):
    """Read a two-column metric,value CSV into a dict."""
    with open(path) as f:
        return {r["metric"]: r["value"] for r in csv.DictReader(f)}


def read_rows(path):
    """Read a CSV file into a list of row dicts."""
    with open(path) as f:
        return list(csv.DictReader(f))


def split_name_value(s):
    """Split a "Team (0.123)" string from metrics CSVs into (team, value)."""
    name, value = s.rsplit(" (", 1)
    return name, float(value.rstrip(")"))


# All collected numbers, keyed by season (and a few cross-season sections).
facts = {}

# ---------- raw data and filters (2025, 2026) ----------
for season in ("2025", "2026"):
    games = json.load(open(f"data/raw/games_{season}_regular.json"))
    fbs = {t["id"] for t in json.load(open(f"data/raw/teams_fbs_{season}.json"))}
    both_fbs = [g for g in games if g["homeId"] in fbs and g["awayId"] in fbs]
    G = nx.read_graphml(f"data/football_{season}.graphml")
    kept = set()
    for _, _, d in G.edges(data=True):
        for gid in str(d["game_id"]).replace(";", ",").split(","):
            if gid.strip():
                kept.add(gid.strip())
    conf_attr = f"conference_{season}"
    facts[season] = {
        "raw_games": len(games),
        "not_both_fbs": len(games) - len(both_fbs),
        "both_fbs_games": len(both_fbs),
        "games_kept": len(kept),
        "games_dropped_after_fbs_filter": len(both_fbs) - len(kept),
        "teams": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "components": nx.number_connected_components(G),
        "conference_groups": len({d[conf_attr] for _, d in G.nodes(data=True)}),
        "api_conference_game_edges": sum(d["conference_game"] == "yes" for *_, d in G.edges(data=True)),
        "movers": sum(d["moved"] == "yes" for _, d in G.nodes(data=True)),
    }
    if season == "2026":
        facts[season]["played_edges"] = sum(d["played"] == "yes" for *_, d in G.edges(data=True))

# The 2000 network: basic counts.
G2000 = nx.read_gml("data/football.gml")
facts["2000"] = {"teams": G2000.number_of_nodes(), "edges": G2000.number_of_edges(),
                 "components": nx.number_connected_components(G2000)}

# ---------- metrics (Sarah: results/metrics_<season>.csv) ----------
for season in ("2000", "2025", "2026"):
    m = read_kv(f"results/metrics_{season}.csv")
    f = facts[season]
    f["diameter"] = int(m["diameter"])
    f["avg_shortest_path"] = round(float(m["average_shortest_path"]), 3)
    f["density"] = round(float(m["density"]), 4)
    f["avg_degree"] = round(float(m["average_degree"]), 2)
    f["edges_inside_conferences"] = int(m["edges_inside_conferences"])
    f["share_inside_pct"] = round(100 * float(m["share_edges_inside_conferences"]), 1)
    f["modularity_real"] = round(float(m["modularity_real_conferences"]), 3)
    f["conferences_in_data"] = int(m["conferences_in_data"])
    f["top_betweenness"] = [split_name_value(m[f"top_betweenness_{i}"]) for i in range(1, 6)]
    f["top_clustering"] = [split_name_value(m[f"top_clustering_{i}"]) for i in range(1, 6)]
    for i, (name, v) in enumerate(f["top_betweenness"]):
        f["top_betweenness"][i] = [name, round(v, 4)]
    for i, (name, v) in enumerate(f["top_clustering"]):
        f["top_clustering"][i] = [name, round(v, 3)]

    # ---------- Girvan-Newman (Sarah: results/gn_<season>_summary.csv) ----------
    s = read_rows(f"results/gn_{season}_summary.csv")[0]
    f["gn_communities"] = int(s["communities"])
    f["gn_modularity"] = round(float(s["modularity"]), 3)
    f["ari"] = round(float(s["ARI"]), 3)
    f["nmi"] = round(float(s["NMI"]), 3)
    f["first_split_matches_networkx"] = s["matches_networkx"] == "True"
    removed = read_rows(f"results/gn_{season}_removed_edges.csv")
    f["gn_edges_removed_total"] = len(removed)
    f["gn_tied_removals"] = sum(r["tie_broken"] == "yes" for r in removed)

    # ---------- misplaced teams (Karan: figures/fig_b_<season>_misplaced.csv) ----------
    mis = read_rows(f"figures/fig_b_{season}_misplaced.csv")
    f["misplaced"] = len(mis)
    f["misplaced_teams"] = [[r["team"], r["conference"], r["community_majority_conference"]] for r in mis]

# conference of each top-5 team, and readable names for the 2000 file (e.g. "WakeForest" -> "Wake Forest")
from make_figures import CONF_2000  # noqa: E402
import re  # noqa: E402
# All three networks, to look up each top-5 team's conference.
graphs = {"2000": nx.read_gml("data/football.gml"), "2025": nx.read_graphml("data/football_2025.graphml"),
          "2026": nx.read_graphml("data/football_2026.graphml")}
for season, G in graphs.items():
    if season == "2000":
        conf = {n: CONF_2000[d["value"]] for n, d in G.nodes(data=True)}
    else:
        conf = {d["school"]: d[f"conference_{season}"] for _, d in G.nodes(data=True)}
    for key in ("top_betweenness", "top_clustering"):
        for t in facts[season][key]:
            t.append(conf[t[0]])
            if season == "2000":
                t[0] = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", t[0])
    facts[season]["conference_sizes"] = dict(sorted(
        {c: list(conf.values()).count(c) for c in set(conf.values())}.items()))

# 2026 modularity at each Girvan-Newman level, for the modularity chart.
levels = read_rows("results/gn_2026_levels.csv")
facts["2026"]["modularity_by_communities"] = [[int(r["communities"]), round(float(r["modularity"]), 3)] for r in levels]

# 2000 misplaced teams: how many Mountain West teams joined the Pac-10 community and how many Sun Belt teams joined the SEC one.
mis2000 = facts["2000"]["misplaced_teams"]
facts["2000"]["mwc_in_pac10_community"] = sum(c == "Mountain West" and m == "Pacific Ten" for _, c, m in mis2000)
facts["2000"]["mwc_teams"] = sum(1 for n, d in G2000.nodes(data=True) if d["value"] == 7)
facts["2000"]["sunbelt_in_sec_community"] = sum(c == "Sun Belt" and m == "Southeastern" for _, c, m in mis2000)
facts["2000"]["sunbelt_teams"] = sum(1 for n, d in G2000.nodes(data=True) if d["value"] == 10)

# ---------- geography (Karan: figures/geography*.csv) ----------
for r in read_rows("figures/geography.csv"):
    f = facts[r["season"]]
    f["median_conf_game_miles"] = int(r["median_conference_game_miles"])
    f["median_nonconf_game_miles"] = int(r["median_non_conference_game_miles"])
    f["conf_games_geo"] = int(r["conference_games"])
    f["nonconf_games_geo"] = int(r["non_conference_games"])
# Median and longest conference-game distance per conference and season.
facts["by_conference"] = {}
for r in read_rows("figures/geography_by_conference.csv"):
    facts["by_conference"].setdefault(r["conference"], {})[r["season"]] = {
        "teams": int(r["teams"]), "games": int(r["conference_games"]),
        "median": int(r["median_game_miles"]), "longest": int(r["longest_game_miles"])}

# Longest Mountain West conference game in 2026 (distance and the two teams).
G26 = nx.read_graphml("data/football_2026.graphml")
longest = max(((miles(G26, u, v), G26.nodes[u]["school"], G26.nodes[v]["school"]) for u, v in G26.edges()
               if G26.nodes[u]["conference_2026"] == G26.nodes[v]["conference_2026"] == "Mountain West"))
facts["2026"]["mwc_longest_game"] = [round(longest[0]), sorted(longest[1:])]

# ---------- movers (Karan: figures/fig_d_movers.csv) ----------
movers = read_rows("figures/fig_d_movers.csv")
# Where each mover lands in each season (from fig_d_movers.csv).
facts["movers"] = {
    "total": len(movers),
    "in_both_seasons": sum(r["gn_2025_community_majority"] != "not FBS in 2025" for r in movers),
    "new_to_fbs": [r["team"] for r in movers if r["gn_2025_community_majority"] == "not FBS in 2025"],
    "with_old_conf_2025": sum(r["gn_2025_community_majority"] == r["conference_2025"] for r in movers),
    "with_new_conf_2026": sum(r["gn_2026_community_majority"] == r["conference_2026"] for r in movers),
    "to_pac12": sorted(r["team"] for r in movers if r["conference_2026"] == "Pac-12"),
    "list": [[r["team"], r["conference_2025"], r["conference_2026"]] for r in movers],
}

# ---------- graph stats, small world, degree distribution (Karan: figures/make_figures_stats.py) ----------
ints = {"nodes", "edges", "degree_min", "degree_max", "diameter", "random_graphs", "random_graphs_connected"}
for r in read_rows("figures/graph_stats.csv"):
    facts[r["season"]]["stats"] = {k: (int(v) if k in ints else float(v)) for k, v in r.items() if k != "season"}
for r in read_rows("figures/degree_distribution.csv"):
    facts[r["season"]].setdefault("degree_counts", {})[r["degree"]] = int(r["teams"])
# The Barabási–Albert reference graph used in figure (e).
ba = read_rows("figures/scale_free_reference.csv")[0]
facts["scale_free_reference"] = {k: int(v) for k, v in ba.items() if k != "model"}

json.dump(facts, open(OUT, "w"), indent=1)
print(f"Saved {OUT}")
