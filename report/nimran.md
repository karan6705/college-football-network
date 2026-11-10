# Data section (Nimran Kazi)

*Every number below was printed by `data/build_network.py` on the Nov 9 pull. The 2026 schedule is still being played, so the played / not yet played split will change at the late-November re-pull.*

## Data source

- **2026 and 2025:** the CollegeFootballData.com (CFBD) API, using a free API key. For each season the script makes three requests: regular-season games (`/games`), the FBS team list (`/teams/fbs`), and all teams (`/teams`, used only to find the prior conference of teams that are new to FBS).
- Every raw response is saved unchanged in `data/raw/`, with a `manifest.json` recording each URL, its parameters, the fetch time and the record count. Every edge stores its CFBD game ID, so any edge can be traced back to the raw game record.
- **2000:** Mark Newman's `football.gml` (from his network data page), saved unchanged in `data/` along with his `football.txt`.

## How the network was built

1. **Nodes** are the teams on that season's CFBD FBS list, keyed by CFBD team ID. Node attributes: `school`, `conference_2026`, `conference_2025`, `moved` (yes/no), `latitude`, `longitude` (from the home stadium location in the API).
2. **Edges** are FBS vs FBS regular-season games, one undirected edge per pair of teams. Edge attributes: `game_id`, `week`, `conference_game` (yes/no), `played` (yes/no).
3. **Filters.** Games are kept only if both teams are on the FBS list (this removes games against FCS and lower divisions) and the API marks them as regular season. Postseason games are never included.
4. **Championship games.** The API labels conference championship games as regular season (week 15). We drop them so both seasons are built the same way as Newman's 2000 network. They are detected from the game's notes field, and the script prints every game it drops.
5. **`moved`** is "yes" when a team's 2026 conference differs from its 2025 conference. A team that was not FBS in 2025 counts as moved, and its 2025 conference is stored as "Not FBS (FCS conference)".
6. **Output:** `data/football_2026.graphml` and `data/football_2025.graphml`.
7. **Reproducing:** run `.venv/bin/python data/build_network.py`. It rebuilds from `data/raw/` without a key. `--refresh` re-pulls from the API.

## Checks

| Check | 2026 | 2025 | 2000 (Newman) |
|---|---|---|---|
| Regular-season games returned by the API (all divisions) | 3,683 | 3,745 | |
| Dropped: not both teams FBS | 2,922 | 2,983 | |
| Dropped: championship games | 0 | 9 | |
| FBS vs FBS games kept | 761 | 753 | |
| Played / not yet played | 562 / 199 | 753 / 0 | |
| Nodes (teams) | 138 | 136 | 115 |
| Edges (unique matchups) | 761 | 752 | 613 |
| Connected components | 1 | 1 | 1 |
| Conference-game edges | 573 | 546 | |
| Conference groups | 11 | 11 | |
| Duplicate teams | 0 | 0 | |
| Teams missing a conference | 0 | 0 | |
| Teams missing latitude/longitude | 0 | 0 | |
| Edges missing a game ID | 0 | 0 | |

- The 11 conference groups count Notre Dame and UConn as one group ("FBS Independents"), the same way Newman's file groups its independents.
- **2026 conference sizes:** Big Ten 18, ACC 17, Big 12 16, SEC 16, American Athletic 14, Sun Belt 14, Mid-American 13, Conference USA 10, Mountain West 10, Pac-12 8, FBS Independents 2.
- **2026 movers (11):**
  - To the Pac-12: Boise State, Colorado State, Fresno State, San Diego State and Utah State (all from the Mountain West), and Texas State (from the Sun Belt).
  - To the Mountain West: Northern Illinois (from the MAC) and UTEP (from Conference USA).
  - Louisiana Tech, from Conference USA to the Sun Belt.
  - Two schools are new to FBS: North Dakota State (Mountain West) and Sacramento State (MAC).
- **Against the proposal:** 2026 matches exactly (138 teams, about 761 edges, one component, 11 movers). 2025 matches on teams (136) and components (1), but has 752 edges instead of 755. See below.

## 2025 duplicate games

- **Championship games.** Before any drops, 2025 had 762 FBS vs FBS games forming 755 unique pairs. That is where the proposal's numbers came from, so they included the 9 conference championship games. After we drop those 9 games, 753 games remain. Six of the championship games were rematches of regular-season games, so dropping them removes no edges. Three were first meetings, so dropping them removes 3 edges, which leaves 752.
- **Oregon State vs Washington State** is the only pair that met twice after the drops (week 10 and week 14). They were the only two Pac-12 members in 2025 and played a home-and-home series, so both games are real regular-season games. We keep both. The graph has one edge per pair, so they count as one edge, and that edge lists both game IDs. Nothing else was dropped. Both choices are recorded in `DECISIONS.md` (Nov 9).

## Problems and changes

- **Edge count.** The proposal's 2025 edge count included championship games. We kept our filter and updated the number rather than adjusting the filter to hit 755.
- **API key setup.** The CFBD API needs a key on every request. The key is kept in `.env`, which is git-ignored and never committed. Committing the raw responses means teammates never need a key.

## What is left

- **Name map for 2000:** match Newman's 2000 team names to CFBD team IDs, add latitude/longitude, save `data/football_2000.graphml`, and list any teams that can't be matched.
- **`data/validate.py`:** check that every GraphML file opens in NetworkX, has one node per team with no duplicates and a conference on every node, and that every 2025/2026 edge has a game ID. Also confirm the files open in Gephi.
- **Re-pull (Nov 23-25):** rerun with `--refresh`, flag rescheduled or canceled games, and have Sarah and Karan rerun their scripts.
- **Final rubric check (Nov 26-29):** compare against the success criteria in `CLAUDE.md`.
