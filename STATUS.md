# Status

Last updated: Nov 9

## Done
- Proposal written (Oct 11)
- First API pull of 2026 and 2025 data (Oct 11)
- Data step (Nimran, Nov 9): `data/build_network.py` pulls from the CFBD API, saves raw JSON to `data/raw/`, and writes the GraphML files. Counts printed by the script:
  - `data/football_2026.graphml`: 138 teams, 761 edges (562 played, 199 not yet played), 1 connected component, 11 conference groups (Notre Dame and UConn together as FBS Independents), 11 teams with moved = yes
  - `data/football_2025.graphml`: 136 teams, 752 edges, 1 connected component, 11 conference groups. 9 championship games dropped. Oregon State and Washington State met twice; both games kept on one edge (see DECISIONS.md, Nov 9)
  - `data/football.gml` (Newman 2000): 115 teams, 613 edges, 1 connected component
  - No duplicate teams, no teams missing a conference or location, no edges missing a game ID
  - Rebuild without an API key: `.venv/bin/python data/build_network.py` (uses `data/raw/`). Re-pull: add `--refresh` (needs `CFBD_API_KEY` in `.env`)

## Behind schedule
- Metrics table on 2026 (was due Nov 1)
- Girvan-Newman loop and ARI/NMI on 2026 (was due Nov 8)

## Plan
This week's plan is in [TEAM_PLAN.md](TEAM_PLAN.md). The 2026 and 2025 GraphML files are pushed, so Sarah and Karan can rerun on 2026 now.

## After Friday
- 2025 and 2000 comparisons, figures (c) and (d): by Nov 20
- Research questions answered, full draft: by Nov 22
- Re-pull schedule, rerun scripts, refresh figures: Nov 23-25
- Final review and submit: Nov 26-29

## Blocked
- Nothing
