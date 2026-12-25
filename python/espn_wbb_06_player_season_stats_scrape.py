"""Scrape ESPN women's-college-basketball athlete season stats.

Output: ``wbb/player_season_stats/json/{season}/{athlete_id}.json`` --
raw ESPN response. The downstream R parser in ``wehoop-wbb-data`` reads
these JSONs to build the per-season tidy player-stats frame.

Athlete ids are sourced from the ``espn_womens_college_basketball_player_boxscores``
release on sportsdataverse-data -- the union of every athlete who appeared in
a box score during the requested season. That release is the authoritative
"who played in season Y" list; ESPN's ``/teams/{id}/roster`` endpoint ignores
the ``season`` query param and only ever returns the *current* roster, so it
cannot supply historical rosters (see the NBA sibling,
``hoopR-nba-raw/python/scrape_nba_player_stats.py``, for the same pattern).

``--behind`` is the later-in-the-day catch-up. ESPN's women's career stats
trail last night's games at the 6:30 AM ET run: on 2026-12-21, 1,473 players had
one game fewer here than in the box scores. It fetches only the players whose
captured ``gamesPlayed`` is below their box-score games (or who have no capture
yet) and leaves every other file alone.

Requirements:
    Depends on the ``espn_wbb_player_stats`` helper added to
    ``sportsdataverse-py`` (sportsdataverse/wbb/wbb_player_stats.py).
"""

import argparse
import concurrent.futures
import gc
import io
import json
import logging
import sys
import time
from pathlib import Path

from scrape_common.outcomes import finish_step
from sportsdataverse.dl_utils import download
from sportsdataverse.errors import NoDataError
from sportsdataverse.scrape.espn.persist import write_payload

# Imported direct from the module path because the new helpers are not yet
# re-exported via sportsdataverse.wbb.__init__.
# _v3 == the site.web.api common/v3 .../athletes/{id}/stats CAREER endpoint,
# which is what every file under wbb/player_season_stats/json/ is and what the
# downstream parser reads (categories[].statistics[]). The unsuffixed
# espn_wbb_player_stats is core-v2 /athletes/{id}/statistics -- a DIFFERENT
# API returning $ref/season/athlete/splits. It imports fine and fails silently,
# so do not "simplify" this import.
from sportsdataverse.wbb import espn_wbb_player_stats_v3
from tqdm import tqdm

logging.basicConfig(
    level=logging.INFO,
    filename="wehoop_wbb_raw_player_stats_logfile.txt",
)
logger = logging.getLogger(__name__)

PATH_TO_OUTPUT = "wbb/player_season_stats/json"
MAX_RETRIES = 5
PLAYER_BOX_RELEASE = (
    "https://github.com/sportsdataverse/sportsdataverse-data/releases/"
    "download/espn_womens_college_basketball_player_boxscores/player_box_{season}.parquet"
)
# Player stats endpoint is per-athlete; ESPN rate-limits more aggressively
# here than on the per-team roster endpoint, so default cores is lower.
DEFAULT_THREADS = 4


def fetch_athlete_ids_for_season(season, outcomes):
    """Read the espn_womens_college_basketball_player_boxscores release
    parquet for ``season`` and return the unique integer athlete ids that
    appeared that year. Never raises -- any failure (network, missing
    season, bad parquet) is logged and yields an empty list so one bad
    season can't abort a multi-season run."""
    url = PLAYER_BOX_RELEASE.format(season=int(season))
    try:
        import pandas as pd

        resp = download(url)
        content = resp.content if hasattr(resp, "content") else resp
        df = pd.read_parquet(io.BytesIO(content), columns=["athlete_id"])
        ids = sorted(
            {
                int(x)
                for x in df["athlete_id"].dropna().unique()
                if str(x).strip().isdigit() or isinstance(x, (int, float))
            }
        )
        return ids
    except NoDataError:
        logger.info(f"no player_box release for {season} yet")
        return []
    except Exception as e:  # noqa: BLE001
        logger.warning(f"could not list player_box athletes for {season}: {e!r}")
        outcomes.append(f"err player_box_{season}: {e}")
        return []


def captured_games_played(path, season):
    """``gamesPlayed`` for ``season`` in a captured career payload; 0 when the
    file, the season or the stat is missing, so the athlete is fetched again."""
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    games = 0
    for category in payload.get("categories") or []:
        names = category.get("names") or []
        if "gamesPlayed" not in names:
            continue
        i = names.index("gamesPlayed")
        for row in category.get("statistics") or []:
            stats = row.get("stats") or []
            if (row.get("season") or {}).get("year") != int(season) or len(stats) <= i:
                continue
            try:
                games = max(games, int(float(stats[i])))
            except (TypeError, ValueError):
                continue
    return games


def fetch_box_games_played(season):
    """Games with minutes per athlete id, from the published player box scores.

    Raises when the release cannot be read: an empty answer would make a
    catch-up that did nothing look like one with nothing to do."""
    import pandas as pd

    resp = download(PLAYER_BOX_RELEASE.format(season=int(season)))
    if resp.status_code != 200:
        raise RuntimeError(f"player_box {season}: HTTP {resp.status_code}")
    df = pd.read_parquet(io.BytesIO(resp.content), columns=["athlete_id", "game_id", "minutes"])
    df = df[(pd.to_numeric(df["minutes"], errors="coerce") > 0) & df["athlete_id"].notna()]
    games = df.groupby("athlete_id")["game_id"].nunique()
    return {int(athlete_id): int(n) for athlete_id, n in games.items()}


def athletes_behind(box_games, output_dir, season):
    """Athlete ids whose capture has fewer games than their box scores.

    Never the other way round: ESPN counts games it published no box score for,
    so a capture ahead of the box scores is normal."""
    return sorted(
        aid
        for aid, games in box_games.items()
        if captured_games_played(Path(output_dir) / f"{aid}.json", season) < games
    )


def catch_up_season(season, cores):
    """Fetch again the athletes whose captured season trails the box scores."""
    output_dir = Path(f"{PATH_TO_OUTPUT}/{season}")
    output_dir.mkdir(parents=True, exist_ok=True)
    box_games = fetch_box_games_played(season)
    before = athletes_behind(box_games, output_dir, season)
    outcomes: list[str] = []
    if before:
        outcomes = download_player_stats_batch(season, before, output_dir, True, cores)
    after = athletes_behind({aid: box_games[aid] for aid in before}, output_dir, season)
    summary = f"season={season} athletes={len(box_games)} behind={len(before)} still_behind={len(after)}"
    logger.info(summary)
    print(f"Season stats catch-up: {summary}")
    return outcomes


def download_player_stats_batch(season, athlete_ids, output_dir, rerun_existing, cores):
    outcomes: list[str] = []
    threads = min(cores, max(1, len(athlete_ids)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
        futs = {
            executor.submit(download_player_stats, season, aid, output_dir, rerun_existing): aid
            for aid in athlete_ids
        }
        for fut in tqdm(
            concurrent.futures.as_completed(futs),
            total=len(futs),
            desc=f"WBB player stats {season}",
        ):
            outcomes.append(fut.result())
    return outcomes


def download_player_stats(season, athlete_id, output_dir, rerun_existing):
    out_path = Path(output_dir) / f"{athlete_id}.json"
    if out_path.exists() and not rerun_existing:
        return f"skip {athlete_id}"
    try:
        raw = espn_wbb_player_stats_v3(
            athlete_id=int(athlete_id),
            season=int(season),
            return_parsed=False,
            num_retries=MAX_RETRIES,
        )
        # ESPN answers a failure with HTTP 200 and an error BODY, which is not
        # an exception and so sailed past the handler below straight onto disk.
        # Because the raw tree is the checkpoint, that made the gap permanent.
        if not write_payload(out_path, raw):
            logger.warning(f"season={season} athlete_id={athlete_id} refused: provider error body")
            return f"err {athlete_id}: provider error body"
        return f"ok {athlete_id}"
    except NoDataError:
        return f"no_data {athlete_id}"
    except Exception as e:
        logger.warning(f"season={season} athlete_id={athlete_id} failed: {e!r}")
        return f"err {athlete_id}: {e}"


def scrape_season(season, cores, rerun_existing):
    output_dir = Path(f"{PATH_TO_OUTPUT}/{season}")
    output_dir.mkdir(parents=True, exist_ok=True)
    outcomes: list[str] = []
    athlete_ids = fetch_athlete_ids_for_season(season, outcomes)
    logger.info(f"season={season} athletes={len(athlete_ids)}")
    if not athlete_ids:
        logger.info(f"No athlete ids for {season}; skipping")
        return outcomes
    t0 = time.time()
    outcomes += download_player_stats_batch(season, athlete_ids, output_dir, rerun_existing, cores)
    t1 = time.time()
    logger.info(
        f"{(t1 - t0) / 60:.2f} minutes to download {len(athlete_ids)} player-stat payloads for {season}."
    )
    return outcomes


def main(args):
    if args.start_year < 2002:
        start_year = 2002
    else:
        start_year = args.start_year
    end_year = args.end_year if args.end_year is not None else start_year
    cores = args.cores if args.cores is not None else DEFAULT_THREADS

    outcomes: list[str] = []
    for season in range(start_year, end_year + 1):
        if args.behind:
            outcomes += catch_up_season(season, cores)
        else:
            outcomes += scrape_season(season, cores, args.rerun_existing)

    gc.collect()
    return finish_step("player stats", outcomes)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--start_year",
        "-s",
        type=int,
        required=True,
        help="Start year of WBB player-stats scrape (YYYY)",
    )
    parser.add_argument(
        "--end_year",
        "-e",
        type=int,
        help="End year of WBB player-stats scrape (YYYY)",
    )
    parser.add_argument(
        "--cores",
        "-c",
        type=int,
        default=DEFAULT_THREADS,
        help="Concurrent worker threads (default 4 -- ESPN rate-limits per-athlete more aggressively).",
    )
    parser.add_argument(
        "--rerun_existing",
        "-r",
        nargs="?",
        const=True,
        default=False,
        type=lambda v: str(v).lower() in ("true", "1", "yes", "y", "t"),
        help="Re-scrape stats even when the output file already exists. Accepts a true/false value (e.g. `-r true`) for compat with the legacy umbrella workflow; bare `-r` defaults to True.",
    )
    parser.add_argument(
        "--behind",
        action="store_true",
        help="Fetch only the athletes whose captured gamesPlayed trails their box scores (ignores -r).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    sys.exit(main(parse_args()))
