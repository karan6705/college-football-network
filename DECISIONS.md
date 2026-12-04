# Decisions

Format: date, what was decided, why.

- Oct 11: Use the 2026 FBS regular-season schedule as the main network, because it is the first season after a big realignment and has an answer key (conferences).
- Oct 11: Count a scheduled game as an edge whether or not it has been played, because the full regular-season schedule was set before kickoff on Aug 29.
- Oct 11: Leave out postseason games and games vs FCS or lower divisions, matching the original Girvan-Newman study.
- Oct 11: Compare against 2025 (same API) and 2000 (Newman's football.gml).
- Oct 11: Write our own Girvan-Newman loop and check the first split against NetworkX.
- Oct 11: Score with ARI and NMI. Louvain and Gephi are optional.
- Oct 11: For 2025 teams that met twice, check the pairs and drop any championship games so both seasons are built the same way.
- Oct 11: Join on the API's team IDs, with a small name map for the 2000 data.
- Oct 11: Backup topic if needed: IMDb co-star network filtered to a few hundred actors.
- Nov 9: Use a shared GitHub repo, with DECISIONS.md, STATUS.md and TEAM_PLAN.md as the single source of project context.
- Nov 9: 2025 has 752 edges, not the 755 in the proposal. The proposal's 755 (from 762 games) counted the 9 conference championship games, which the API labels as regular season. We drop all 9 so both seasons are built the same way; 6 were rematches and 3 were not, so 3 edges go away.
- Nov 9: Keep both 2025 Oregon State vs Washington State games (weeks 10 and 14). They were the only two Pac-12 members and played a home-and-home series, so both are real regular-season games. The graph has one edge per pair, and that edge lists both game IDs.
- Nov 9: Raw API responses are committed in data/raw/ so anyone can rebuild the GraphML files without an API key. The key stays in .env, which is git-ignored.
- Nov 9: A team new to FBS counts as moved = yes (its 2025 conference is shown as "Not FBS (<FCS conference>)"). With this rule 2026 has 11 movers, matching the proposal.
