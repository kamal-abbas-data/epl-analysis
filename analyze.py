"""Load Premier League results (football-data.co.uk CSVs) into SQLite and run the SQL in sql/queries.sql."""
import csv, sqlite3, re, pathlib, urllib.request
from datetime import datetime

ROOT = pathlib.Path(__file__).parent
SEASONS = {"E0_2425.csv": "2024/25", "E0_2526.csv": "2025/26"}

def parse_date(s):
    for fmt in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise ValueError(s)

def fetch_data():
    """Download the season CSVs from football-data.co.uk if they are not in data/."""
    (ROOT / "data").mkdir(exist_ok=True)
    for fname in SEASONS:
        path = ROOT / "data" / fname
        if not path.exists():
            code = fname[3:7]
            url = f"https://www.football-data.co.uk/mmz4281/{code}/E0.csv"
            urllib.request.urlretrieve(url, path)

def build_db():
    fetch_data()
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE matches (season TEXT, d TEXT, HomeTeam TEXT, AwayTeam TEXT,
        FTHG INT, FTAG INT, FTR TEXT, HS INT, AS_ INT, HY INT, AY INT, HR INT, AR INT, Referee TEXT)""")
    for fname, season in SEASONS.items():
        with open(ROOT / "data" / fname, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if not r["FTR"]:
                    continue  # unplayed
                db.execute("INSERT INTO matches VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    season, parse_date(r["Date"]), r["HomeTeam"], r["AwayTeam"],
                    int(r["FTHG"]), int(r["FTAG"]), r["FTR"], int(r["HS"]), int(r["AS"]),
                    int(r["HY"]), int(r["AY"]), int(r["HR"]), int(r["AR"]), r["Referee"]))
    # long format: one row per team per match
    db.execute("""CREATE VIEW team_matches AS
        SELECT season, d, HomeTeam AS team, FTHG AS gf, FTAG AS ga, HS AS shots FROM matches
        UNION ALL
        SELECT season, d, AwayTeam, FTAG, FTHG, AS_ FROM matches""")
    # the CSV column "AS" is a SQL keyword, so it is stored as AS_
    return db

def run_queries(db):
    text = (ROOT / "sql" / "queries.sql").read_text()
    out = []
    for block in re.split(r"-- name: ", text)[1:]:
        name, sql = block.split("\n", 1)
        cur = db.execute(sql)
        cols = [c[0] for c in cur.description]
        out.append((name.strip(), cols, cur.fetchall()))
    return out

def to_markdown(results):
    lines = ["# Results", ""]
    for name, cols, rows in results:
        lines += [f"## {name}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
        lines.append("")
    return "\n".join(lines)

if __name__ == "__main__":
    res = run_queries(build_db())
    md = to_markdown(res)
    (ROOT / "RESULTS.md").write_text(md)
    print(md)
