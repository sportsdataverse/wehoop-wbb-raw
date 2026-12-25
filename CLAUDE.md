# CLAUDE.md — wehoop-wbb-raw

Python scraper for ESPN women's college basketball (WBB). Commits raw per-game
ESPN JSON to git; the paired `wehoop-wbb-data` (R) reshapes it into release
parquet/csv/rds consumed by the `wehoop` R package's `load_wbb_*()` loaders.

Pipeline: `ESPN -> wehoop-wbb-raw [HERE] --push--> wehoop-wbb-data --release--> sportsdataverse-data --> wehoop`.

## Commands (verified)

Driven by `scripts/daily_wbb_scraper.sh` (getopts `-s -e -r`; loops seasons,
commits + pushes). Every scraper takes `--start_year/-s`, `--end_year/-e`, and
`-r` (spelled `--rescrape` on 01/02, `--rerun_existing` on the rest).
**`-r` defaults to false everywhere** — the raw tree is the checkpoint.
Seasons are end-of-season YYYY (2025 = 2024-25).

Script numbers are the cross-repo dataset identity (same NN = same dataset in
nba/mbb/wnba/wbb `-raw`); 05 is an intentional hole (no WBB draft). Real
dependencies: 01 before 02 (schedule enumerates games), 99 last. The driver
order is authoritative for execution and is not strictly ascending.
`wehoop-wbb-data`'s R stage numbers are a SEPARATE namespace.

| # | Script | Raw tree written |
|---:|---|---|
| 00 | `espn_wbb_00_all_scrape.py` | runs 01–09 in order |
| 01 | `espn_wbb_01_schedules_scrape.py` | `wbb/schedules/{parquet,rds}/` |
| 02 | `espn_wbb_02_pbp_scrape.py` | `wbb/json/{raw,final}/` |
| 03 | `espn_wbb_08_team_rosters_scrape.py` | `wbb/team_rosters/json/{season}/` |
| 04 | `espn_wbb_09_player_core_scrape.py` | `wbb/player_core/json/` |
| 05 | `espn_wbb_06_player_season_stats_scrape.py` | `wbb/player_season_stats/json/{season}/` |
| 06 | `espn_wbb_07_team_season_stats_scrape.py` | `wbb/team_stats/json/{season}/` |
| 07 | `espn_wbb_03_standings_scrape.py` | `wbb/standings/json/` |
| 08 | `espn_wbb_04_game_rosters_scrape.py` | `wbb/game_rosters/json/` |
| 09 | `espn_wbb_10_officials_scrape.py` | `wbb/officials/json/` |

```sh
bash scripts/daily_wbb_scraper.sh -s 2025 -e 2025 -r false   # full daily flow
bash scripts/daily_wbb_scraper.sh --print-season   # resolved season + flags, no scrape
bash scripts/daily_wbb_scraper.sh --catch-up       # later in the day: season stats for players still a game behind
uv run python python/espn_wbb_00_all_scrape.py -s 2025 -e 2025
uv run python python/espn_wbb_02_pbp_scrape.py -s 2025 -e 2025   # per-game PBP JSON
```

`-r true` re-scrapes payloads already on disk; `-r false` (the default) skips
them. Dependencies live in `pyproject.toml` + `uv.lock` (there is no
`requirements.txt`). Scrapers call `sdv.wbb.espn_wbb_*(..., raw=True)` — fix
ESPN parsing in `sportsdataverse-py`, not here.

`--catch-up` exists because ESPN's career stats trail last night's games at 6:30 AM ET
(2026-12-21: 1,473 players one game short of their box scores). It runs step 06 with
`--behind`, which reads the published box scores and fetches only those players, so run it
after wehoop-wbb-data's morning build. A run that changed a file starts one more data build
and publish. The log's `behind=` / `still_behind=` counts show whether ESPN had caught up
by then. It is not in the crontab yet.

## Outputs (committed to git, under `wbb/`)

- `wbb/schedules/{rds,csv,parquet}/wbb_schedule_{year}.{ext}`
- `wbb/json/final/{game_id}.json` — clean payload consumed by `wehoop-wbb-data`
- `wbb/json/raw/{game_id}.json` — raw ESPN response (forensics); `wbb/errors/` — failed games
- `wbb/{team_rosters,player_season_stats,team_stats,standings}/json/...` (season-keyed)
- `wbb/{game_rosters,officials}/json/{game_id}.json` (per-game)

## CI

- No daily workflow: the daily run is the sdv-data root crontab (`30 6 * 1-4,11-12 *` America/New_York -> `scripts/daily_wbb_scraper.sh`), in `/mnt/sdv_repos/wehoop-wbb-raw`.
  The repo is ~45 GB, too big for a GitHub-hosted runner, so backfills run there too:
  `bash scripts/daily_wbb_scraper.sh -s 2025 -e 2025 -r false`. The self-hosted runner and
  `daily_wbb_raw.yml` were retired 2026-12-10. `archive` tests run weekly from the same crontab.
- `.github/workflows/wehoop_wbb_data_trigger.yaml` — on push to `wbb/**`, fires
  `repository_dispatch` event-type `daily_wbb_data` at `sportsdataverse/wehoop-wbb-data`,
  passing the commit message as client-payload. One push/day = one downstream dispatch.
- `.github/workflows/scrape_health.yml` — the crontab run's exit 1 is seen by nobody, so
  this runs `scripts/check_scrape_log.sh` on each pushed `logs/*.log` and goes red on its
  `!!! SCRAPER FAILED` / `::error` lines (the 2026-12-03 schedules 403). It does not
  cover a run that never starts or never pushes.

## Gotchas

- Daily commit subject `"WBB Raw Updated (Start: $i End: $i)"` is load-bearing —
  the data repo regex-extracts the years from `Start:`/`End:`. Don't restyle it.
- `-raw` commits raw per-game JSON to git intentionally (the SDV pattern); the tree is large by design.
- **Never `argparse(type=bool)`.** bash passes the string `"false"` and
  `bool("false")` is `True`. Two scrapers carried it with `default=True`, so
  every daily run re-downloaded all ~129k game summaries from ESPN. Use
  `sportsdataverse.scrape.espn.cli.str2bool`; `tests/test_scripts_importable.py`
  has an AST check that fails the build if it comes back.
- **Never persist a provider error body.** ESPN answers failures with HTTP 200
  and an error payload (`{"code":3001,"detail":"timeout..."}` or a Spring-style
  `{"error","message","status",...}`), which is not an exception. 21 such files
  were committed and, because the raw tree is the checkpoint, stayed permanently
  empty. All writes go through `sportsdataverse.scrape.espn.persist.write_payload`,
  which refuses them and never truncates an existing good capture. A 2026-08-03
  sweep of all four ESPN raw archives with that predicate found 0 poisoned
  captures here and 52 across the three repos that lacked the guard.
- **A failed fetch fails its step.** The per-key workers in steps 03, 04 and 06 to 10 return `ok`, `skip`,
  `no_data` (HTTP 404, an answer), `refused` (an error body `write_payload` would not save) or
  `err <cause>`. Collect those strings and end `main()` with `return finish_step(step, outcomes)`,
  called through `sys.exit(main())`: it runs after the last season, so everything fetched is saved
  and committed, and one `err` or `refused` makes the step exit 1. Dropping `fut.result()` made a
  403 on every request look like a quiet day.
- Dependencies are `pyproject.toml` + `uv.lock` only. When adding an import,
  add the dependency in the same change — an import audit of `python/*.py` is
  what caught `pyreadr`/`pandas`/`numpy` going missing.
- **A season's schedule is checked against its standings.** Step 01 asks for every day
  between ESPN's first and last calendar date, because the calendar can leave game days out.
  Step 99 compares each team's finals with its standings record and exits 1 (with an
  `::error ::` line, so `scrape_health.yml` goes red) when more than 20 team games and 0.5%
  are missing. Everything is still written. 2002 and 2025 fail it
  until those seasons are re-scraped.
- WBB has no draft; any future annual dataset needs its own scraper + trigger.
- Never add AI co-author trailers to commits. Use Conventional Commits (`feat(scrape):`, `fix(scrape):`, `ci:`).
