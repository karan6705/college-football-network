"""Rebuild every network, result, figure and the presentation numbers with one command.

Usage (from the repo root):
    python figures/run_all.py

Steps
  1. data/build_network.py            GraphML for 2025 and 2026 from the saved raw API data
  2. analysis/metrics.py              required metrics, per season
  3. analysis/girvan_newman.py        our Girvan-Newman loop, ARI and NMI, per season
  4. figures/make_figures.py          figures (a) and (b), per season
  5. figures/make_figures_cd.py       figure (c) map, geography, figure (d) movers
  6. figures/make_figures_stats.py    graph statistics, small-world test, figure (e)
  7. figures/presentation/facts.py    every number used in the slides
"""

import subprocess
import sys

SEASONS = [("data/football.gml", "2000", "value"),
           ("data/football_2025.graphml", "2025", "conference_2025"),
           ("data/football_2026.graphml", "2026", "conference_2026")]

steps = [["data/build_network.py"]]
for path, season, attr in SEASONS:
    steps.append(["analysis/metrics.py", path, season, attr])
    steps.append(["analysis/girvan_newman.py", path, season, attr])
    steps.append(["figures/make_figures.py", path, season, attr])
steps += [["figures/make_figures_cd.py"], ["figures/make_figures_stats.py"], ["figures/presentation/facts.py"]]

for step in steps:
    print(f"\n=== python {' '.join(step)}", flush=True)
    subprocess.run([sys.executable] + step, check=True)
print("\nAll steps finished.")
