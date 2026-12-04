# Additions for the final report (Dec 3)

Add these to the repo before zipping the code submission. They produce every number and figure in the
final report that was not already in the repo, and they answer the instructor's feedback on the
presentation (graph stats, small-world check, 2000 vs 2025-26 comparison).

## analysis/small_world.py
Small-world and degree-distribution test for one season. Run it on our own GraphML files:

    pip install powerlaw
    python analysis/small_world.py data/football_2026.graphml 2026
    python analysis/small_world.py data/football_2025.graphml 2025
    python analysis/small_world.py data/football.gml 2000

Writes `results/small_world.jsonl` and `results/degrees_<season>.txt`. It compares clustering (C) and
average shortest path (L) with 100 random G(n, m) graphs of the same size, reports sigma =
(C/C_rand)/(L/L_rand), and tests whether the degrees follow a power law (they do not).
Consider adding it to `run_all.py`.

## report_extras/
An independent rebuild of the 2025 and 2026 networks from a second source (Sports-Reference season
schedules, saved as `sched2025.json` / `sched2026.json`), using the same rules as `data/build_network.py`.
It matches our API networks exactly (2026: 138 teams, 761 edges, 573 in-conference; 2025: 136 / 752 / 549).
It also re-runs Girvan-Newman (same ARI/NMI as `analysis/girvan_newman.py`) and draws the report figures.

    cd report_extras && bash run_extras.sh

| File | What it does |
|---|---|
| `parse_sr.py` | Raw schedule page -> `games<year>.csv` (week, date, both teams, notes, played) |
| `build_graphs.py` | Game list -> `football_<year>_sr.graphml` (FBS only, no postseason or title games) |
| `small_world.py` | Same as `analysis/small_world.py` |
| `gn_check.py` | Girvan-Newman to 16 communities, best-modularity level, ARI/NMI, top-5 lists -> `gn_results.json` |
| `make_report_figs.py` | Figures 1-6 of the report -> `figs/` |
| `run_extras.sh` | Runs everything above in order |

Figure 6 (geography) uses the per-conference medians from `figures/geography_by_conference.csv`
(Karan's `make_figures_cd.py`); the values are typed into `make_report_figs.py`.
