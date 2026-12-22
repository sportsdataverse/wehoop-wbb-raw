"""Compile every per-season schedule into the master + coverage index.

Runs LAST in the daily scrape. It stamps each season file with the ``has_*``
capture flags (which requires steps 02-09 to have finished), then unions the
season files into the master and aggregates the coverage table.

Previously the master was glued together inside step 01, which runs first and
therefore could not know what the rest of the run had captured.

Example:
    Rebuild everything::

        uv run python python/espn_wbb_99_schedule_master_creation.py

    Only restamp and rebuild for a season range::

        uv run python python/espn_wbb_99_schedule_master_creation.py -s 2024 -e 2026
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
import polars as pl
from sportsdataverse.scrape.espn.ids import with_int64_ids
from sportsdataverse.scrape.espn.master import build_coverage, build_master
from sportsdataverse.scrape.espn.schedule import add_capture_columns

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAGUE = "wbb"
SEASON_DIR = REPO_ROOT / LEAGUE / "schedules" / "parquet"
MASTER_PATH = REPO_ROOT / LEAGUE / f"{LEAGUE}_schedule_master.parquet"
COVERAGE_PATH = REPO_ROOT / LEAGUE / f"{LEAGUE}_schedule_coverage.parquet"
STANDINGS_DIR = REPO_ROOT / LEAGUE / "standings" / "json"

# Team games the standings count and the schedule lacks: a season fails past the larger of
# these. Measured 2026-12-22 on 2001-2027: 1,217 of 9,002 for 2002 and 634 of 11,555 for 2025,
# both files with game days absent, and at most 4 of about 10,000 for every other season.
MAX_MISSING_TEAM_GAMES = 20
MAX_MISSING_SHARE = 0.005

COMPLETED = pl.col("status_type_completed").cast(pl.String).str.to_lowercase().is_in(["true", "1"])

# Published id dtype: Int64 for every `id` / `*_id` column of the schedule (id, type_id,
# status_type_id, game_id, home_id, away_id, venue_id, home_venue_id, away_venue_id,
# home_conference_id, away_conference_id, groups_id, tournament_id), whatever dtype sdv-py
# returns (String before its Int64 id contract, Int64 after it). The .rds gets R integer.
INT32_MAX = 2**31 - 1


def is_id_column(name: str) -> bool:
    return name == "id" or name.endswith("_id")


def _id_prep(df: pl.DataFrame, c: str) -> pl.Expr:
    dtype = df.schema[c]
    if dtype == pl.String:
        return pl.col(c).str.strip_chars().replace("", None)
    if dtype.is_float():
        return pl.col(c).fill_nan(None)
    return pl.col(c).cast(pl.Int64) if dtype == pl.Null else pl.col(c)


def cast_ids_int64(df: pl.DataFrame | pd.DataFrame, *, rds: bool = False):
    """Cast every id column to Int64, strictly; a pandas frame comes back pandas.

    Strings are stripped and ``""`` becomes null; a whole-number float is accepted and NaN
    becomes null. Anything else (``"abc"``, ``1.5``) raises ``ValueError`` instead of nulling.
    ``rds=True`` (pandas only) returns nullable ``Int32`` instead: pyreadr writes that as R
    integer with NA, and cannot write an ``Int64`` NA at all.
    """
    if isinstance(df, pd.DataFrame):
        out = df.copy()
        for c in filter(is_id_column, out.columns):
            col = cast_ids_int64(pl.DataFrame({c: pl.from_pandas(out[c])})).get_column(c)
            if rds and (col.abs() > INT32_MAX).any():  # Int64 -> Int32 would wrap silently
                raise ValueError(f"{c!r} exceeds the R integer range")
            out[c] = pd.array(col.to_list(), dtype="Int32" if rds else "Int64")
        return out
    cols = [c for c in df.columns if is_id_column(c)]
    return with_int64_ids(df.with_columns(_id_prep(df, c) for c in cols), *cols)


def standings_games(payload: object) -> dict[int, int]:
    """Games played per team id, from the overall W-L records of a standings payload."""
    out: dict[int, int] = {}
    if isinstance(payload, list):
        for item in payload:
            out |= standings_games(item)
    elif isinstance(payload, dict):
        if "team" in payload and "stats" in payload:
            for stat in payload["stats"]:
                wins, _, losses = (stat.get("displayValue") or "").partition("-")
                if stat.get("name") == "overall" and wins.isdigit() and losses.isdigit():
                    out[int(payload["team"]["id"])] = int(wins) + int(losses)
        for value in payload.values():
            out |= standings_games(value)
    return out


def count_finals(schedule: pl.DataFrame) -> int:
    return schedule.filter(COMPLETED).height


def missing_team_games(schedule: pl.DataFrame, games: dict[int, int]) -> dict[int, int]:
    """Per team, how many games its standings record has beyond the schedule's finals."""
    finals = schedule.filter(COMPLETED)
    sides = pl.concat([finals.select(team=c) for c in ("home_id", "away_id")])
    played = dict(sides.group_by("team").len().iter_rows())
    short = {team: n - played.get(team, 0) for team, n in games.items()}
    return {team: n for team, n in short.items() if n > 0}


def schedule_shortfall(schedule: pl.DataFrame, games: dict[int, int]) -> str | None:
    """Why the season's schedule is incomplete against the standings, or None."""
    short = missing_team_games(schedule, games)
    missing, total = sum(short.values()), sum(games.values())
    if missing <= max(MAX_MISSING_TEAM_GAMES, MAX_MISSING_SHARE * total):
        return None
    worst = sorted(short.items(), key=lambda kv: -kv[1])[:5]
    return (
        f"{missing} of {total} team games in the standings are not in the schedule "
        f"({len(short)} teams short; most: "
        + ", ".join(f"team {team} by {n}" for team, n in worst)
        + ")"
    )


def schedule_is_complete(season: int, schedule: pl.DataFrame) -> bool:
    """Compare one season with its committed standings; print the annotation it earns."""
    path = STANDINGS_DIR / f"{season}.json"
    try:
        games = standings_games(json.loads(path.read_text(encoding="utf-8")))
    except FileNotFoundError:
        games = {}
    except ValueError as e:
        print(f"::error ::{season} standings file is unreadable, schedule not checked: {e}")
        return False
    if not games:
        if finals := count_finals(schedule):
            print(
                f"::warning ::{season} has {finals} finals but no standings records, "
                "so its schedule was not checked"
            )
        return True
    if reason := schedule_shortfall(schedule, games):
        print(
            f"::error ::{season} schedule is incomplete, or was not refreshed in this run: {reason}"
        )
        return False
    return True


def _season_of(path: Path) -> int | None:
    stem = path.stem.rsplit("_", 1)[-1]
    return int(stem) if stem.isdigit() else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--start_year", "-s", type=int, default=None)
    parser.add_argument("--end_year", "-e", type=int, default=None)
    args = parser.parse_args(argv)

    paths = sorted(SEASON_DIR.glob(f"{LEAGUE}_schedule_*.parquet"))
    if not paths:
        print(f"::error ::no season schedules under {SEASON_DIR}")
        return 1

    # Restamp only the requested seasons, but always union ALL of them: the
    # master is the whole archive, not just this run's window.
    lo = args.start_year if args.start_year is not None else -1
    hi = args.end_year if args.end_year is not None else 10**9
    if args.start_year is not None and args.end_year is None:
        hi = args.start_year

    frames: list[pl.DataFrame] = []
    restamped = 0
    checked: list[tuple[int, pl.DataFrame]] = []
    for path in paths:
        frame = cast_ids_int64(pl.read_parquet(path))
        season = _season_of(path)
        if season is not None and lo <= season <= hi:
            frame = add_capture_columns(frame, root=REPO_ROOT, league=LEAGUE)
            frame.write_parquet(path)
            restamped += 1
            checked.append((season, frame))
        frames.append(frame)

    master = build_master(frames)
    coverage = build_coverage(master)
    master.write_parquet(MASTER_PATH)
    coverage.write_parquet(COVERAGE_PATH)

    print(f"restamped {restamped} season file(s)")
    print(f"master:   {master.height} games across {len(paths)} seasons -> {MASTER_PATH.name}")
    print(f"coverage: {coverage.height} rows -> {COVERAGE_PATH.name}")
    for flag in (c for c in master.columns if c.startswith("has_")):
        print(f"  {flag}: {master[flag].sum()}")
    # Everything is written by now; the exit code only turns the run red.
    # A list, not a generator: every season must print its own line.
    return 1 if any([not schedule_is_complete(*c) for c in checked]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
