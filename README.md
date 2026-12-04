# Who Plays Whom? Community Structure in the 2026 College Football Network

CS176 Social Networks, Fall 2026. Nimran Kazi, Sarah Khadder, Karan Raval.

We build a network of every 2026 FBS regular-season game (team = node, game = undirected edge). We characterize it and test whether Girvan-Newman recovers the conferences from the schedule alone. We compare 2026 with 2025 (the season before realignment) and with 2000 (Newman's original dataset).

## Setup

Python 3.12 with:

```
pip install -r requirements.txt
```

Tested with networkx 3.3, matplotlib 3.9.2, scikit-learn 1.7.2, pandas 2.2.2, numpy 1.26.4, scipy 1.13.1 and powerlaw 2.0.0.

## Run everything

From the repo root:

```
python figures/run_all.py
```

This rebuilds the networks from the saved raw API data, recomputes all metrics and Girvan-Newman results, and redraws every figure. It takes under a minute. No API key is needed, because the raw responses are included in `data/raw/`.

Individual steps:

| Step | Command |
|---|---|
| Build networks | `python data/build_network.py` (add `--refresh` to re-download; needs `CFBD_API_KEY` in `.env`) |
| Metrics | `python analysis/metrics.py <graph> <season> <conference attribute>` |
| Girvan-Newman | `python analysis/girvan_newman.py <graph> <season> <conference attribute>` |
| Small world and power-law test | `python analysis/small_world.py <graph> <season>` |
| Figures (a), (b) | `python figures/make_figures.py <graph> <season> <conference attribute>` |
| Figures (c), (d), geography | `python figures/make_figures_cd.py` |
| Figure (e), graph stats, small world | `python figures/make_figures_stats.py` |

Graph files and conference attributes:
- `data/football.gml` with `value` (2000)
- `data/football_2025.graphml` with `conference_2025`
- `data/football_2026.graphml` with `conference_2026`

## Folder layout

| Folder | Contents |
|---|---|
| `data/` | `build_network.py`; raw API responses in `raw/` with a `manifest.json`; `football_2025.graphml` and `football_2026.graphml`; Newman's `football.gml` and `football.txt` (2000) |
| `analysis/` | `metrics.py` (required metrics), `girvan_newman.py` (our Girvan-Newman loop, ARI/NMI), `small_world.py` (small-world test against 100 random graphs, power-law fit), `common.py` (shared helpers) |
| `results/` | Per season: `metrics_<season>.csv`, `gn_<season>_levels.csv`, `gn_<season>_removed_edges.csv`, `gn_<season>_communities.csv`, `gn_<season>_summary.csv`, `degrees_<season>.txt`; all seasons: `small_world.jsonl` |
| `report_extras/` | Independent cross-check: rebuilds 2025 and 2026 from Sports-Reference schedules with the same rules (matches our networks exactly), reruns Girvan-Newman, and draws the report figures. Run with `cd report_extras && bash run_extras.sh`; see `report_extras/README.md` |
| `figures/` | Figure scripts, all figures (300 dpi PNG), derived CSVs (graph statistics, degree distribution, geography, movers), and `README.md` with the exact steps for each figure |
| `figures/presentation/` | `facts.py` collects every number used in the slides; `build_deck.js` builds the presentation |
| `report/` | Final report source (`final_report.md`, `report.css`), the presentation, and the team's report sections |

## Data

- **2025 and 2026:** CollegeFootballData.com API (regular-season games, FBS team list, all teams). Only FBS-vs-FBS regular-season games are kept, and conference championship games are dropped. Every edge stores its CFBD game ID.
- **Node attributes:** `school`, `conference_2026`, `conference_2025`, `moved`, `latitude`, `longitude`.
- **Edge attributes:** `game_id`, `week`, `conference_game`, `played`.
- **2000:** M. Girvan and M. E. J. Newman, *Community structure in social and biological networks*, PNAS 99, 7821–7826 (2002), `football.gml`.
- **State outlines for the map:** US Atlas 3.0.1 (`figures/us_states_10m.json`).

## Figures

| Figure | File | Script |
|---|---|---|
| (a) spring layout by conference, size = betweenness | `figures/fig_a_<season>_conferences.png` | `make_figures.py` |
| (b) same layout by Girvan-Newman community, misplaced teams outlined | `figures/fig_b_<season>_gn_communities.png` | `make_figures.py` |
| (a)+(b) side by side | `figures/fig_ab_<season>_panel.png` | `make_figures.py` |
| (c) map, conference vs non-conference games | `figures/fig_c_2026_map.png` | `make_figures_cd.py` |
| (d) 2025 vs 2026 with movers | `figures/fig_d_2025_vs_2026_movers.png` | `make_figures_cd.py` |
| (e) degree distribution vs scale-free reference | `figures/fig_e_degree_distribution.png` | `make_figures_stats.py` |
