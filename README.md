# Premier League results analysis (2024/25 and 2025/26)

A small SQL and Python project on public football data. It loads match results into SQLite, then answers a few questions with plain SQL (joins, views, window functions, aggregates).

## Data
Match results and stats from [football-data.co.uk](https://www.football-data.co.uk/englandm.php), files `E0_2425.csv` and `E0_2526.csv` (380 matches each). The script downloads them into `data/` on the first run.

## What it answers
- Final top 10 table for 2025/26 (points, goals for/against, goal difference)
- Home advantage: home win, draw and away win rates per season, plus goals per match
- Shot conversion (goals per shot) by team over two seasons
- Average yellow cards per match by referee (15+ matches)
- Points in the last 10 matches of 2025/26 (late-season form)

## Run it
Python 3.9+ with only the standard library:

```
python analyze.py
```

This builds an in-memory SQLite database, runs `sql/queries.sql`, prints the tables and writes `RESULTS.md`.

## Files
- `analyze.py`: downloads and loads the CSVs, creates a `matches` table and a `team_matches` view (one row per team per match), runs the queries
- `sql/queries.sql`: the five queries
- `RESULTS.md`: output of the last run

## Findings
- Arsenal finished first in 2025/26 with 85 points and the best goal difference (+44), and also had the best form in the last 10 matches (24 points).
- Home advantage was a bit stronger in 2025/26 (42.6% home wins, 30.0% away wins) than in 2024/25 (40.8% and 34.7%), and scoring dropped from 2.93 to 2.75 goals per match.
- Brentford had the highest shot conversion (14.3%) of teams with 300+ shots, from far fewer shots than the top sides.
- Referee yellow-card averages range from about 4.0 to 4.5 per match among those with 15+ matches. This is descriptive only, since match assignments are not random.

## Limits
Two seasons is a small sample. Conversion uses all shots, not shots on target or expected goals.
