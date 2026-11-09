# Analysis section (Sarah Khadder)

*Draft status: 2000 results are final from our scripts. 2026 and 2025 results are marked TBD until the GraphML files are pushed and the scripts are rerun. Every number below comes from a file in `results/`.*

## What I built

- `analysis/metrics.py` computes the required metrics (nodes, edges, connected components, diameter, top 5 clustering, top 5 betweenness) plus density, average degree, average shortest path, modularity of the real conference split, and the share of edges inside conferences. Output: `results/metrics_<season>.csv`.
- `analysis/girvan_newman.py` is our own Girvan-Newman loop. It computes edge betweenness, removes the highest edge, and repeats until the number of connected components goes up (one split = one level). It keeps splitting until the number of communities reaches the number of real conferences, computes modularity of every level on the original graph, and keeps the best level. It then scores that level against the real conferences with ARI and NMI (scikit-learn).
- Both scripts take a graph file, a season label and the conference attribute name, so the same command runs on 2000, 2025 and 2026.

## Metrics table

| Metric | 2000 | 2025 | 2026 |
|---|---|---|---|
| Nodes | 115 | TBD | TBD |
| Edges | 613 | TBD | TBD |
| Connected components | 1 | TBD | TBD |
| Diameter | 4 | TBD | TBD |
| Average shortest path | 2.508 | TBD | TBD |
| Density | 0.0935 | TBD | TBD |
| Average degree | 10.66 | TBD | TBD |
| Modularity of real conferences | 0.554 | TBD | TBD |
| Share of edges inside conferences | 64.3% (394 of 613) | TBD | TBD |
| Top 5 clustering | Wake Forest (0.667), Virginia (0.644), Clemson (0.622), Rutgers (0.600), Oregon State (0.578) | TBD | TBD |
| Top 5 betweenness | Notre Dame (0.0335), BYU (0.0325), Navy (0.0292), Louisiana Tech (0.0288), Central Michigan (0.0252) | TBD | TBD |

Note: the 2000 data has 12 conference labels because the independents are one group in Newman's file.

## First Girvan-Newman result (2000)

| Item | Value |
|---|---|
| Real conference groups | 12 |
| Best level | 9 (10 communities) |
| Modularity of best level | 0.5996 |
| ARI vs real conferences | 0.778 |
| NMI vs real conferences | 0.879 |
| Edges removed to reach best level | 179 |

Modularity rises from 0.400 at 2 communities to about 0.598 at 7 communities, then stays near 0.60 through 12 communities (`results/gn_2000_levels.csv`). So the schedule alone recovers most of the conference structure, but not exactly: the best partition has 10 communities where the real split has 12.

2026 result: TBD.

## How ties are broken

Edges whose betweenness is equal (within 1e-9) are tied. Among tied edges we remove the one whose endpoint-name pair, each pair sorted alphabetically, comes first alphabetically. Every removal is logged in `results/gn_<season>_removed_edges.csv` with the number of tied edges and, when there was a tie, the list of tied edges. In the 2000 run, 16 of the 191 removals (to 12 communities) were ties. The very first split had no tie.

## Did we match NetworkX?

Yes for 2000. Our first split is identical to the first split from `networkx.algorithms.community.girvan_newman`, both with NetworkX's own tie handling and with our tie-break plugged in. This is reported in `matches_networkx` and `matches_networkx_same_tiebreak` in `results/gn_2000_summary.csv`. 2026: TBD.

## Problems and choices

- Homebrew Python blocks system-wide pip installs, so we use a project virtual environment (`.venv`).
- Independents are treated as one group when scoring, because the 2000 file labels them as one group. For 2026 this depends on how the conference attribute is stored (to confirm with Nimran's file).
- The loop stops at the number of real conferences. I have not tested going further.

## What is left

- Run both scripts on 2026 and 2025 once Nimran pushes the GraphML files, and fill in the TBD cells.
- Season comparison table (2000, 2025, 2026).
- Research question 2 (bridge teams, including Notre Dame and UConn) and question 4 (do the 11 movers land with their new or old conference).
- Optional Louvain benchmark.
- `analysis/run_all.py` so everything reruns with one command after the late-November re-pull.
