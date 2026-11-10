# Progress Report: Who Plays Whom? Community Structure in the 2026 College Football Network

Nimran Kazi, Sarah Khadder, Karan Raval. Progress as of November 9, 2026.

## 1. Project recap

We model the 2026 FBS regular season as a network: each team is a node and each scheduled game between two FBS teams is an undirected edge. We characterize this network and test whether Girvan-Newman community detection recovers the real conferences from the schedule alone. 2026 is the first season after a major realignment, in which 11 schools changed conferences. We compare it with 2025, the season before realignment, and with 2000, the dataset from the original Girvan-Newman paper.

## 2. Progress so far

### Data

The 2026 and 2025 networks are built from the CollegeFootballData.com API by `data/build_network.py`.
- **Filters:** only FBS vs FBS regular-season games are kept, and conference championship games are dropped so the seasons match Newman's 2000 network.
- **Traceability:** raw API responses are saved in `data/raw/`, and every edge stores its game ID, so each edge traces back to a game.
- **Attributes:** each team has its school, 2026 and 2025 conference, moved (yes/no), and latitude/longitude. Each game has its game ID, week, conference game (yes/no), and played (yes/no).
- **2000:** Newman's `football.gml`.

The 2026 split of played to not-yet-played games is 562 / 199 as of the Nov 9 pull. No team is duplicated or missing a conference or location, and no edge is missing a game ID.

### Network metrics

Counts come from `data/build_network.py`, and the metrics from `analysis/metrics.py` (saved in `results/metrics_<season>.csv`).

| | 2026 | 2025 | 2000 |
|---|---|---|---|
| Teams (nodes) | 138 | 136 | 115 |
| Edges (unique matchups) | 761 | 752 | 613 |
| Connected components | 1 | 1 | 1 |
| Conference groups | 11 | 11 | 12 |
| Diameter | 4 | 4 | 4 |
| Average shortest path | 2.576 | 2.516 | 2.508 |
| Density | 0.0805 | 0.0819 | 0.0935 |
| Average degree | 11.03 | 11.06 | 10.66 |
| Edges inside conferences | 573 (75.3%) | 549 (73.0%) | 394 (64.3%) |
| Modularity of real conferences | 0.650 | 0.623 | 0.554 |

- **Top 5 betweenness, 2026:** Notre Dame (0.0289), UConn (0.0274), Texas (0.0229), Oklahoma (0.0220), Tulane (0.0199).
- **Top 5 clustering, 2026:** North Dakota State (0.600), Texas State (0.533), Washington State (0.511), New Mexico (0.509), San José State (0.500).

The two independents bridge the network: Notre Dame and UConn rank first and second in betweenness in both 2025 and 2026.

### First Girvan-Newman result

`analysis/girvan_newman.py` is our own loop.
- **Method:** it computes edge betweenness, removes the highest edge, and repeats until the number of components rises. It logs every removed edge and every tie, along with how the tie was broken.
- **Choosing a level:** it keeps the level with the best modularity and scores it against the real conferences with ARI and NMI.
- **Check against NetworkX:** our first split is identical to `networkx.algorithms.community.girvan_newman` in all three seasons.

| | 2026 | 2025 | 2000 |
|---|---|---|---|
| Communities at best level | 10 | 9 | 10 |
| Modularity of best level | 0.658 | 0.632 | 0.600 |
| ARI | 0.981 | 0.960 | 0.778 |
| NMI | 0.986 | 0.975 | 0.879 |

In 2026 the schedule alone recovers the conferences almost exactly. Every conference member lands in its conference's community, and the only teams placed outside are the two independents, Notre Dame and UConn.

### Figures

`figures/make_figures.py` makes figures (a) and (b) for any season with one command. Every figure has a title and a legend, is saved at 300 dpi, and uses a fixed layout seed (42). The steps to reproduce them are in `figures/README.md`.

![Figures (a) and (b), 2026](../figures/fig_ab_2026_panel.png)

**Figures (a) and (b).** Left: the 2026 spring layout, colored by conference, with node size showing betweenness. The conferences form separate clusters, and the independents sit between them. Right: the same positions, colored by Girvan-Newman community, where each community takes the color of its majority conference. Outlined teams belong to a different conference than their community's majority: only Notre Dame (placed with the ACC) and UConn (placed with the Sun Belt). Full-size versions of each figure are in `figures/`.

## 3. Challenges and changes

- **2025 edge count.** The proposal expected 755 edges for 2025. That count included the 9 conference championship games, which the API labels as regular season. We drop them to match the 2000 network. Three of them were first meetings, so 2025 has 752 edges.
- **Repeat game.** Oregon State and Washington State met twice in 2025. As the only two Pac-12 teams that year, they played a home-and-home series. Both games are real regular-season games, so both game IDs are kept on one edge.
- **Two ways to count conference games.** In 2025 the API marks 546 edges as conference games, while 549 edges join two teams from the same conference. The difference is three games between same-conference teams that were scheduled as non-conference games: Army vs Navy, Arizona vs Kansas State, and NC State vs Virginia. The metrics table uses the same-conference count. In 2026 the two counts agree (573).
- **Independents.** Notre Dame and UConn are scored as one "FBS Independents" group, as in Newman's file. Two teams cannot form a community, so they always count against ARI and NMI.
- **New FBS schools.** North Dakota State and Sacramento State count as movers because they are new to FBS. Only 9 of the 11 movers appear in both 2025 and 2026, which affects the mover comparison and figure (d).
- **Color.** With 11 or 12 conference groups, neighboring conferences shared similar colors. Conferences 9 to 12 now use darker hues and a square marker.

## 4. Remaining work and revised timeline

The data pipeline, the required metrics and a first Girvan-Newman run are done. The comparisons, the research questions, two of the four figures and the final write-up remain.

| Dates | Work | Owner |
|---|---|---|
| Nov 13 | Submit this report and demo our progress | All |
| Nov 13-20 | Name map for 2000, adding locations to the 2000 teams; `data/validate.py` | Nimran |
| Nov 13-20 | Season comparison of 2000, 2025 and 2026; bridge teams; where the movers land; optional Louvain benchmark | Sarah |
| Nov 13-20 | Figure (c), a campus map with conference and non-conference games; median conference-game distance per season; figure (d), 2025 vs 2026 with movers highlighted; optional Gephi version | Karan |
| Nov 22 | Full draft of the final report | All, combined by Karan |
| Nov 23-25 | Re-pull the 2026 schedule and rerun every script with one command (`run_all.py`) | All |
| Nov 26-29 | Final review against the rubric, then submit | Nimran leads, all review |

## 5. Who did what

- **Nimran Kazi (data lead):** API pull, filters and championship-game handling, GraphML export, data checks, data section.
- **Sarah Khadder (analysis lead):** metrics script, our own Girvan-Newman loop with tie logging and the NetworkX check, ARI/NMI scoring, analysis section.
- **Karan Raval (visualization lead):** shared repo and team plan, the figure script, figures (a) and (b), figure README, combined this report.
