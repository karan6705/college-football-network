# Analysis section (Sarah Khadder)

*Every number below comes from a file in `results/`, produced by `analysis/metrics.py` and `analysis/girvan_newman.py`.*

## What I built

- `analysis/metrics.py` computes the required metrics (nodes, edges, connected components, diameter, top 5 clustering, top 5 betweenness) plus density, average degree, average shortest path, modularity of the real conference split, and the share of edges inside conferences. Output: `results/metrics_<season>.csv`.
- `analysis/girvan_newman.py` is our own Girvan-Newman loop. It computes edge betweenness, removes the highest edge, and repeats until the number of connected components goes up (one split = one level). It keeps splitting until the number of communities reaches the number of real conference groups, computes modularity of every level on the original graph, keeps the best level, and scores it against the real conferences with ARI and NMI (scikit-learn).
- Both scripts take a graph file, a season label and the conference attribute name, so the same command runs on 2000, 2025 and 2026.

## Metrics table

| Metric | 2000 | 2025 | 2026 |
|---|---|---|---|
| Nodes | 115 | 136 | 138 |
| Edges | 613 | 752 | 761 |
| Connected components | 1 | 1 | 1 |
| Diameter | 4 | 4 | 4 |
| Average shortest path | 2.508 | 2.516 | 2.576 |
| Density | 0.0935 | 0.0819 | 0.0805 |
| Average degree | 10.66 | 11.06 | 11.03 |
| Modularity of real conferences | 0.554 | 0.623 | 0.650 |
| Share of edges inside conferences | 64.3% (394) | 73.0% (549) | 75.3% (573) |
| Top 5 clustering | Wake Forest 0.667, Virginia 0.644, Clemson 0.622, Rutgers 0.600, Oregon State 0.578 | Arizona 0.436, Army 0.418, Kansas State 0.418, Navy 0.418, Oklahoma State 0.418 | North Dakota State 0.600, Texas State 0.533, Washington State 0.511, New Mexico 0.509, San José State 0.500 |
| Top 5 betweenness | Notre Dame 0.0335, BYU 0.0325, Navy 0.0292, Louisiana Tech 0.0288, Central Michigan 0.0252 | Notre Dame 0.0250, UConn 0.0216, Oregon State 0.0208, Washington State 0.0208, Texas 0.0207 | Notre Dame 0.0289, UConn 0.0274, Texas 0.0229, Oklahoma 0.0220, Tulane 0.0199 |

Notes: ties in the clustering ranking are broken by team name. Conference groups: 12 in 2000 and 11 in 2025 and 2026 (Notre Dame and UConn count as one "FBS Independents" group, the same way Newman's file groups its independents).

## Girvan-Newman results

| Item | 2000 | 2025 | 2026 |
|---|---|---|---|
| Real conference groups | 12 | 11 | 11 |
| Best level (communities) | 9 (10) | 8 (9) | 9 (10) |
| Modularity of best level | 0.5996 | 0.6316 | 0.6584 |
| Modularity of real split | 0.554 | 0.623 | 0.650 |
| ARI | 0.778 | 0.960 | 0.981 |
| NMI | 0.879 | 0.975 | 0.986 |
| Edges removed to reach best level | 179 | 191 | 180 |
| First split matches NetworkX | yes | yes | yes |

In all three seasons the best Girvan-Newman partition has slightly higher modularity than the real conference split. The schedule alone recovers the conferences far better in 2025 and 2026 than in 2000.

**2026 misplaced teams.** Comparing each team's community with the majority conference of that community, only Notre Dame and UConn (the two independents) fall outside. Every conference member lands with its conference. The best level has 10 communities against 11 groups, because the two independents are not a real cluster.

**2025 misplaced teams.** Notre Dame and UConn again, plus Oregon State and Washington State, the only two Pac-12 teams that year. Girvan-Newman placed those two with the ACC community.

Modularity by level (communities: modularity) is in `results/gn_<season>_levels.csv`. For 2026 it rises from 0.278 at 2 communities to 0.658 at 10, then dips to 0.656 at 11.

## How ties are broken

Edges whose betweenness is equal (within 1e-9) are tied. Among tied edges we remove the one whose endpoint-name pair, each pair sorted alphabetically, comes first alphabetically. Every removal is logged in `results/gn_<season>_removed_edges.csv` with the number of tied edges and the list of tied edges. Tied removals: 16 of 191 in 2000, 3 of 195 in 2025, 4 of 182 in 2026. The first split involved no tie in any season.

## Did we match NetworkX?

Yes, for all three seasons. Our first split is identical to the first split from `networkx.algorithms.community.girvan_newman`, both with NetworkX's own tie handling and with our tie-break plugged in (`matches_networkx` and `matches_networkx_same_tiebreak` in `results/gn_<season>_summary.csv`).

## Problems and choices

- Homebrew Python blocks system-wide pip installs, so we use a project virtual environment (`.venv`).
- Independents are scored as one group, matching the 2000 file. This affects ARI and NMI for 2025 and 2026, since the two independents cannot form a community.
- The loop stops at the number of real conference groups. I have not tested going further.
- Edge counts differ slightly from the proposal for 2025 (752, not 755). Nimran's section explains why.

## What is left

- Season comparison table, with the Louvain benchmark (optional).
- Research question 2 (bridge teams, including Notre Dame and UConn), where the first betweenness results already put Notre Dame and UConn first and second in 2025 and 2026.
- Research question 4: do the 11 movers land with their new or old conference in 2026 and in 2025.
- `analysis/run_all.py` so everything reruns with one command after the late-November re-pull.
