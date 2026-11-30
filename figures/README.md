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

## Figure (c), geography, and figure (d)

```
python figures/make_figures_cd.py
```

Inputs: `data/football_2025.graphml`, `data/football_2026.graphml`, `results/gn_2025_communities.csv`, `results/gn_2026_communities.csv`, and `figures/us_states_10m.json` (US state outlines from US Atlas 3.0.1, https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-10m.json).

| File | What it is |
|---|---|
| `fig_c_2026_map.png` | Figure (c) |
| `geography.csv` | Median great-circle distance of conference and non-conference games, 2025 and 2026 |
| `geography_by_conference.csv` | Median and longest conference-game distance for each conference and season |
| `fig_d_2025_vs_2026_movers.png` | Figure (d) |
| `fig_d_movers.csv` | Each mover's 2025 and 2026 conference, and the majority conference of its Girvan-Newman community in each season |

**Figure (c): map of the 2026 schedule.**
1. Place each team at its campus latitude and longitude using an Albers equal-area projection of the lower 48. Hawai'i is drawn as an inset at the same scale, south-west of California. Hawai'i's games are drawn to the inset.
2. Draw the state borders from the US Atlas file.
3. A game is a conference game when both teams have the same 2026 conference (not independents). This matches Sarah's count (573 in 2026). Draw conference games in blue on the left panel and non-conference games in orange on the right.
4. The panel titles and the figure title give the median distances, computed in the same run.

**Geography.** The distance of each game is the great-circle distance between the two campuses (haversine formula, Earth radius 3,958.8 miles). 2000 is left out because Newman's file has no coordinates.

**Figure (d): 2025 vs 2026 with the movers.**
1. Compute each season's spring layout with seed 42, the same positions as figure (a) for that season.
2. Color each team by the majority conference of its Girvan-Newman community (from `results/`). Colors are assigned by conference name, so a conference has the same color in both panels.
3. Outline and label every team with `moved = yes`: 9 in 2025 and 11 in 2026 (North Dakota State and Sacramento State are new to FBS). Labels are moved off each other automatically, and a short line connects any moved label to its team.

## Final presentation

`report/final_presentation.pptx` is generated, so every number on a slide comes from the repo files:

```
python figures/presentation/facts.py          # collects every number into figures/presentation/facts.json
npm install pptxgenjs@3.12.0                  # once, in any folder
NODE_PATH=<that folder>/node_modules node figures/presentation/build_deck.js report/final_presentation.pptx
```

`facts.py` recomputes the download and filter counts from `data/raw/`, and reads everything else from `results/` (Sarah's metrics and Girvan-Newman outputs) and `figures/` (misplaced teams, geography, movers). Run `make_figures.py` and `make_figures_cd.py` first if the data changed. Each slide shows the source file for its numbers, and the speaker notes say who presents each slide.

## Graph statistics, small world and degree distribution

```
python figures/make_figures_stats.py
```

| File | What it is |
|---|---|
| `graph_stats.csv` | One row per season (2000, 2025, 2026): nodes, edges, density, degree min/max/mean/std, average clustering, transitivity, average shortest path, diameter, and the same clustering and path length for random graphs, with the small-world coefficient σ |
| `degree_distribution.csv` | Number and share of teams with each degree, per season |
| `scale_free_reference.csv` | The Barabási–Albert graph (same number of nodes, seed 42) drawn as the power-law reference |
| `fig_e_degree_distribution.png` | Figure (e): degree distribution as grouped bars, and on log-log axes against the scale-free reference |

Small world: for each season, 50 Erdős–Rényi random graphs `nx.gnm_random_graph(n, m, seed)` with the same number of nodes and edges (seeds 0–49) give the random clustering C_random and path length L_random. σ = (C / C_random) / (L / L_random); σ well above 1 means a small world. Density, average shortest path and diameter match `results/metrics_<season>.csv`.
