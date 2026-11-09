# Who Plays Whom? Community Structure in the 2026 College Football Network

Class team project. Team: Nimran Kazi, Sarah Khadder, Karan Raval.
Read DECISIONS.md and STATUS.md before doing anything.

## Goal
Build a network of every 2026 FBS regular-season game (team = node, game = undirected edge), characterize it, and test whether Girvan-Newman recovers the conferences from the schedule alone. Compare 2026 with 2025 (season before realignment) and 2000 (the original Girvan-Newman paper dataset).

## Deliverables and deadlines
- Progress report (2-3 pages) and demo appointment with the professor: due Friday Nov 13, 11:59pm
- Final report (10 pages or less) with dataset, figures, how each figure was made, and scripts: Nov 29

## Owners
- Nimran: data lead and coordinator. API pull, cleaning, GraphML export, timeline, final rubric check
- Sarah: analysis lead. Required metrics 1-6, Girvan-Newman loop, ARI/NMI scores
- Karan: visualization lead. Layouts, color schemes, map view, optional Gephi version
- Each person writes their own report section. Everyone reviews the final report.

## Data
- Source: CollegeFootballData.com API (free key). Save raw JSON so every edge traces to a game ID.
- 2026: 138 teams, 761 matchups (329 played, 432 upcoming as of Oct 11), one connected component
- 2025: 136 teams, 755 edges (762 games, a few teams met twice)
- 2000: Mark Newman's football.gml
- Node attributes: school, 2026 conference, 2025 conference, moved yes/no, latitude/longitude
- Edge attributes: week, conference game yes/no, already played yes/no
- Excluded: games vs FCS and lower divisions, all postseason games
- Answer key: 10 conferences plus 2 independents (Notre Dame, UConn). 11 schools changed conferences for 2026.
- Output files: football_2026.graphml, football_2025.graphml

## Required analysis
- Six required metrics: nodes, edges, connected components, diameter, top 5 clustering coefficients, top 5 betweenness centrality. Extras: density, average degree, average shortest path, modularity of the real conference split.
- Girvan-Newman as our own loop: compute edge betweenness, remove the highest edge (log ties and how they were broken), repeat until components increase. Log removed edges per split. Keep the level with the best modularity. First split must match networkx.community.girvan_newman.
- Score against real conferences with ARI and NMI for 2026, 2025, and 2000. Louvain is an optional benchmark.

## Figures
(a) Spring layout colored by conference, node size by betweenness
(b) Same layout colored by Girvan-Newman community, misplaced teams outlined
(c) Map layout at campus locations, conference vs non-conference games in different colors
(d) 2025 vs 2026 side by side, 11 movers highlighted
At least three colored figures, each with a legend and written steps to reproduce. Gephi version optional.

## Working rules
- Python with NetworkX. Every metric and figure comes from a script anyone on the team can rerun.
- Each person works in their own script or folder. Don't edit someone else's files without asking.
- Never report a number or result that wasn't actually produced by a script.
- At the end of a session, append updates to STATUS.md and any new choices to DECISIONS.md.
