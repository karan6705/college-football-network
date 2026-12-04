"""Validate the network files before any analysis runs.

Checks, for each season:
  - the file opens in NetworkX and is one connected component
  - no team appears twice (one node per school)
  - every node has a conference and, for 2025/2026, a campus latitude and longitude
  - every 2025/2026 edge has at least one CFBD game ID

Usage (from the repo root):
    python data/validate.py

Exit code 0 if every check passes, 1 otherwise.
"""

import sys

import networkx as nx

# (graph file, season label, node attribute holding the conference)
SEASONS = [("data/football.gml", "2000", "value"),
           ("data/football_2025.graphml", "2025", "conference_2025"),
           ("data/football_2026.graphml", "2026", "conference_2026")]


def load(path):
    """Read a .gml (2000) or .graphml (2025, 2026) file and return it as a simple undirected graph."""
    graph = nx.read_gml(path) if path.endswith(".gml") else nx.read_graphml(path)
    return nx.Graph(graph)


def check_season(path, season, conf_attr):
    """Run every check on one season; print each result and return True only if all pass."""
    graph = load(path)
    names = [d.get("school", n) for n, d in graph.nodes(data=True)]   # 2000 has no "school": the node id is the name
    has_location = season != "2000"                                    # Newman's 2000 file has no coordinates
    checks = {
        "one connected component": nx.number_connected_components(graph) == 1,
        "no duplicate teams": len(names) == len(set(names)),
        "every team has a conference": all(d.get(conf_attr) not in (None, "") for _, d in graph.nodes(data=True)),
    }
    if has_location:
        checks["every team has a latitude and longitude"] = all(
            d.get("latitude") is not None and d.get("longitude") is not None for _, d in graph.nodes(data=True))
        checks["every edge has a game ID"] = all(str(d.get("game_id", "")).strip() for *_, d in graph.edges(data=True))
    print(f"{season}: {graph.number_of_nodes()} teams, {graph.number_of_edges()} edges")
    for name, passed in checks.items():
        print(f"  {'PASS' if passed else 'FAIL'}  {name}")
    return all(checks.values())


def main():
    """Validate every season and exit with code 1 if any check fails."""
    results = [check_season(path, season, attr) for path, season, attr in SEASONS]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
