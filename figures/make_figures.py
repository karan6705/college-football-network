"""Make figures (a) and (b) for one season of the college football network.

(a) Spring layout, nodes colored by conference, node size by betweenness centrality.
(b) Same node positions, nodes colored by Girvan-Newman community (read from
    results/gn_<season>_communities.csv). Teams whose community's majority
    conference differs from their own conference are outlined and labeled.

Usage:
    python figures/make_figures.py data/football.gml 2000 value
    python figures/make_figures.py data/football_2026.graphml 2026 conference_2026

See figures/README.md for details.
"""

import argparse
import csv
import os
import re
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D

# Fixed layout seed (figures never change between runs) and PNG resolution.
SEED = 42
DPI = 300

# Conference codes in Newman's football.gml ("value" attribute), from football.txt.
CONF_2000 = {
    0: "Atlantic Coast", 1: "Big East", 2: "Big Ten", 3: "Big Twelve",
    4: "Conference USA", 5: "Independents", 6: "Mid-American", 7: "Mountain West",
    8: "Pacific Ten", 9: "Southeastern", 10: "Sun Belt", 11: "Western Athletic",
}

# Categorical hues in fixed order: groups 1-8 are circles in the eight base
# hues, groups 9-12 are squares in four darker hues, so neighbors like ACC and
# SEC differ in both color and shape. Every group gets a unique color + shape pair.
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
          "#e87ba4", "#008300", "#6250d6", "#e34948",
          "#1c2f73", "#8a5a2b", "#0e6f7a", "#8a2a5c"]
# Marker shapes: groups 1-8 circles, 9-16 squares, and so on, so every group has a unique color + shape.
SHAPES = ["o", "s", "^", "D"]
INDEPENDENT_COLOR = "#8c8c8c"
EDGE_COLOR = "#bdbdbd"
# White outline drawn behind label text so names stay readable over edges.
TEXT_HALO = [pe.withStroke(linewidth=2.5, foreground="white")]


def load_graph(path):
    """Read a .gml or .graphml file and return it as a simple undirected graph."""
    if path.endswith(".gml"):
        G = nx.read_gml(path)
    else:
        G = nx.read_graphml(path)
    return nx.Graph(G)


def team_name(G, n):
    """Return the display name of node n: the "school" attribute, or for 2000 the node id with spaces
    added between words (Newman's file writes "BrighamYoung" for Brigham Young)."""
    if "school" in G.nodes[n]:
        return str(G.nodes[n]["school"])
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", str(n))


def conference(G, n, attr):
    """Return node n's conference name; for 2000 the numeric "value" code is mapped through CONF_2000."""
    value = G.nodes[n].get(attr)
    if attr == "value":
        return CONF_2000[int(value)]
    return str(value) if value not in (None, "") else "Unknown"


def is_independent(name):
    """True if a conference label means "independent" (no conference)."""
    return "independ" in name.lower() or name.lower().startswith("fbs ind")


def assign_styles(groups):
    """Map each group name to (color, shape) in fixed order. Independents are gray."""
    styles, i = {}, 0
    for g in groups:
        if is_independent(g):
            styles[g] = (INDEPENDENT_COLOR, "o")
        else:
            styles[g] = (COLORS[i % len(COLORS)], SHAPES[(i // 8) % len(SHAPES)])
            i += 1
    return styles


def draw_nodes(ax, G, pos, nodes_by_style, sizes, outline=None, scale=1.0, outline_lw=2.2):
    """Scatter nodes grouped by (color, shape); outlined nodes get a black edge of width outline_lw
    (shrunk with scale); scale shrinks sizes for small panels."""
    outline = outline or set()
    for (color, shape), nodes in nodes_by_style.items():
        if not nodes:
            continue
        ax.scatter(
            [pos[n][0] for n in nodes], [pos[n][1] for n in nodes],
            s=[sizes[n] * scale for n in nodes], c=color, marker=shape,
            edgecolors=["black" if n in outline else "white" for n in nodes],
            linewidths=[(outline_lw if n in outline else 0.8) * scale ** 0.5 for n in nodes],
            zorder=3,
        )


def label_nodes(ax, G, pos, nodes, fontsize=7):
    """Write each node's team name just above it, with a white halo for readability."""
    for n in nodes:
        x, y = pos[n]
        ax.text(x, y + 0.035, team_name(G, n), fontsize=fontsize, ha="center", va="bottom",
                path_effects=TEXT_HALO, zorder=4)


def place_labels(fig, ax, items, fontsize=9, bold=True):
    """Put each (position, name) label at the first nearby offset that doesn't overlap a label
    already placed; a short leader line connects any label that had to move to its node."""
    offsets = [(0, 0.045), (0, -0.06), (0.1, 0.02), (-0.1, 0.02), (0.1, -0.05), (-0.1, -0.05),
               (0, 0.1), (0, -0.11), (0.16, 0.06), (-0.16, 0.06), (0.16, -0.08), (-0.16, -0.08),
               (0.22, 0.0), (-0.22, 0.0), (0, 0.15), (0, -0.16)]
    weight = "bold" if bold else "normal"
    renderer = fig.canvas.get_renderer()
    placed = []
    for (x, y), name in sorted(items, key=lambda it: -it[0][1]):
        for dx, dy in offsets:
            t = ax.text(x + dx, y + dy, name, fontsize=fontsize, ha="center", va="center",
                        fontweight=weight, path_effects=TEXT_HALO, zorder=5)
            box = t.get_window_extent(renderer).expanded(1.05, 1.15)
            if not any(box.overlaps(b) for b in placed):
                break
            t.remove()
        else:
            dx, dy = 0, 0.045
            t = ax.text(x + dx, y + dy, name, fontsize=fontsize, ha="center", va="center",
                        fontweight=weight, path_effects=TEXT_HALO, zorder=5)
            box = t.get_window_extent(renderer)
        if (dx, dy) != (0, 0.045):
            ax.plot([x, x + dx * 0.8], [y, y + dy * 0.8], color="#555", lw=0.6, zorder=4)
        placed.append(box)


def finish(ax, fig, title, handles, legend_title, out_path):
    """Add title and legend to a single-figure plot, save it as a 300 dpi PNG, and close it."""
    ax.set_title(title, fontsize=14, pad=12)
    ax.axis("off")
    ax.legend(handles=handles, title=legend_title, loc="upper left",
              bbox_to_anchor=(1.01, 1.0), fontsize=8, title_fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(out_path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out_path}")


def legend_marker(label, color, shape, edge="white", width=0.8):
    """Build a legend entry (marker only) with the given label, fill color, shape and edge."""
    return Line2D([0], [0], marker=shape, linestyle="", markersize=8,
                  markerfacecolor=color, markeredgecolor=edge,
                  markeredgewidth=width, label=label)


def figure_a(G, pos, conf, betweenness, sizes, season, outdir):
    """Figure (a): spring layout colored by conference, node size by betweenness, top 5 betweenness labeled."""
    confs = sorted(set(conf.values()), key=lambda c: (is_independent(c), c))
    styles = assign_styles(confs)
    by_style = {styles[c]: [n for n in G if conf[n] == c] for c in confs}

    fig, ax = plt.subplots(figsize=(13, 10))
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=EDGE_COLOR, width=0.5, alpha=0.6)
    draw_nodes(ax, G, pos, by_style, sizes)
    top5 = sorted(G, key=lambda n: betweenness[n], reverse=True)[:5]
    label_nodes(ax, G, pos, top5)

    handles = [legend_marker(f"{c} ({len(by_style[styles[c]])})", *styles[c]) for c in confs]
    handles.append(Line2D([], [], linestyle="", label=""))
    handles.append(Line2D([], [], linestyle="",
                          label="Node size = betweenness centrality\nLabeled: top 5 betweenness"))
    title = (f"{season} college football schedule network: teams colored by conference\n"
             f"{G.number_of_nodes()} teams, {G.number_of_edges()} games, spring layout (seed {SEED})")
    finish(ax, fig, title, handles, "Conference (teams)",
           os.path.join(outdir, f"fig_a_{season}_conferences.png"))


def read_communities(path, G):
    """Return {node: community} from Sarah's CSV (columns: team, community, conference)."""
    by_name = {team_name(G, n): n for n in G}
    community, unmatched = {}, []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            team = row["team"]
            node = team if team in G else by_name.get(team)
            if node is None:
                unmatched.append(team)
            else:
                community[node] = row["community"]
    missing = [team_name(G, n) for n in G if n not in community]
    if unmatched or missing:
        raise SystemExit(f"Community file does not match the graph.\n"
                         f"  In CSV but not graph: {unmatched}\n  In graph but not CSV: {missing}")
    return community


def figure_b(G, pos, conf, sizes, season, community, outdir):
    """Figure (b): same positions colored by Girvan-Newman community; misplaced teams outlined. Returns (groups, majority, styles, misplaced)."""
    groups = {}
    for n, c in community.items():
        groups.setdefault(c, []).append(n)

    # Majority conference of each community. Ties are broken alphabetically and reported.
    majority = {}
    for c, members in groups.items():
        counts = Counter(conf[n] for n in members).most_common()
        top = sorted(k for k, v in counts if v == counts[0][1])
        if len(top) > 1:
            print(f"  Community {c}: tie for majority between {top}, using {top[0]}")
        majority[c] = top[0]

    # Order communities by size, then give each one the color of its majority
    # conference from figure (a). If two communities share a majority conference,
    # the smaller one gets the next unused style.
    confs = sorted(set(conf.values()), key=lambda c: (is_independent(c), c))
    conf_styles = assign_styles(confs)
    extra = assign_styles([f"_spare{i}" for i in range(len(confs) + len(groups))])
    used, comm_style = set(), {}
    spare = iter(s for s in extra.values() if s not in conf_styles.values())
    for c in sorted(groups, key=lambda c: (-len(groups[c]), str(c))):
        style = conf_styles[majority[c]]
        if style in used:
            style = next(spare)
        used.add(style)
        comm_style[c] = style

    misplaced = {n for n in G if conf[n] != majority[community[n]]}
    by_style = {comm_style[c]: groups[c] for c in groups}

    fig, ax = plt.subplots(figsize=(13, 10))
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=EDGE_COLOR, width=0.5, alpha=0.6)
    draw_nodes(ax, G, pos, by_style, sizes, outline=misplaced)
    label_nodes(ax, G, pos, sorted(misplaced, key=lambda n: team_name(G, n)))

    ordered = sorted(groups, key=lambda c: (-len(groups[c]), str(c)))
    handles = [legend_marker(f"Community {c}: mostly {majority[c]} ({len(groups[c])})",
                             *comm_style[c]) for c in ordered]
    handles.append(Line2D([], [], linestyle="", label=""))
    handles.append(legend_marker(f"Outlined + labeled: conference differs from\n"
                                 f"community majority ({len(misplaced)} teams)",
                                 "white", "o", edge="black", width=2.2))
    title = (f"{season} college football schedule network: teams colored by Girvan-Newman community\n"
             f"{len(groups)} communities, same positions as figure (a)")
    finish(ax, fig, title, handles, "Girvan-Newman community (teams)",
           os.path.join(outdir, f"fig_b_{season}_gn_communities.png"))

    out_csv = os.path.join(outdir, f"fig_b_{season}_misplaced.csv")
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["team", "conference", "community", "community_majority_conference"])
        for n in sorted(misplaced, key=lambda n: team_name(G, n)):
            w.writerow([team_name(G, n), conf[n], community[n], majority[community[n]]])
    print(f"Saved {out_csv} ({len(misplaced)} teams outlined)")
    return groups, majority, comm_style, misplaced


def figure_panel(G, pos, conf, betweenness, sizes, season, gn, outdir):
    """Figures (a) and (b) side by side with one shared legend, sized for a printed page."""
    groups, majority, comm_style, misplaced = gn
    confs = sorted(set(conf.values()), key=lambda c: (is_independent(c), c))
    styles = assign_styles(confs)
    scale = 0.3

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(12, 6.6))
    for ax in (ax_a, ax_b):
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color=EDGE_COLOR, width=0.3, alpha=0.5)
        ax.axis("off")
    draw_nodes(ax_a, G, pos, {styles[c]: [n for n in G if conf[n] == c] for c in confs},
               sizes, scale=scale)
    top5 = sorted(G, key=lambda n: betweenness[n], reverse=True)[:5]
    place_labels(fig, ax_a, [(pos[n], team_name(G, n)) for n in top5], fontsize=8.5, bold=False)
    draw_nodes(ax_b, G, pos, {comm_style[c]: groups[c] for c in groups}, sizes,
               outline=misplaced, scale=scale, outline_lw=4.5)
    place_labels(fig, ax_b, [(pos[n], team_name(G, n)) for n in misplaced], fontsize=8.5, bold=False)
    ax_a.set_title("(a) Colored by conference", fontsize=12)
    ax_b.set_title(f"(b) Colored by Girvan-Newman community ({len(groups)} communities)", fontsize=12)

    handles = [legend_marker(f"{c} ({sum(conf[n] == c for n in G)})", *styles[c]) for c in confs]
    for c in sorted(groups, key=lambda c: (-len(groups[c]), str(c))):
        if comm_style[c] != styles[majority[c]]:
            handles.append(legend_marker(f"(b) community {c}, mostly {majority[c]}", *comm_style[c]))
    handles.append(legend_marker(f"(b) outlined: conference differs from its\n"
                                 f"community's majority ({len(misplaced)} teams)",
                                 "white", "o", edge="black", width=2.6))
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=10, frameon=False,
               title="Color = conference in (a), majority conference of the community in (b). "
                     "Node size = betweenness. Labeled in (a): top 5 betweenness.",
               title_fontsize=10, bbox_to_anchor=(0.5, -0.01))
    fig.suptitle(f"{season} college football schedule network: {G.number_of_nodes()} teams, "
                 f"{G.number_of_edges()} games, spring layout (seed {SEED})", fontsize=14)
    fig.tight_layout(rect=(0, 0.16, 1, 1))
    out_path = os.path.join(outdir, f"fig_ab_{season}_panel.png")
    fig.savefig(out_path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out_path}")


def main():
    """Parse the command-line arguments, compute layout and betweenness, and make figures (a), (b) and the print panel."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("graph", help="path to .gml or .graphml file")
    p.add_argument("season", help="season label used in file names, e.g. 2000 or 2026")
    p.add_argument("conf_attr", help='node attribute with the conference ("value" for 2000)')
    p.add_argument("--communities", help="default: results/gn_<season>_communities.csv")
    p.add_argument("--outdir", default=os.path.dirname(os.path.abspath(__file__)))
    args = p.parse_args()

    G = load_graph(args.graph)
    conf = {n: conference(G, n, args.conf_attr) for n in G}
    print(f"Loaded {args.graph}: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    pos = nx.spring_layout(G, seed=SEED)
    betweenness = nx.betweenness_centrality(G)
    bmax = max(betweenness.values()) or 1
    sizes = {n: 25 + 475 * betweenness[n] / bmax for n in G}

    with open(os.path.join(args.outdir, f"layout_{args.season}.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["team", "x", "y", "conference", "betweenness"])
        for n in G:
            w.writerow([team_name(G, n), f"{pos[n][0]:.6f}", f"{pos[n][1]:.6f}",
                        conf[n], f"{betweenness[n]:.6f}"])

    figure_a(G, pos, conf, betweenness, sizes, args.season, args.outdir)

    comm_path = args.communities or os.path.join("results", f"gn_{args.season}_communities.csv")
    if os.path.exists(comm_path):
        gn = figure_b(G, pos, conf, sizes, args.season, read_communities(comm_path, G), args.outdir)
        figure_panel(G, pos, conf, betweenness, sizes, args.season, gn, args.outdir)
    else:
        print(f"Skipping figure (b): {comm_path} not found yet")


if __name__ == "__main__":
    main()
