"""Rebuild every network, result, figure and the presentation numbers with one command.

Usage (from the repo root):
    python run_all.py

Steps
  1. data/build_network.py            GraphML for 2025 and 2026 from the saved raw API data
  1b. data/validate.py                checks every network file (no duplicates, conferences, locations, game IDs)
  2. analysis/metrics.py              required metrics, per season
  3. analysis/girvan_newman.py        our Girvan-Newman loop to 16 communities, best-modularity level, ARI and NMI
  4. figures/make_figures.py          figures (a) and (b), per season
  4b. analysis/small_world.py         small-world and power-law tests, per season (results/small_world.jsonl)
  5. figures/make_figures_cd.py       figure (c) map, geography, figure (d) movers
  6. figures/make_figures_stats.py    graph statistics, small-world test, figure (e)
  7. figures/presentation/facts.py    every number used in the slides
"""

import subprocess
import sys
from pathlib import Path

# (graph file, season label, conference attribute) for each season.
SEASONS = [("data/football.gml", "2000", "value"),
           ("data/football_2025.graphml", "2025", "conference_2025"),
           ("data/football_2026.graphml", "2026", "conference_2026")]

GN_MAX_COMMUNITIES = "16"   # split until 16 communities; the best-modularity level is kept

# The ordered list of scripts to run, each with its arguments.
steps = [["data/build_network.py"], ["data/validate.py"]]
for path, season, attr in SEASONS:
    steps.append(["analysis/metrics.py", path, season, attr])
    steps.append(["analysis/girvan_newman.py", path, season, attr, GN_MAX_COMMUNITIES])
    steps.append(["figures/make_figures.py", path, season, attr])
    steps.append(["analysis/small_world.py", path, season])
steps += [["figures/make_figures_cd.py"], ["figures/make_figures_stats.py"], ["figures/presentation/facts.py"]]

# small_world.py appends one line per season, so start from an empty file
Path("results/small_world.jsonl").unlink(missing_ok=True)

for step in steps:
    print(f"\n=== python {' '.join(step)}", flush=True)
    subprocess.run([sys.executable] + step, check=True)
print("\nAll steps finished.")
