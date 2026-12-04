"""Parse a Sports-Reference season schedule (rawHtml in a Firecrawl JSON) into an FBS-vs-FBS edge list.
A team counts as FBS when Sports-Reference links its school page (FCS opponents are plain text)."""
import json, re, sys, csv
src, out = sys.argv[1], sys.argv[2]
h = json.load(open(src))['rawHtml']
body = h[h.find('id="schedule"'):]
body = body[:body.find('</table>')]
rows = re.findall(r'<tr[^>]*data-row[^>]*>(.*?)</tr>', body, re.S)
def cell(r, stat):
    m = re.search(r'data-stat="%s"[^>]*>(.*?)</td>' % stat, r, re.S); return m.group(1) if m else ''
games = []
for r in rows:
    w, l = cell(r, 'winner_school_name'), cell(r, 'loser_school_name')
    ws, ls = re.search(r'schools/([^/]+)/', w), re.search(r'schools/([^/]+)/', l)
    games.append(dict(week=re.sub('<.*?>','',cell(r,'week_number')).strip(), date=re.sub('<.*?>','',cell(r,'date_game')).strip(),
                      a=ws.group(1) if ws else 'FCS:'+re.sub('<.*?>','',w).strip(),
                      b=ls.group(1) if ls else 'FCS:'+re.sub('<.*?>','',l).strip(),
                      notes=re.sub('<.*?>','',cell(r,'notes')).strip(),
                      played=bool(re.sub('<.*?>','',cell(r,'winner_points')).strip())))
with open(out,'w',newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(games[0])); wr.writeheader(); wr.writerows(games)
fbs = [g for g in games if not g['a'].startswith('FCS:') and not g['b'].startswith('FCS:')]
teams = {t for g in fbs for t in (g['a'], g['b'])}
pairs = {tuple(sorted((g['a'], g['b']))) for g in fbs}
print(f"rows={len(games)} fbs_games={len(fbs)} teams={len(teams)} unique_pairs={len(pairs)} played={sum(g['played'] for g in fbs)}")
print("notes:", sorted({g['notes'] for g in games if g['notes']})[:20])
