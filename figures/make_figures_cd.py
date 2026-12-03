"""Make figure (c), the geography numbers, and figure (d).

(c) Map: every 2026 team at its campus latitude/longitude, with conference and
    non-conference games drawn in different colors (two panels, same map).
Geography: great-circle distance of every game; median per season, and per
    conference, saved to figures/geography.csv and figures/geography_by_conference.csv.
(d) 2025 vs 2026 side by side (each season's spring layout from make_figures.py),
    nodes colored by Girvan-Newman community, the movers outlined and labeled.
    Where each mover lands is saved to figures/fig_d_movers.csv.

Usage (from the repo root):
    python figures/make_figures_cd.py

Inputs: data/football_2025.graphml, data/football_2026.graphml,
results/gn_2025_communities.csv, results/gn_2026_communities.csv,
figures/us_states_10m.json (US Atlas 3.0.1 state outlines, from
https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-10m.json).
"""

import csv
import json
import math
import os
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D

from make_figures import (DPI, SEED, TEXT_HALO, assign_styles, draw_nodes, is_independent,
                          legend_marker, load_graph, read_communities, team_name)

HERE = os.path.dirname(os.path.abspath(__file__))
CONF_GAME_COLOR = "#2a78d6"
NONCONF_GAME_COLOR = "#eb6834"
STATE_EDGE = "#9a9a9a"
STATE_FILL = "#f4f4f2"
EARTH_RADIUS_MILES = 3958.8
LOWER48_EXCLUDE = {"Alaska", "Hawaii", "Puerto Rico", "Guam", "American Samoa",
                   "Commonwealth of the Northern Mariana Islands", "United States Virgin Islands"}


# ---------- projection ----------

def albers(lon, lat, lon0=-96.0, lat0=37.5, p1=29.5, p2=45.5):
    """Albers equal-area conic projection for the lower 48 (radians in, plane units out)."""
    lon, lat, lon0, lat0, p1, p2 = map(math.radians, (lon, lat, lon0, lat0, p1, p2))
    n = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho0 = math.sqrt(c - 2 * n * math.sin(lat0)) / n
    rho = math.sqrt(c - 2 * n * math.sin(lat)) / n
    theta = n * (lon - lon0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)


# Hawaii is drawn as an inset south-west of California, at the same scale.
HAWAII_OFFSET = (-0.20, -0.14)


def project(lon, lat):
    """Project (longitude, latitude) to map coordinates; Hawai'i goes to a same-scale inset south-west of California."""
    if lon < -150:
        x = math.radians(lon + 157.5) * math.cos(math.radians(20.5))
        y = math.radians(lat - 20.5)
        return x + HAWAII_OFFSET[0], y + HAWAII_OFFSET[1]
    return albers(lon, lat)


# ---------- US outline from TopoJSON ----------

def load_state_borders(path):
    """Return a list of projected polylines: state borders for the lower 48 and Hawaii."""
    topo = json.load(open(path))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def arc_ids(geom):
        """Return the set of TopoJSON arc indices used by one state geometry (negative ids mean a reversed arc)."""
        rings = geom["arcs"] if geom["type"] == "Polygon" else [r for p in geom["arcs"] for r in p]
        return {a if a >= 0 else ~a for ring in rings for a in ring}

    keep = set()
    for geom in topo["objects"]["states"]["geometries"]:
        name = geom["properties"]["name"]
        if name not in LOWER48_EXCLUDE or name == "Hawaii":
            keep |= arc_ids(geom)
    return [[project(lon, lat) for lon, lat in arcs[i]] for i in sorted(keep)]


def draw_us(ax, borders):
    """Draw the state borders and the Hawai'i inset box on ax, with equal aspect and no axes."""
    for line in borders:
        ax.plot([p[0] for p in line], [p[1] for p in line], color=STATE_EDGE, lw=0.4, zorder=1)
    x0, y0 = HAWAII_OFFSET
    ax.add_patch(plt.Rectangle((x0 - 0.07, y0 - 0.045), 0.125, 0.085, fill=False,
                               ec=STATE_EDGE, lw=0.6, ls="--", zorder=1))
    ax.text(x0 - 0.065, y0 + 0.032, "Hawai'i (inset)", fontsize=7, color="#555", va="top")
    ax.set_aspect("equal")
    ax.axis("off")


# ---------- distances ----------

def miles(G, u, v):
    """Great-circle (haversine) distance in miles between the campuses of teams u and v."""
    la1, lo1, la2, lo2 = map(math.radians, (G.nodes[u]["latitude"], G.nodes[u]["longitude"],
                                            G.nodes[v]["latitude"], G.nodes[v]["longitude"]))
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * EARTH_RADIUS_MILES * math.asin(math.sqrt(h))


def same_conference(G, u, v, attr):
    """True if u and v share a conference in this season (independents never count as a conference)."""
    cu, cv = G.nodes[u][attr], G.nodes[v][attr]
    return cu == cv and not is_independent(cu)


def geography(seasons):
    """Compute median conference / non-conference game distances per season and per conference, and save both CSVs."""
    rows, by_conf = [], []
    for season, G in seasons.items():
        attr = f"conference_{season}"
        conf_d, non_d, per_conf = [], [], {}
        for u, v in G.edges():
            d = miles(G, u, v)
            if same_conference(G, u, v, attr):
                conf_d.append(d)
                per_conf.setdefault(G.nodes[u][attr], []).append(d)
            else:
                non_d.append(d)
        rows.append([season, len(conf_d), round(median(conf_d)), len(non_d), round(median(non_d))])
        for c, ds in sorted(per_conf.items()):
            teams = sum(G.nodes[n][attr] == c for n in G)
            by_conf.append([season, c, teams, len(ds), round(median(ds)), round(max(ds))])

    with open(os.path.join(HERE, "geography.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["season", "conference_games", "median_conference_game_miles",
                    "non_conference_games", "median_non_conference_game_miles"])
        w.writerows(rows)
    with open(os.path.join(HERE, "geography_by_conference.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["season", "conference", "teams", "conference_games",
                    "median_game_miles", "longest_game_miles"])
        w.writerows(by_conf)
    for r in rows:
        print(f"  {r[0]}: median conference game {r[2]} mi ({r[1]} games), "
              f"non-conference {r[4]} mi ({r[3]} games)")
    print("Saved figures/geography.csv and figures/geography_by_conference.csv")
    return {r[0]: r for r in rows}


# ---------- figure (c) ----------

def figure_c(G, season, geo, borders):
    """Figure (c): two US maps of one season, conference games (blue) and non-conference games (orange)."""
    attr = f"conference_{season}"
    pos = {n: project(G.nodes[n]["longitude"], G.nodes[n]["latitude"]) for n in G}
    conf_edges = [(u, v) for u, v in G.edges() if same_conference(G, u, v, attr)]
    non_edges = [(u, v) for u, v in G.edges() if not same_conference(G, u, v, attr)]
    r = geo[season]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6.4))
    panels = [(axes[0], conf_edges, CONF_GAME_COLOR,
               f"Conference games ({len(conf_edges)}), median {r[2]} miles"),
              (axes[1], non_edges, NONCONF_GAME_COLOR,
               f"Non-conference games ({len(non_edges)}), median {r[4]} miles")]
    for ax, edges, color, title in panels:
        draw_us(ax, borders)
        for u, v in edges:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=color,
                    lw=0.7, alpha=0.45, zorder=2)
        ax.scatter([pos[n][0] for n in G], [pos[n][1] for n in G], s=14, c="#222222",
                   edgecolors="white", linewidths=0.5, zorder=3)
        ax.set_title(title, fontsize=13)

    handles = [Line2D([0], [0], color=CONF_GAME_COLOR, lw=2.5, label="Conference game (same conference)"),
               Line2D([0], [0], color=NONCONF_GAME_COLOR, lw=2.5,
                      label="Non-conference game (includes all games involving independents)"),
               Line2D([0], [0], marker="o", ls="", markerfacecolor="#222222", markeredgecolor="white",
                      markersize=6, label=f"Team at campus location ({G.number_of_nodes()} teams)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=10, frameon=False)
    longer = "longer" if r[2] > r[4] else "shorter"
    fig.suptitle(f"{season} FBS schedule on the map: the median conference game ({r[2]} mi) is "
                 f"{longer} than the median non-conference game ({r[4]} mi)", fontsize=15)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    out = os.path.join(HERE, f"fig_c_{season}_map.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")


# ---------- figure (d) ----------

def community_majority(G, attr, community):
    """Map every team to the majority conference of its Girvan-Newman community (ties broken alphabetically)."""
    groups = {}
    for n, c in community.items():
        groups.setdefault(c, []).append(n)
    majority = {}
    for c, members in groups.items():
        counts = {}
        for n in members:
            counts[G.nodes[n][attr]] = counts.get(G.nodes[n][attr], 0) + 1
        best = max(counts.values())
        majority[c] = sorted(k for k, v in counts.items() if v == best)[0]
    return {n: majority[community[n]] for n in G}


def place_labels(fig, ax, items):
    """Put each label at the first nearby offset that doesn't overlap a label already placed."""
    offsets = [(0, 0.045), (0, -0.06), (0.1, 0.02), (-0.1, 0.02), (0.1, -0.05), (-0.1, -0.05),
               (0, 0.1), (0, -0.11), (0.16, 0.06), (-0.16, 0.06), (0.16, -0.08), (-0.16, -0.08)]
    renderer = fig.canvas.get_renderer()
    placed = []
    for (x, y), name in sorted(items, key=lambda it: -it[0][1]):
        for dx, dy in offsets:
            t = ax.text(x + dx, y + dy, name, fontsize=9, ha="center", va="center",
                        fontweight="bold", path_effects=TEXT_HALO, zorder=5)
            box = t.get_window_extent(renderer).expanded(1.05, 1.15)
            if not any(box.overlaps(b) for b in placed):
                break
            t.remove()
        else:
            t = ax.text(x, y + 0.045, name, fontsize=9, ha="center", va="center",
                        fontweight="bold", path_effects=TEXT_HALO, zorder=5)
            box = t.get_window_extent(renderer)
        if (dx, dy) != (0, 0.045):
            ax.plot([x, x + dx * 0.8], [y, y + dy * 0.8], color="#555", lw=0.6, zorder=4)
        placed.append(box)


def figure_d(seasons):
    """Figure (d): 2025 and 2026 side by side, colored by community majority conference, movers outlined and labeled; saves fig_d_movers.csv."""
    confs = set()
    for season, G in seasons.items():
        confs |= {G.nodes[n][f"conference_{season}"] for n in G}
    confs = sorted(confs, key=lambda c: (is_independent(c), c))
    styles = assign_styles(confs)

    landed, data = {}, {}
    for season, G in seasons.items():
        attr = f"conference_{season}"
        community = read_communities(os.path.join("results", f"gn_{season}_communities.csv"), G)
        land = community_majority(G, attr, community)
        pos = nx.spring_layout(G, seed=SEED)
        bc = nx.betweenness_centrality(G)
        bmax = max(bc.values())
        sizes = {n: 25 + 475 * bc[n] / bmax for n in G}
        movers = [n for n in G if G.nodes[n]["moved"] == "yes"]
        for n in movers:
            landed.setdefault(team_name(G, n), {})[season] = land[n]
        data[season] = (G, pos, sizes, land, movers)

    fig, axes = plt.subplots(1, 2, figsize=(16, 7.6))
    for ax, season in zip(axes, sorted(data)):
        G, pos, sizes, land, movers = data[season]
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#c8c8c8", width=0.3, alpha=0.5)
        by_style = {}
        for n in G:
            by_style.setdefault(styles[land[n]], []).append(n)
        draw_nodes(ax, G, pos, by_style, sizes, outline=set(movers), scale=0.35)
        place_labels(fig, ax, [(pos[n], team_name(G, n)) for n in movers])
        ax.set_title(f"{season}: {len(movers)} movers outlined "
                     f"({'before' if season == '2025' else 'after'} realignment)", fontsize=13)
        ax.axis("off")

    handles = [legend_marker(c, *styles[c]) for c in confs]
    handles.append(legend_marker("Mover (changes conference for 2026)", "white", "o",
                                 edge="black", width=1.8))
    fig.legend(handles=handles, loc="lower center", ncol=6, fontsize=10, frameon=False,
               title="Node color = majority conference of the team's Girvan-Newman community. "
                     "Node size = betweenness.", title_fontsize=10)
    fig.suptitle("Realignment in the schedule: movers sit with their old conference in 2025 "
                 "and with their new one in 2026", fontsize=15)
    fig.tight_layout(rect=(0, 0.11, 1, 0.97))
    out = os.path.join(HERE, "fig_d_2025_vs_2026_movers.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")

    G26 = seasons["2026"]
    old = {team_name(G26, n): G26.nodes[n]["conference_2025"] for n in G26}
    new = {team_name(G26, n): G26.nodes[n]["conference_2026"] for n in G26}
    with open(os.path.join(HERE, "fig_d_movers.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["team", "conference_2025", "conference_2026",
                    "gn_2025_community_majority", "gn_2026_community_majority"])
        for t in sorted(landed):
            w.writerow([t, old[t], new[t], landed[t].get("2025", "not FBS in 2025"), landed[t]["2026"]])
            print(f"  {t}: {old[t]} -> {new[t]}; GN 2025: {landed[t].get('2025', 'not FBS')}, "
                  f"GN 2026: {landed[t]['2026']}")
    print("Saved figures/fig_d_movers.csv")


def main():
    """Load 2025 and 2026, compute geography, and make figures (c) and (d)."""
    seasons = {s: load_graph(os.path.join("data", f"football_{s}.graphml")) for s in ("2025", "2026")}
    geo = geography(seasons)
    borders = load_state_borders(os.path.join(HERE, "us_states_10m.json"))
    figure_c(seasons["2026"], "2026", geo, borders)
    figure_d(seasons)


if __name__ == "__main__":
    main()
