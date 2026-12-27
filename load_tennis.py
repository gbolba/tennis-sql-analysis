"""Download ATP men's singles data and load it into a SQLite database.

Usage:  py load_tennis.py

Creates tennis.db next to this script, with three tables:
players, matches and rankings (from 2000 onwards).
Data: Jeff Sackmann / Tennis Abstract, CC BY-NC-SA 4.0.
"""
import sqlite3
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

BASE_URL = "https://huggingface.co/datasets/Aneeshers/tennis-sackmann-archive/resolve/main/atp/"
FIRST_YEAR = 1968
HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
DB_PATH = HERE / "tennis.db"

SCHEMA = """
CREATE TABLE players (
    player_id   INTEGER PRIMARY KEY,
    first_name  TEXT,
    last_name   TEXT,
    hand        TEXT,      -- R = right, L = left, U = unknown
    birth_date  TEXT,      -- YYYY-MM-DD
    country     TEXT,      -- three-letter code, e.g. GRE
    height_cm   INTEGER
);

CREATE TABLE matches (
    match_id            INTEGER PRIMARY KEY,
    tourney_id          TEXT NOT NULL,
    tourney_name        TEXT,
    surface             TEXT,      -- Hard, Clay, Grass, Carpet
    tourney_level       TEXT,      -- G = Grand Slam, M = Masters, ...
    tourney_date        TEXT,      -- start of the tournament, YYYY-MM-DD
    round               TEXT,      -- F = final, SF = semi-final, ...
    best_of             INTEGER,
    winner_id           INTEGER NOT NULL REFERENCES players(player_id),
    loser_id            INTEGER NOT NULL REFERENCES players(player_id),
    score               TEXT,
    minutes             INTEGER,
    winner_age          REAL,
    loser_age           REAL,
    winner_rank         INTEGER,   -- ranking when the tournament started
    loser_rank          INTEGER,
    winner_rank_points  INTEGER,
    loser_rank_points   INTEGER,
    w_ace               INTEGER,   -- w_ = winner, l_ = loser
    w_df                INTEGER,   -- double faults
    w_bpSaved           INTEGER,   -- break points saved
    w_bpFaced           INTEGER,
    l_ace               INTEGER,
    l_df                INTEGER,
    l_bpSaved           INTEGER,
    l_bpFaced           INTEGER
);

CREATE TABLE rankings (
    ranking_date  TEXT NOT NULL,   -- YYYY-MM-DD
    player_id     INTEGER NOT NULL REFERENCES players(player_id),
    rank          INTEGER NOT NULL,
    points        INTEGER,
    PRIMARY KEY (ranking_date, player_id)
);
"""

INDEXES = """
CREATE INDEX idx_matches_winner ON matches(winner_id);
CREATE INDEX idx_matches_loser ON matches(loser_id);
CREATE INDEX idx_rankings_player ON rankings(player_id);
"""


def download(name, required=True):
    """Download one CSV into data/ (skipped if already there). Return its path."""
    path = DATA_DIR / name
    if path.exists():
        return path
    print(f"  downloading {name}")
    temporary = path.with_suffix(".part")
    try:
        with urllib.request.urlopen(BASE_URL + name, timeout=60) as response:
            temporary.write_bytes(response.read())
    except urllib.error.HTTPError as error:
        if error.code == 404 and not required:
            return None
        raise
    temporary.replace(path)
    return path


def to_iso_date(column):
    """Turn 20040628 into 2004-06-28. Invalid dates become empty (NULL)."""
    dates = pd.to_datetime(column.astype("string"), format="%Y%m%d", errors="coerce")
    return dates.dt.strftime("%Y-%m-%d")


def table_columns(con, table):
    return [row[1] for row in con.execute(f"PRAGMA table_info({table})")]


def load_players(con):
    df = pd.read_csv(download("atp_players.csv"), dtype={"dob": "string"}, low_memory=False)
    df = df.rename(columns={
        "name_first": "first_name", "name_last": "last_name",
        "ioc": "country", "height": "height_cm",
    })
    df["birth_date"] = to_iso_date(df["dob"])
    df = df.drop_duplicates("player_id")
    df[table_columns(con, "players")].to_sql("players", con, if_exists="append", index=False)


def load_matches(con):
    frames = []
    for year in range(FIRST_YEAR, date.today().year + 1):
        # The newest year may not have been published yet.
        path = download(f"atp_matches_{year}.csv", required=year < date.today().year)
        if path:
            frames.append(pd.read_csv(path, low_memory=False))
    df = pd.concat(frames, ignore_index=True)
    df["tourney_date"] = to_iso_date(df["tourney_date"])
    df["match_id"] = range(1, len(df) + 1)
    df[table_columns(con, "matches")].to_sql("matches", con, if_exists="append", index=False)


def load_rankings(con):
    files = ["atp_rankings_00s.csv", "atp_rankings_10s.csv",
             "atp_rankings_20s.csv", "atp_rankings_current.csv"]
    df = pd.concat([pd.read_csv(download(name)) for name in files], ignore_index=True)
    df = df.rename(columns={"player": "player_id"})
    df["ranking_date"] = to_iso_date(df["ranking_date"])
    df = df[df["ranking_date"] >= f"{FIRST_YEAR}-01-01"]
    # The "current" file can repeat weeks that are also in the 2020s file.
    df = df.drop_duplicates(["ranking_date", "player_id"])
    df[table_columns(con, "rankings")].to_sql("rankings", con, if_exists="append", index=False)


def main():
    DATA_DIR.mkdir(exist_ok=True)
    try:
        DB_PATH.unlink(missing_ok=True)   # always rebuild from scratch
    except PermissionError:
        raise SystemExit("tennis.db is open in another program. Close it (e.g. DB Browser) and try again.")
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)

    for name, load in [("players", load_players), ("matches", load_matches),
                       ("rankings", load_rankings)]:
        print(f"Loading {name}...")
        load(con)
    con.executescript(INDEXES)
    con.commit()

    print("\nDone. Rows in tennis.db:")
    for table in ("players", "matches", "rankings"):
        count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<9} {count:>10,}")
    con.close()


if __name__ == "__main__":
    main()
