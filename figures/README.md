# Figures

Owner: Karan. All figures come from `figures/make_figures.py`. Run every command from the repo root.

## Setup

```
pip install networkx matplotlib scikit-learn pandas
```

Tested with Python 3, networkx 3.3, matplotlib 3.9.2.

## Command

```
python figures/make_figures.py <graph file> <season label> <conference attribute>
```

| Season | Command | Inputs |
|---|---|---|
| 2000 | `python figures/make_figures.py data/football.gml 2000 value` | `data/football.gml`, `results/gn_2000_communities.csv` |
| 2025 | `python figures/make_figures.py data/football_2025.graphml 2025 conference_2025` | `data/football_2025.graphml`, `results/gn_2025_communities.csv` |
| 2026 | `python figures/make_figures.py data/football_2026.graphml 2026 conference_2026` | `data/football_2026.graphml`, `results/gn_2026_communities.csv` |

Optional flags: `--communities <csv>` to use a different community file, and `--outdir <folder>` to write somewhere else.

`data/football.gml` is Mark Newman's 2000 network from https://websites.umich.edu/~mejn/netdata/football.zip. Its `value` attribute is a conference code (0-11). The script maps each code to a name using the table in the zip's `football.txt`.

## Outputs

| File | What it is |
|---|---|
| `fig_a_<season>_conferences.png` | Figure (a) |
| `fig_b_<season>_gn_communities.png` | Figure (b). Only made if `results/gn_<season>_communities.csv` exists |
| `fig_b_<season>_misplaced.csv` | The teams outlined in figure (b), each with its conference and its community's majority conference |
| `fig_ab_<season>_panel.png` | Figures (a) and (b) side by side with one shared legend, sized for a printed page (used in the progress report). Only made when figure (b) is made |
| `layout_<season>.csv` | Node positions and betweenness, so later figures can reuse the same layout |

PNGs are saved at 300 dpi. Running the script twice gives byte-identical PNGs.

## Figure (a): spring layout colored by conference

1. Load the graph. Read a `.gml` file with `nx.read_gml` and anything else with `nx.read_graphml`.
2. Compute node positions with `nx.spring_layout(G, seed=42)`.
3. Compute betweenness with `nx.betweenness_centrality(G)` (normalized, exact).
4. Size each node by `25 + 475 * betweenness / max betweenness`, in points squared.
5. Color each node by its conference. Conferences are taken in alphabetical order: the first 8 get circles in 8 base hues, and the 9th through 12th get squares in 4 darker hues. Each conference therefore has its own color and shape pair, which keeps neighbors like ACC and SEC apart. Independents are gray circles. The hex values are in `COLORS` in the script.
6. Draw edges as thin light-gray lines. Label the 5 teams with the highest betweenness.
7. The legend lists each conference with its team count and explains the node sizes.

## Figure (b): same positions, colored by Girvan-Newman community

1. Steps 1-4 of figure (a), which give the same positions and node sizes.
2. Read `results/gn_<season>_communities.csv` (columns: `team`, `community`, `conference`) from Sarah's `analysis/girvan_newman.py`. The script stops with an error if any team is in the CSV but not the graph, or the other way round.
3. For each community, find its majority conference, using the conference attribute in the graph. Ties are broken alphabetically and printed.
4. Give each community the color and shape of its majority conference in figure (a), so the two figures can be compared directly. If two communities share a majority conference, the smaller one gets an unused color and shape.
5. Outline and label every team whose conference differs from its community's majority conference, and write the list to `fig_b_<season>_misplaced.csv`. Independents are always outlined unless independents are a community's majority.
6. The legend lists each community with its majority conference and size, plus the outline marker.
