# Visualization section (Karan Raval)

*Every figure below is produced by `figures/make_figures.py` from the GraphML files in `data/` and the community files in `results/`. Steps to reproduce each one are in `figures/README.md`.*

## What I built

- `figures/make_figures.py` takes a graph file, a season label and the conference attribute name, the same arguments as Sarah's scripts. One command makes figures (a) and (b) for a season:
  - 2000: `python figures/make_figures.py data/football.gml 2000 value`
  - 2026: `python figures/make_figures.py data/football_2026.graphml 2026 conference_2026`
- Every figure has a title and a legend and is saved as a 300 dpi PNG. The layout uses a fixed seed (42), and two runs give byte-identical images.
- The script also writes `figures/layout_<season>.csv` (positions and betweenness) for reuse in later figures, and `figures/fig_b_<season>_misplaced.csv` (the teams outlined in figure (b)).

## Figure (a): spring layout colored by conference

- **How it was made:**
  1. Compute positions with `nx.spring_layout(G, seed=42)` and betweenness with `nx.betweenness_centrality(G)`.
  2. Size each node by betweenness (25 to 500 points squared, scaled to the season's maximum).
  3. Color each node by conference. The first 8 conferences, in alphabetical order, are circles in 8 base hues. Conferences 9 to 12 are squares in 4 darker hues, so every conference has a unique color and shape. Independents are gray.
  4. Label the 5 teams with the highest betweenness.
- **What it shows:**
  - In 2026 the conferences form clear, separate clusters.
  - The two independents, Notre Dame and UConn, sit between clusters and are the largest nodes. They have the highest betweenness, followed by Texas, Oklahoma and Tulane, which matches Sarah's top 5.
  - In 2000 the clusters overlap more, especially the Mountain West, Sun Belt and Western Athletic.

## Figure (b): same positions colored by Girvan-Newman community

- **How it was made:**
  1. Use the same positions and node sizes as figure (a).
  2. Read Sarah's `results/gn_<season>_communities.csv`. The script stops if any team in the CSV is missing from the graph, or the other way round.
  3. Find each community's majority conference. Ties are broken alphabetically and printed; none occurred.
  4. Give each community the color of its majority conference in (a), so the two figures can be compared directly.
  5. Outline and label every team whose conference differs from its community's majority.
- **What it shows:**
  - **2026:** 10 communities, each matching one conference. Only 2 teams are outlined: Notre Dame, placed with the ACC community, and UConn, placed with the Sun Belt community.
  - **2000:** 10 communities, with 19 teams outlined.
    - All 8 Mountain West teams fall into a community whose majority is the Pac-10.
    - Three Sun Belt teams and Louisiana Tech (WAC) fall into the SEC-majority community.
    - Texas Christian (Conference USA) falls into the WAC-majority community.
    - The remaining outlined teams are the 5 independents and Boise State, a WAC team that falls into a small Sun Belt-majority community.

## Problems and choices

- **Colors:** with 11 or 12 conference groups, color alone could not keep neighboring conferences apart. In the first 2026 draft the SEC and ACC were both blue, and the Sun Belt and American were both orange. Giving conferences 9 to 12 darker hues as well as a square shape fixed this.
- **Team names:** node IDs in the 2025 and 2026 GraphML files are CFBD team IDs, so the figures label teams with the `school` attribute and match Sarah's CSV on school names.
- **Outlined independents:** independents are outlined in (b) by definition, since they can never be a community's majority.

## What is left

- **Figure (c):** a map layout with each team at its campus latitude and longitude, conference and non-conference games in different colors, and a US outline.
- **Research question 3:** the median distance of a conference game in each season, computed from the coordinates.
- **Figure (d):** 2025 and 2026 side by side, with the movers highlighted and labeled. Nine of the 11 movers appear in both seasons. North Dakota State and Sacramento State are new to FBS and appear only in 2026.
- **2000 locations:** figure (c) for 2000 needs Nimran's name map, which adds coordinates to the 2000 teams.
- **Optional:** a GEXF export for an interactive Gephi version.
- **`figures/run_all.py`:** regenerates every figure with one command after the Nov 23-25 re-pull.
