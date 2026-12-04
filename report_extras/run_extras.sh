#!/usr/bin/env bash
# Rebuilds the independent cross-check networks and every report-only figure from the saved raw pages.
# Run from this folder:  bash run_extras.sh
set -e
python3 parse_sr.py sched2026.json games2026.csv        # raw Sports-Reference page -> game list
python3 parse_sr.py sched2025.json games2025.csv
python3 - <<'PY'
# team -> conference lookup from the saved standings pages (conf2025.json, conf2026.json)
import json, re
for y in (2026, 2025):
    h = json.load(open(f"stand{y}.json"))["rawHtml"]
    b = h[h.find('id="standings"'):]; b = b[:b.find("</table>")]
    conf = {}
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", b, re.S):
        s = re.search(r'data-stat="school_name"[^>]*>.*?schools/([^/]+)/', r, re.S)
        c = re.search(r'data-stat="conf_abbr"[^>]*>(.*?)</td>', r, re.S)
        if s and c: conf[s.group(1)] = re.sub("<.*?>", "", c.group(1)).strip()
    json.dump(conf, open(f"conf{y}.json", "w"), indent=0)
PY
python3 build_graphs.py                                 # -> football_2025_sr.graphml, football_2026_sr.graphml
rm -f smallworld.jsonl
for f in "football_2026_sr.graphml 2026" "football_2025_sr.graphml 2025" "football.gml 2000"; do
  python3 small_world.py $f 2>/dev/null | tee -a smallworld.jsonl
done
python3 gn_check.py                                     # -> gn_results.json (Girvan-Newman, ARI/NMI, top-5 lists)
python3 make_report_figs.py                             # -> figs/*.png used in the report
