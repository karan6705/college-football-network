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
- Nov 9: Use a shared GitHub repo with CLAUDE.md, DECISIONS.md, and STATUS.md as the single source of project context.
