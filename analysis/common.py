"""Shared helpers for the analysis scripts.

load_graph(path, conf_attr) returns a simple undirected nx.Graph whose nodes are
team names and whose node attribute "conference" holds the real conference
(as a string), taken from the attribute named conf_attr.
"""
import os
import networkx as nx

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")


def load_graph(path, conf_attr):
    if path.lower().endswith(".gml"):
        raw = nx.read_gml(path)  # nodes are labelled by the "label" field
    else:
        raw = nx.read_graphml(path)
    # Collapse multigraphs / directed graphs into a simple undirected graph.
    # Repeat meetings between the same two teams count as one edge.
    G = nx.Graph()
    name_of = {}
    for n, d in raw.nodes(data=True):
        name = str(d.get("school") or d.get("label") or n)
        if conf_attr not in d:
            raise SystemExit(f"Node {name!r} has no attribute {conf_attr!r}")
        name_of[n] = name
        G.add_node(name, conference=str(d[conf_attr]))
    if len(set(name_of.values())) != len(name_of):
        raise SystemExit("Duplicate team names after loading; fix the data first.")
    for u, v in raw.edges():
        if u != v:
            G.add_edge(name_of[u], name_of[v])
    return G


def conference_groups(G):
    groups = {}
    for n, d in G.nodes(data=True):
        groups.setdefault(d["conference"], set()).add(n)
    return groups


def results_path(filename):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    return os.path.join(RESULTS_DIR, filename)
