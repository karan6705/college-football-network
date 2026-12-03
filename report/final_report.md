# Who Plays Whom? Community Structure in the 2026 College Football Network

**CS176 Social Networks, Fall 2026: Final Project Report**
Nimran Kazi, Sarah Khadder, Karan Raval

## Abstract

We model the 2026 FBS college football regular season as a network (teams as nodes, games as edges). We test whether Girvan-Newman community detection recovers the conferences from the schedule alone, comparing 2026, the first season after a major realignment, with 2025 and with the 2000 season from the original Girvan-Newman paper. All three networks are small worlds (σ = 3.50–3.96) but not scale-free. Our own Girvan-Newman implementation recovers the 2026 conferences almost perfectly (ARI 0.981), far better than in 2000 (0.778). Only the two independents are misplaced, and they are also the top bridges. All 11 schools that changed conference join their new conference's community immediately, while the median conference game grew from 507 to 535 miles.

## 1. Introduction

A football schedule is a network of teams. Most games are played inside conferences, so conferences should appear as dense communities. Girvan and Newman (2002) showed with the 2000 Division I-A schedule that their algorithm recovers conferences from game data alone. In 2026, eleven schools changed conferences, the Pac-12 was rebuilt around former Mountain West schools, and two FCS schools moved up to FBS. This gives a natural test of whether the schedule still encodes the conferences after realignment.

Research questions:

1. **Structure.** What do the networks look like, and how does 2026 differ from 2000 and 2025? Are they small worlds, and is the degree distribution a power law?
2. **Communities.** How well do Girvan-Newman communities match the real conferences in each season?
3. **Bridges.** Which teams connect the conferences?
4. **Realignment.** Do the movers sit with their old or new conference, and did realignment change how far conference games travel?

## 2. Dataset and Preprocessing

**Source.** The 2025 and 2026 networks come from the CollegeFootballData.com (CFBD) API, using a free key. For each season, `data/build_network.py` downloads the regular-season games, the FBS team list, and the full team list. Every raw response is saved in `data/raw/` with a manifest of URLs and fetch times. Each edge stores its CFBD game ID, so every edge traces back to a real game. The 2000 network is Mark Newman's `football.gml` (Girvan and Newman, 2002), with its conference codes documented in `football.txt`.

**Preprocessing.** We keep only games where both teams are FBS, and drop all postseason games. The API labels conference championship games as regular season, so we also drop those, to match the 2000 data. For 2026, the API returned 3,683 regular-season games across all divisions. 2,922 did not have two FBS teams, which leaves 761 games. For 2025, 762 FBS-vs-FBS games became 753 after dropping 9 championship games. Oregon State and Washington State, the only two Pac-12 teams in 2025, met twice. Both games are real, so they share one edge, which lists both game IDs. Each season becomes a simple undirected graph with one node per team and one edge per matchup.

- **Node attributes:** school, 2026 conference, 2025 conference, moved (yes/no), campus latitude and longitude.
- **Edge attributes:** game ID, week, conference game (yes/no), played (yes/no).
- **Answer key.** The answer key has 10 conferences plus the independents. Notre Dame and UConn form one "FBS Independents" group, the way Newman's file groups its independents. This gives 11 groups in 2025 and 2026, and 12 in 2000.
- **Movers.** A team is a mover if its 2026 conference differs from its 2025 conference; schools new to FBS count as movers. This gives 11 movers. Two of them, North Dakota State and Sacramento State, are new to FBS, so only 9 movers appear in both seasons.

**Checks.** All three networks are one connected component. There are no duplicate teams, no team is missing a conference or location, and no edge is missing a game ID. The 2026 network uses the full schedule as of our November 9 download. At that point 562 of the 761 matchups had been played.

| | 2000 | 2025 | 2026 |
|---|---|---|---|
| Teams (nodes) | 115 | 136 | 138 |
| Matchups (edges) | 613 | 752 | 761 |
| Conference groups | 12 | 11 | 11 |
| Edges inside a conference | 394 | 549 | 573 |

*Table 1. The three networks. Output files: `data/football.gml`, `data/football_2025.graphml`, `data/football_2026.graphml`.*

## 3. Algorithms

**Network measures.** For a node v with degree k<sub>v</sub>, the clustering coefficient is C<sub>v</sub> = 2T<sub>v</sub> / (k<sub>v</sub>(k<sub>v</sub> − 1)), where T<sub>v</sub> is the number of edges among v's neighbors. Average clustering C is the mean of C<sub>v</sub> over all nodes. The betweenness of v is the sum, over all pairs s, t, of σ<sub>st</sub>(v)/σ<sub>st</sub>: the fraction of shortest s–t paths that pass through v. Edge betweenness is defined the same way for an edge. NetworkX computes both with Brandes' algorithm in O(nm) time. `analysis/metrics.py` reports the required measures (nodes, edges, components, diameter, top-5 clustering, top-5 betweenness), plus density, average degree, average shortest path L, the share of edges inside conferences, and the modularity of the real conference split. `figures/make_figures_stats.py` adds the degree distribution.

**Small-world test.** A small world has clustering far above a random graph's but similar path lengths (Watts and Strogatz, 1998). For each season we generate 50 Erdős–Rényi graphs G(n, m) with the same number of nodes and edges (seeds 0–49), and average their C<sub>rand</sub> and L<sub>rand</sub>. We then compute σ = (C / C<sub>rand</sub>) / (L / L<sub>rand</sub>) (Humphries and Gurney, 2008); σ well above 1 means a small world. To test for a power law, we plot the degree distribution on log-log axes. We compare it with a Barabási–Albert graph (Barabási and Albert, 1999) with the same number of nodes as 2026, where each new node attaches to 6 existing nodes.

**Girvan-Newman.** `analysis/girvan_newman.py` implements the algorithm directly rather than calling a library:

1. Compute the edge betweenness of every edge in the current graph.
2. Remove the edge with the highest betweenness. If several edges tie (within 1e-9), remove the one whose sorted endpoint names come first alphabetically, and log the tie.
3. Repeat steps 1–2 until the number of connected components increases. The components form one *level* (one partition).
4. Continue until the number of communities equals the number of conference groups. Score every level by its modularity Q on the original graph, and keep the level with the highest Q.

Betweenness must be recomputed after every removal, because removing an edge reroutes shortest paths. Each recomputation costs O(nm), so the full run is O(m<sup>2</sup>n), which is feasible for about 760 edges. Modularity is Q = (1/2m) Σ<sub>ij</sub> [A<sub>ij</sub> − k<sub>i</sub> k<sub>j</sub> / 2m] δ(c<sub>i</sub>, c<sub>j</sub>). This is the fraction of edges inside communities minus the fraction expected at random with the same degrees. To validate the implementation, we compared our first split with `networkx.algorithms.community.girvan_newman`, using both NetworkX's tie handling and ours; they are identical in all three seasons.

**Scoring.** We compare the best partition with the real conferences using two scores from scikit-learn:

- **ARI (Adjusted Rand Index):** the share of team pairs that both partitions treat the same way (same group or different groups), corrected so that random partitions score about 0. A perfect match scores 1.
- **NMI (Normalized Mutual Information):** NMI = 2I(X;Y) / (H(X) + H(Y)), also 1 for a perfect match.

A team is *misplaced* if its conference differs from the majority conference of its community.

**Geography.** Each game's distance is the great-circle (haversine) distance between the two campuses, using an Earth radius of 3,958.8 miles. A game counts as a conference game when both teams share a conference, excluding independents.

## 4. Experiments

### 4.1 Graph statistics: 2000 vs 2025 vs 2026

| Statistic | 2000 | 2025 | 2026 |
|---|---|---|---|
| Density | 0.0935 | 0.0819 | 0.0805 |
| Average degree | 10.66 | 11.06 | 11.03 |
| Degree range (std. dev.) | 7–12 (0.88) | 10–12 (0.29) | 10–12 (0.40) |
| Diameter | 4 | 4 | 4 |
| Average shortest path | 2.508 | 2.516 | 2.576 |
| Average clustering | 0.403 | 0.317 | 0.359 |
| Edges inside conferences | 64.3% | 73.0% | 75.3% |
| Modularity of real conferences | 0.554 | 0.623 | 0.650 |

*Table 2. Graph statistics (`results/metrics_<season>.csv`, `figures/graph_stats.csv`).*

The modern networks are larger and sparser than 2000, because there are more teams but each still plays about 11 FBS games. Schedules are also much more even: every team in 2025 and 2026 has degree 10–12, against 7–12 in 2000. Most importantly, three-quarters of 2026 games are conference games, compared with under two-thirds in 2000. The real conferences are correspondingly more modular (0.650 vs 0.554). The diameter is 4 in every season.

### 4.2 Small world, but not scale-free

| Season | C | C<sub>rand</sub> | L | L<sub>rand</sub> | σ |
|---|---|---|---|---|---|
| 2000 | 0.403 | 0.093 | 2.508 | 2.242 | 3.89 |
| 2025 | 0.317 | 0.083 | 2.516 | 2.293 | 3.50 |
| 2026 | 0.359 | 0.081 | 2.576 | 2.302 | 3.96 |

*Table 3. Clustering C and path length L against 50 random graphs per season (`figures/graph_stats.csv`).*

Clustering is 3.84–4.43 times higher than in random graphs, while paths are only 1.10–1.12 times longer. All three seasons are therefore small worlds. Conferences form tight clusters, and non-conference games act as shortcuts. The degree distribution, however, is not a power law (Figure 1). In 2026, 116 of the 138 teams play exactly 11 FBS opponents, and no team in any season plays more than 12. The Barabási–Albert reference of the same size has degrees from 6 to 53. A season has a fixed number of games, so hubs cannot form.

![Figure 1](../figures/fig_e_degree_distribution.png)

*Figure 1. Degree distribution for each season as grouped bars (left), and on log-log axes against a scale-free graph of the same size (right, dashed). Made by `figures/make_figures_stats.py` from the three graph files.*

### 4.3 Bridges and tight clusters

| # | Betweenness 2000 | 2025 | 2026 |
|---|---|---|---|
| 1 | **Notre Dame** 0.0335 | **Notre Dame** 0.0250 | **Notre Dame** 0.0289 |
| 2 | Brigham Young 0.0325 | **UConn** 0.0216 | **UConn** 0.0274 |
| 3 | **Navy** 0.0292 | Oregon State 0.0208 | Texas 0.0229 |
| 4 | Louisiana Tech 0.0288 | Washington State 0.0208 | Oklahoma 0.0220 |
| 5 | Central Michigan 0.0252 | Texas 0.0207 | Tulane 0.0199 |

| # | Clustering 2000 | 2025 | 2026 |
|---|---|---|---|
| 1 | Wake Forest 0.667 | Arizona 0.436 | North Dakota State 0.600 |
| 2 | Virginia 0.644 | Army 0.418 | Texas State 0.533 |
| 3 | Clemson 0.622 | Kansas State 0.418 | Washington State 0.511 |
| 4 | Rutgers 0.600 | Navy 0.418 | New Mexico 0.509 |
| 5 | Oregon State 0.578 | Oklahoma State 0.418 | San José State 0.500 |

*Table 4. Top-5 betweenness and clustering (`results/metrics_<season>.csv`). Independents in bold. Clustering ties are broken by name.*

An independent is the top bridge in every season. Without a conference, every game an independent plays links two different groups. The highest clustering belongs to teams in small conferences, where teams play nearly every rival. Three of the top five in 2000 come from the 9-team ACC. All five in 2026 come from the Mountain West (10 teams) or the Pac-12 (8 teams). 2025 is the exception, with lower values (at most 0.436) from the Big 12 and the American.

### 4.4 Girvan-Newman recovers the conferences

| | 2000 | 2025 | 2026 |
|---|---|---|---|
| Communities at best level | 10 | 9 | 10 |
| Modularity (Girvan-Newman) | 0.600 | 0.632 | 0.658 |
| ARI | 0.778 | 0.960 | 0.981 |
| NMI | 0.879 | 0.975 | 0.986 |
| Misplaced teams | 19 | 4 | 2 |
| Edges removed in the full run (tied removals) | 191 (16) | 195 (3) | 182 (4) |

*Table 5. Girvan-Newman results (`results/gn_<season>_summary.csv`, `figures/fig_b_<season>_misplaced.csv`).*

In 2026, modularity rises from 0.278 at 2 communities to its peak, 0.658, at 10 communities, which equals the number of real conferences. The resulting communities match the conferences almost exactly (Figure 2). The only misplaced teams are Notre Dame, placed with the ACC, and UConn, placed with the Sun Belt. In 2025 the two Pac-12 teams, Oregon State and Washington State, are also absorbed into the ACC community. In every season the best Girvan-Newman partition has slightly higher modularity than the real conferences.

![Figure 2](../figures/fig_ab_2026_panel.png)

*Figure 2. The 2026 network, colored by real conference (left, figure a) and by Girvan-Newman community (right, figure b). Both use the same spring layout (seed 42), and node size shows betweenness. Each community takes the color of its majority conference; outlined teams are misplaced. Made by `figures/make_figures.py`.*

The 2000 season is much harder (Figure 3). All 8 Mountain West teams merge with the Pac-10 into one western community. The Sun Belt splits up, with 3 of its 7 teams joining an SEC-majority community. With only 64.3% of games inside conferences in 2000, the conference borders were blurrier.

![Figure 3](../figures/fig_ab_2000_panel.png)

*Figure 3. The same pair of figures for 2000 (Newman's data): 19 teams are outlined. Made by `figures/make_figures.py`.*

### 4.5 Realignment stretched the conferences

The median conference game grew from 507 miles in 2025 to 535 miles in 2026. In 2026 it is longer than the median non-conference game (455 miles), as Figure 4 shows. The Mountain West stretched the most, from 611 to 912 miles, after adding North Dakota State, Northern Illinois and UTEP. Its longest conference game, Hawai'i against Northern Illinois, is 4,188 miles. The rebuilt Pac-12 grew from 2 teams to 8, with a median conference game of 718 miles. Regional conferences stay compact: the SEC median is 381 miles, the Sun Belt 321 and the MAC 231.

![Figure 4](../figures/fig_c_2026_map.png)

*Figure 4. The 2026 schedule on a map (figure c). Teams sit at their campus coordinates on an Albers equal-area projection, with Hawai'i as an inset. Conference games are blue (left) and non-conference games orange (right). Made by `figures/make_figures_cd.py`, with state borders from US Atlas 3.0.1.*

### 4.6 Movers switch communities immediately

All 9 movers that were FBS in 2025 sit in their old conference's community in 2025. All 11 sit in their new conference's community in 2026 (Figure 5). Six of them form the new Pac-12 cluster: Boise State, Colorado State, Fresno State, San Diego State, Texas State and Utah State. The schedule reflects realignment in the very first season.

![Figure 5](../figures/fig_d_2025_vs_2026_movers.png)

*Figure 5. 2025 and 2026 side by side, colored by the majority conference of each team's Girvan-Newman community, with the movers outlined and labeled (figure d). Made by `figures/make_figures_cd.py`; the per-team results are in `figures/fig_d_movers.csv`.*

## 5. Conclusions

The schedule alone recovers the 2026 FBS conferences almost perfectly (ARI 0.981). The network is a small world but not scale-free, with independents as its bridges and small conferences as its tightest clusters. Modern schedules encode conferences more strongly than in 2000. This is not because the networks are denser; they are sparser. It is because a larger share of each team's games is played inside its conference, and schedules are more uniform. Realignment did not weaken this signal: every mover joined its new conference's community in its first season, even though conferences became geographically wider.

**Limitations.**

- **Schedule date.** The 2026 network is the full schedule as of November 9, when 199 matchups were not yet played. This changes only the "played" attribute, unless games were rescheduled or canceled.
- **Independents.** Notre Dame and UConn are scored as one group, which they can never form as a community; this slightly lowers ARI and NMI.
- **Geography for 2000.** Newman's 2000 file has no coordinates, so the geography analysis covers only 2025 and 2026.
- **Stopping point.** Girvan-Newman stops at the number of conference groups, so finer partitions are not explored.

**Future work.** Compare Girvan-Newman with a faster method such as Louvain, add coordinates for 2000 by matching Newman's team names, and rerun on the final 2026 results.

## 6. Code, data and reproducibility

Every number and figure in this report comes from a script. `python figures/run_all.py` rebuilds everything from the saved raw data in under a minute. The code package contains `data/` (build script, raw API responses, GraphML files, Newman's 2000 file), `analysis/` (metrics and Girvan-Newman), `results/` (per-season outputs), and `figures/` (figure scripts, 300 dpi figures, derived CSVs, and a README with the command for each figure).

## 7. Team contributions

- **Nimran Kazi (data lead):** API pipeline, filters, championship-game handling, GraphML export and data checks.
- **Sarah Khadder (analysis lead):** required metrics, our Girvan-Newman implementation with tie logging and the NetworkX check, ARI/NMI scoring.
- **Karan Raval (visualization lead):** figures (a)–(e), geography and mover analysis, graph statistics and small-world test, presentation, and report assembly.

Each member wrote and checked their own sections.

## References

- Barabási, A.-L., and Albert, R. (1999). Emergence of scaling in random networks. *Science* 286, 509–512.
- CollegeFootballData.com API. https://collegefootballdata.com
- Girvan, M., and Newman, M. E. J. (2002). Community structure in social and biological networks. *PNAS* 99, 7821–7826.
- Newman, M. E. J. Network data: American College football (`football.gml`). https://websites.umich.edu/~mejn/netdata/
- Brandes, U. (2001). A faster algorithm for betweenness centrality. *Journal of Mathematical Sociology* 25(2), 163–177.
- Hagberg, A., Schult, D., and Swart, P. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proc. SciPy 2008*.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering* 9(3), 90–95.
- Humphries, M. D., and Gurney, K. (2008). Network "small-world-ness": a quantitative method for determining canonical network equivalence. *PLoS ONE* 3(4), e0002051.
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *JMLR* 12, 2825–2830.
- US Atlas TopoJSON 3.0.1 (state boundaries from the U.S. Census Bureau). https://github.com/topojson/us-atlas
- Watts, D. J., and Strogatz, S. H. (1998). Collective dynamics of "small-world" networks. *Nature* 393, 440–442.
