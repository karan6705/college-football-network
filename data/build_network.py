"""Build the 2026 and 2025 FBS regular-season game networks from the CollegeFootballData API.

Usage (from the repo root):
    .venv/bin/python data/build_network.py            # use saved raw responses in data/raw/ if present
    .venv/bin/python data/build_network.py --refresh  # re-pull everything from the API first

The API key is read from CFBD_API_KEY in a .env file at the repo root. It is only needed
for the first pull or with --refresh; anyone can rebuild the graphs from data/raw/.

What it does
  1. Pulls regular-season games and team info for each season and saves the raw JSON
     responses to data/raw/ (with a manifest of URLs, parameters and fetch times), so every
     edge traces back to a CFBD game ID.
  2. Keeps only games where both teams are on that season's FBS team list and drops every
     game that is not seasonType "regular".
  3. Drops conference championship games that the API labels as regular season (detected
     from the game's "notes" text) and lists them.
  4. Lists team pairs that still meet more than once. Any other drop must be approved and
     added to APPROVED_EXTRA_DROPS below with a reason; until then the script stops.
  5. Writes data/football_<season>.graphml. Nodes are keyed by CFBD team ID.
       node: school, conference_2026, conference_2025, moved (yes/no), latitude, longitude
       edge: game_id, week, conference_game (yes/no), played (yes/no)
  6. Downloads Mark Newman's 2000 network (football.gml + football.txt) into data/.
  7. Prints checks per season and compares them with the proposal's expected counts.
     Exit code 1 if any check fails or doesn't match.
"""
import argparse
import io
import json
import os
import sys
import zipfile
from datetime import datetime, timezone

import networkx as nx
import requests

# HERE: this data/ folder; ROOT: the repo root (holds .env); RAW: saved API responses.
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(HERE, "raw")
# CollegeFootballData API base URL, and the seasons we build.
API = "https://api.collegefootballdata.com"
SEASONS = [2026, 2025]
# Prefix for the 2025 conference of schools that were not FBS in 2025 (e.g. 'Not FBS (MVFC)').
NOT_FBS = "Not FBS"

# Expected counts, used only for comparison, never written into the data.
# 2025 edges: the proposal said 755, but that count included the 9 conference championship
# games. With them dropped (3 were not rematches) the script finds 752. Approved Nov 9.
EXPECTED = {
    2026: {"nodes": 138, "edges": 761, "components": 1, "edges_approx": True},
    2025: {"nodes": 136, "edges": 752, "components": 1, "edges_approx": False},
}

# Game IDs to drop beyond championship games. Only add an entry after Nimran approves it.
# Format: {game_id: "reason"}
APPROVED_EXTRA_DROPS = {}

# Team pairs allowed to meet twice in the regular season, by school name. Both games stay
# on the one edge (game_id and week list both). Only add a pair after Nimran approves it.
APPROVED_REPEATS = {
    2025: {frozenset({"Oregon State", "Washington State"}):
           "only two Pac-12 members in 2025, home-and-home series; approved Nov 9"},
}

# Where to download Newman's 2000 network (tried in order).
NEWMAN_URLS = [
    "https://websites.umich.edu/~mejn/netdata/football.zip",
    "http://www-personal.umich.edu/~mejn/netdata/football.zip",
]


# ---------------------------------------------------------------- API + raw files

def load_key():
    """Return the CFBD API key from .env (or the CFBD_API_KEY environment variable); stop with a message if it is missing."""
    path = os.path.join(ROOT, ".env")
    try:
        from dotenv import dotenv_values
        key = dotenv_values(path).get("CFBD_API_KEY")
    except ImportError:
        key = None
    key = key or os.environ.get("CFBD_API_KEY")
    if not key:
        sys.exit("CFBD_API_KEY not found. Put CFBD_API_KEY=<your key> in .env at the repo root.")
    return key.strip()


def raw_path(name):
    """Return the path of a raw API response file inside data/raw/."""
    return os.path.join(RAW, name)


def fetch(session, endpoint, params, filename, manifest):
    """Call one API endpoint, save the JSON response to data/raw/<filename>, and record the request in the manifest."""
    url = API + endpoint
    r = session.get(url, params=params, timeout=60)
    if r.status_code != 200:
        sys.exit(f"API error {r.status_code} for {endpoint} {params}: {r.text[:300]}")
    data = r.json()
    with open(raw_path(filename), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write("\n")
    manifest[filename] = {
        "url": url,
        "params": params,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "records": len(data),
    }
    print(f"  pulled {endpoint} {params} -> data/raw/{filename} ({len(data)} records)")


def pull_all():
    """Download games and team lists for every season from the API and write data/raw/manifest.json."""
    os.makedirs(RAW, exist_ok=True)
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {load_key()}"
    session.headers["Accept"] = "application/json"
    manifest = {}
    print("Pulling from the CollegeFootballData API")
    for year in SEASONS:
        fetch(session, "/games", {"year": year, "seasonType": "regular"},
              f"games_{year}_regular.json", manifest)
        fetch(session, "/teams/fbs", {"year": year}, f"teams_fbs_{year}.json", manifest)
        fetch(session, "/teams", {"year": year}, f"teams_all_{year}.json", manifest)
    with open(raw_path("manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")


def read_raw(filename):
    """Load a saved raw API response from data/raw/."""
    with open(raw_path(filename), encoding="utf-8") as f:
        return json.load(f)


def have_raw():
    """True if every raw response file needed to build the networks is already saved."""
    return all(os.path.exists(raw_path(f"{kind}_{y}{suffix}.json"))
               for y in SEASONS
               for kind, suffix in [("games", "_regular"), ("teams_fbs", ""), ("teams_all", "")])


def g(d, *names):
    """Read a field that may be camelCase (API v2) or snake_case (API v1)."""
    for n in names:
        if n in d and d[n] is not None:
            return d[n]
    return None


# ---------------------------------------------------------------- building

def team_tables():
    """Return, per season, the FBS teams by ID and every team's conference by ID (used for schools new to FBS)."""
    fbs, conf_any = {}, {}
    for year in SEASONS:
        fbs[year] = {t["id"]: t for t in read_raw(f"teams_fbs_{year}.json")}
        conf_any[year] = {t["id"]: t.get("conference") for t in read_raw(f"teams_all_{year}.json")}
    return fbs, conf_any


def conference_for(team_id, year, fbs, conf_any):
    """Conference in a given year. Teams not in FBS that year get 'Not FBS (<their conference>)'."""
    if team_id in fbs[year]:
        return fbs[year][team_id].get("conference") or ""
    other = conf_any[year].get(team_id)
    return f"{NOT_FBS} ({other})" if other else NOT_FBS


def is_championship(game):
    """True if the API notes mark a game as a conference championship game."""
    notes = (g(game, "notes") or "").lower()
    return "championship" in notes


def select_games(year, fbs):
    """Split one season's games into kept (FBS vs FBS regular season, not championships) and dropped by reason; also list games whose API classification disagrees with the FBS list."""
    games = read_raw(f"games_{year}_regular.json")
    fbs_ids = set(fbs[year])
    kept, dropped = [], {"postseason": [], "not_both_fbs": [], "championship": [], "approved_extra": []}
    for game in games:
        home, away = g(game, "homeId", "home_id"), g(game, "awayId", "away_id")
        if (g(game, "seasonType", "season_type") or "").lower() != "regular":
            dropped["postseason"].append(game)
        elif home not in fbs_ids or away not in fbs_ids:
            dropped["not_both_fbs"].append(game)
        elif is_championship(game):
            dropped["championship"].append(game)
        elif game["id"] in APPROVED_EXTRA_DROPS:
            dropped["approved_extra"].append(game)
        else:
            kept.append(game)
    # Cross-check: the API's own classification fields should agree with the FBS team list.
    disagree = [x for x in kept
                if {g(x, "homeClassification", "home_classification"),
                    g(x, "awayClassification", "away_classification")} - {"fbs", None}]
    return games, kept, dropped, disagree


def describe(game, fbs, year):
    """Return a one-line human-readable description of a game for the printed checks."""
    home = g(game, "homeTeam", "home_team")
    away = g(game, "awayTeam", "away_team")
    return (f"game {game['id']}, week {g(game, 'week')}: {away} at {home}"
            f"{' (neutral)' if g(game, 'neutralSite', 'neutral_site') else ''}"
            f"{' | notes: ' + g(game, 'notes') if g(game, 'notes') else ''}")


def build_graph(year, kept, fbs, conf_any):
    """Build one season's graph: a node per FBS team (school, conferences, moved, location) and one edge per matchup (game IDs, weeks, conference game, played, number of games)."""
    G = nx.Graph(season=str(year), source="CollegeFootballData API, regular season, FBS vs FBS only",
                 node_key="CFBD team ID")
    for tid, t in sorted(fbs[year].items()):
        c26 = conference_for(tid, 2026, fbs, conf_any)
        c25 = conference_for(tid, 2025, fbs, conf_any)
        attrs = {"school": t["school"], "conference_2026": c26, "conference_2025": c25,
                 "moved": "yes" if c26 != c25 else "no"}
        loc = t.get("location") or {}
        if loc.get("latitude") is not None and loc.get("longitude") is not None:
            attrs["latitude"] = float(loc["latitude"])
            attrs["longitude"] = float(loc["longitude"])
        G.add_node(str(tid), **attrs)

    meetings = {}
    for game in kept:
        pair = tuple(sorted((str(g(game, "homeId", "home_id")), str(g(game, "awayId", "away_id")))))
        meetings.setdefault(pair, []).append(game)
    for (u, v), gs in meetings.items():
        gs = sorted(gs, key=lambda x: (g(x, "week") or 0, x["id"]))
        G.add_edge(u, v,
                   game_id=";".join(str(x["id"]) for x in gs),
                   week=";".join(str(g(x, "week")) for x in gs),
                   conference_game="yes" if all(g(x, "conferenceGame", "conference_game") for x in gs) else "no",
                   played="yes" if all(g(x, "completed") for x in gs) else "no",
                   games=len(gs))
    repeats = {p: gs for p, gs in meetings.items() if len(gs) > 1}
    return G, repeats


# ---------------------------------------------------------------- Newman 2000

def download_newman():
    """Download Newman's 2000 football.gml and football.txt into data/ unless already present; return True on success."""
    gml = os.path.join(HERE, "football.gml")
    if os.path.exists(gml):
        print("2000: data/football.gml already present, not re-downloading")
        return True
    for url in NEWMAN_URLS:
        try:
            r = requests.get(url, timeout=60)
            if r.status_code != 200:
                continue
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                for name in ("football.gml", "football.txt"):
                    with open(os.path.join(HERE, name), "wb") as f:
                        f.write(z.read(name))
            print(f"2000: downloaded {url} -> data/football.gml, data/football.txt")
            return True
        except (requests.RequestException, zipfile.BadZipFile, KeyError) as e:
            print(f"2000: {url} failed ({e})")
    print("2000: could not download football.gml")
    return False


# ---------------------------------------------------------------- checks

def run_checks(year, G, raw_games, kept, dropped, disagree, repeats, fbs):
    """Print the data checks for one season (drops, counts, components, duplicates, missing values) and compare them with the expected counts; return True if all pass."""
    ok = True
    exp = EXPECTED[year]
    print(f"\n========== {year} ==========")
    print(f"raw regular-season games from API: {len(raw_games)}")
    print(f"dropped, not seasonType regular:   {len(dropped['postseason'])}")
    print(f"dropped, not both teams FBS:       {len(dropped['not_both_fbs'])}")
    print(f"dropped, championship games:       {len(dropped['championship'])}")
    for x in dropped["championship"]:
        print(f"    - {describe(x, fbs, year)}")
    if dropped["approved_extra"]:
        print(f"dropped, approved extra:           {len(dropped['approved_extra'])}")
        for x in dropped["approved_extra"]:
            print(f"    - {describe(x, fbs, year)}  [{APPROVED_EXTRA_DROPS[x['id']]}]")
    print(f"games kept (FBS vs FBS):           {len(kept)}")
    played = sum(1 for x in kept if g(x, "completed"))
    print(f"  played: {played}, not yet played: {len(kept) - played}")
    if disagree:
        ok = False
        print(f"WARNING: {len(disagree)} kept games where the API classification is not fbs:")
        for x in disagree:
            print(f"    - {describe(x, fbs, year)}")

    print(f"\nteam pairs that met more than once (after drops): {len(repeats)}")
    unapproved = 0
    for (u, v), gs in sorted(repeats.items()):
        pair = frozenset({G.nodes[u]["school"], G.nodes[v]["school"]})
        reason = APPROVED_REPEATS.get(year, {}).get(pair)
        print(f"  {G.nodes[u]['school']} vs {G.nodes[v]['school']}: "
              f"{'kept both [' + reason + ']' if reason else 'NOT APPROVED'}")
        for x in gs:
            print(f"    - {describe(x, fbs, year)}")
        unapproved += not reason
    if unapproved:
        ok = False
        print("  STOP: these need a decision before anything else is dropped.")

    n, m = G.number_of_nodes(), G.number_of_edges()
    comps = nx.number_connected_components(G)
    isolated = [G.nodes[x]["school"] for x in nx.isolates(G)]
    schools = [d["school"] for _, d in G.nodes(data=True)]
    dup_names = sorted({s for s in schools if schools.count(s) > 1})
    conf_attr = f"conference_{year}"
    no_conf = sorted(d["school"] for _, d in G.nodes(data=True) if not d.get(conf_attr))
    no_loc = sorted(d["school"] for _, d in G.nodes(data=True) if "latitude" not in d)
    no_edge_id = sum(1 for *_, d in G.edges(data=True) if not d.get("game_id"))
    confs = sorted({d[conf_attr] for _, d in G.nodes(data=True)})

    print(f"\nnodes (teams):                     {n}   expected {exp['nodes']}")
    print(f"edges (unique matchups):           {m}   expected {'about ' if exp['edges_approx'] else ''}{exp['edges']}")
    print(f"connected components:              {comps}   expected {exp['components']}")
    print(f"isolated teams (no FBS games):     {len(isolated)} {isolated if isolated else ''}")
    print(f"duplicate team names:              {len(dup_names)} {dup_names if dup_names else ''}")
    raw_ids = [t["id"] for t in read_raw(f"teams_fbs_{year}.json")]
    dup_ids = len(raw_ids) - len(set(raw_ids))
    print(f"duplicate team IDs in API list:    {dup_ids}")
    conf_games = sum(1 for *_, d in G.edges(data=True) if d["conference_game"] == "yes")
    print(f"conference-game edges:             {conf_games} of {G.number_of_edges()}")
    print(f"teams missing {conf_attr}:    {len(no_conf)} {no_conf if no_conf else ''}")
    print(f"teams missing latitude/longitude:  {len(no_loc)} {no_loc if no_loc else ''}")
    print(f"edges missing game_id:             {no_edge_id}")
    print(f"distinct {conf_attr} values: {len(confs)}")
    for c in confs:
        print(f"    {c}: {sum(1 for _, d in G.nodes(data=True) if d[conf_attr] == c)}")

    if year == 2026:
        movers = sorted((d["school"], d["conference_2025"], d["conference_2026"])
                        for _, d in G.nodes(data=True) if d["moved"] == "yes")
        print(f"teams with moved = yes: {len(movers)}  (proposal says 11 schools changed conferences)")
        for s, a, b in movers:
            print(f"    {s}: {a} -> {b}")

    if n != exp["nodes"] or comps != exp["components"] or (not exp["edges_approx"] and m != exp["edges"]):
        ok = False
    if exp["edges_approx"] and m != exp["edges"]:
        print(f"NOTE: {m} edges vs about {exp['edges']} expected; difference {m - exp['edges']:+d}")
    if dup_names or dup_ids or no_conf or no_edge_id or isolated:
        ok = False
    print(f"\n{year} checks: {'ALL MATCH' if ok else 'MISMATCH OR ISSUE - see above'}")
    return ok


def main():
    """Use saved raw data (or re-pull with --refresh), build and check both seasons, write the GraphML files, and fetch the 2000 file."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="re-pull all raw data from the API")
    args = ap.parse_args()

    if args.refresh or not have_raw():
        pull_all()
    else:
        print("Using saved raw responses in data/raw/ (pass --refresh to re-pull)")

    fbs, conf_any = team_tables()
    all_ok = True
    for year in SEASONS:
        raw_games, kept, dropped, disagree = select_games(year, fbs)
        G, repeats = build_graph(year, kept, fbs, conf_any)
        out = os.path.join(HERE, f"football_{year}.graphml")
        nx.write_graphml(G, out)
        print(f"\nwrote data/football_{year}.graphml")
        all_ok &= run_checks(year, G, raw_games, kept, dropped, disagree, repeats, fbs)

    print()
    all_ok &= download_newman()
    if os.path.exists(os.path.join(HERE, "football.gml")):
        G0 = nx.read_gml(os.path.join(HERE, "football.gml"))
        print(f"2000: {G0.number_of_nodes()} nodes, {G0.number_of_edges()} edges, "
              f"{nx.number_connected_components(G0)} connected components")

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
