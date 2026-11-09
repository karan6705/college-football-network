# Team Plan: Progress Report Sprint (Mon Nov 9)

Goal: get most of the progress report done tonight using real results. This replaces the week plan in STATUS.md.

## Timeline for today

| Time | Nimran | Sarah | Karan |
|---|---|---|---|
| Now to 4:30 | Accept invite, set up, start data script | Accept invite, set up, start analysis on the 2000 network | Set up, book demo appointment, start figures on the 2000 network |
| 4:30 to 6:30 | Push 2026 and 2025 GraphML | Metrics and Girvan-Newman working on 2000 | Figures (a) and (b) working on 2000 |
| 6:30 to 8:30 | Help check numbers, update STATUS.md | Rerun on 2026, push results | Rerun figures on 2026, push |
| 8:30 to 10:30 | Write report section | Write report section | Write report section, then combine |

Sarah and Karan start with Newman's 2000 network so nobody waits on the 2026 data.

## Who owns which folder (to avoid conflicts)

- Nimran: `data/`, `.gitignore`, STATUS.md
- Sarah: `analysis/`, `results/`
- Karan: `figures/`, `report/progress_report.md`
- Everyone: your own `report/<name>.md`

Only edit your own folder. Run `git pull --rebase` before every push.

## One-time setup (everyone)

1. Accept the GitHub invite from karan6705.
2. In a terminal:

```
git clone https://github.com/karan6705/college-football-network.git
cd college-football-network
pip install networkx matplotlib scikit-learn pandas requests python-dotenv
claude
```

Claude Code reads CLAUDE.md automatically, so it starts with the project context. Then paste your prompt below.

## Nimran's prompt

```
Read CLAUDE.md, DECISIONS.md, STATUS.md and TEAM_PLAN.md first. I'm Nimran, the data lead.

Write data/build_network.py that:
1. Pulls 2026 and 2025 regular-season games and team info from the CollegeFootballData API. Read the key from CFBD_API_KEY in a .env file. Add .env to .gitignore and never commit the key.
2. Saves the raw JSON to data/raw/ so every edge traces back to a game ID.
3. Keeps only games where both teams are FBS and drops all postseason games.
4. Adds node attributes: school, conference_2026, conference_2025, moved (yes/no), latitude, longitude.
5. Adds edge attributes: game_id, week, conference_game (yes/no), played (yes/no).
6. For 2025, lists the team pairs that played twice. Drop championship games. Ask me before dropping anything else.
7. Writes data/football_2026.graphml and data/football_2025.graphml.
8. Downloads Mark Newman's 2000 football network (football.gml) into data/.
9. Prints a check for each season: nodes, edges, connected components, duplicate teams, teams missing a conference. The proposal expects 2026 to have 138 teams, about 761 edges and one component, and 2025 to have 136 teams. If the numbers don't match, tell me instead of forcing them.

Run it, show me the checks, then commit and push only data/ and .gitignore. Then update STATUS.md: mark the data step done with the real counts.
```

## Sarah's prompt

```
Read CLAUDE.md, DECISIONS.md, STATUS.md and TEAM_PLAN.md first. I'm Sarah, the analysis lead.

Write two scripts that take a graph file path and a season label as arguments:

analysis/metrics.py
- Reports nodes, edges, connected components, diameter, top 5 clustering coefficients, top 5 betweenness centrality, plus density, average degree, average shortest path, and modularity of the real conference split.
- Saves results/metrics_<season>.csv.

analysis/girvan_newman.py
- Our own loop: compute edge betweenness, remove the highest edge, repeat until the number of components goes up. Log every removed edge per split and any ties and how they were broken.
- Keep splitting until there are about as many communities as conferences. Keep the level with the best modularity.
- Check that our first split matches networkx.algorithms.community.girvan_newman.
- Score against the real conferences with ARI and NMI (scikit-learn).
- Saves results/gn_<season>_removed_edges.csv, results/gn_<season>_communities.csv (columns: team, community, conference), and results/gn_<season>_summary.csv (communities, modularity, ARI, NMI).

Start with data/football.gml (2000, the conference is the "value" attribute). When data/football_2026.graphml is pushed, run both scripts on it (conference is "conference_2026"). Never write a number that the scripts didn't produce.

Commit and push only analysis/ and results/.
```

## Karan's prompt

```
Read CLAUDE.md, DECISIONS.md, STATUS.md and TEAM_PLAN.md first. I'm Karan, the visualization lead.

Write figures/make_figures.py that takes a graph file path and a season label and makes:
(a) A spring layout with a fixed seed, nodes colored by conference, node size by betweenness centrality, with a legend.
(b) The same node positions colored by Girvan-Newman community, read from results/gn_<season>_communities.csv. Outline teams whose community's majority conference is different from their real conference.

Save PNGs to figures/ at 300 dpi and write figures/README.md with the exact steps to reproduce each figure.

Start with data/football.gml (2000) until Sarah's 2026 results are pushed, then rerun on 2026. Commit and push only figures/.
```

## Report (8:30 to 10:30)

Each person writes `report/<name>.md` covering what they built, the real results, problems they hit, and what's left. Use only numbers from the scripts.

Karan combines them into `report/progress_report.md` (2 to 3 pages):
1. Project recap
2. Progress so far: data, metrics table, first Girvan-Newman result, figures
3. Challenges and changes
4. Remaining work and revised timeline through Nov 29
5. Who did what

## Wrap-up at the end of every session

Tell Claude: "wrap up". It should update STATUS.md (your own line only), add any new choices to DECISIONS.md, then commit and push.

## Optional: using claude.ai chat instead of Claude Code

Create a Project called "College Football Network", connect GitHub in the project knowledge, and select only CLAUDE.md, DECISIONS.md, STATUS.md and TEAM_PLAN.md. Click "Sync now" whenever the repo changes. Paste this into the project instructions:

You're helping on a college class project with teammates Sarah, Karan, and Nimran. The shared source of truth is the GitHub repo karan6705/college-football-network. At the start of every chat, read CLAUDE.md, DECISIONS.md, STATUS.md and TEAM_PLAN.md from project knowledge and briefly confirm the current state. If anything looks outdated, tell me to click "Sync now". When I say "wrap up", give me a dated STATUS.md entry, any new DECISIONS.md entries, and any CLAUDE.md edits, each as ready-to-paste text. Never assume work is done unless it's in these files or I tell you.
