# wehoop-wbb-raw

## wehoop ESPN WBB workflow diagram

```mermaid
  graph LR;
    A[wehoop-wbb-raw]-->B[wehoop-wbb-data];
    B[wehoop-wbb-data]-->C1[espn_womens_college_basketball_schedules];
    B[wehoop-wbb-data]-->C2[espn_womens_college_basketball_pbp];
    B[wehoop-wbb-data]-->C3[espn_womens_college_basketball_team_boxscores];
    B[wehoop-wbb-data]-->C4[espn_womens_college_basketball_player_boxscores];
    B[wehoop-wbb-data]-->C5[espn_womens_college_basketball_rosters];
    B[wehoop-wbb-data]-->C6[espn_womens_college_basketball_game_rosters];
    B[wehoop-wbb-data]-->C7[espn_womens_college_basketball_player_core];
    B[wehoop-wbb-data]-->C8[espn_womens_college_basketball_player_season_stats];
    B[wehoop-wbb-data]-->C9[espn_womens_college_basketball_team_season_stats];
    B[wehoop-wbb-data]-->C10[espn_womens_college_basketball_standings];
    B[wehoop-wbb-data]-->C11[espn_womens_college_basketball_officials];
    B[wehoop-wbb-data]-->C12[espn_womens_college_basketball_shots];
    B[wehoop-wbb-data]-->C13[wbb_crosswalk];
```

```mermaid
flowchart TB;
    subgraph A[wehoop-wbb-raw];
        direction TB;
        A0[scripts/daily_wbb_scraper.sh]-->A1[python/espn_wbb_00_all_scrape.py];
        A1[python/espn_wbb_00_all_scrape.py]-->A2[python/espn_wbb_01_schedules_scrape.py];
        A2[python/espn_wbb_01_schedules_scrape.py]-->A3[python/espn_wbb_02_pbp_scrape.py];
        A3[python/espn_wbb_02_pbp_scrape.py]-->A4[python/espn_wbb_03_standings_scrape.py];
        A4[python/espn_wbb_03_standings_scrape.py]-->A5[python/espn_wbb_04_game_rosters_scrape.py];
        A5[python/espn_wbb_04_game_rosters_scrape.py]-->A6[python/espn_wbb_06_player_season_stats_scrape.py];
        A6[python/espn_wbb_06_player_season_stats_scrape.py]-->A7[python/espn_wbb_07_team_season_stats_scrape.py];
        A7[python/espn_wbb_07_team_season_stats_scrape.py]-->A8[python/espn_wbb_08_team_rosters_scrape.py];
        A8[python/espn_wbb_08_team_rosters_scrape.py]-->A9[python/espn_wbb_09_player_core_scrape.py];
        A9[python/espn_wbb_09_player_core_scrape.py]-->A10[python/espn_wbb_10_officials_scrape.py];
        A10[python/espn_wbb_10_officials_scrape.py]-->A11[python/espn_wbb_99_schedule_master_creation.py];
    end;

    subgraph B[wehoop-wbb-data];
        direction TB;
        B0[scripts/daily_wbb_data_processor.sh]-->B1[python/espn_wbb_01_pbp_creation.py];
        B1[python/espn_wbb_01_pbp_creation.py]-->B2[python/espn_wbb_02_team_box_creation.py];
        B2[python/espn_wbb_02_team_box_creation.py]-->B3[python/espn_wbb_03_player_box_creation.py];
        B3[python/espn_wbb_03_player_box_creation.py]-->B4[python/espn_wbb_04_player_core_creation.py];
        B4[python/espn_wbb_04_player_core_creation.py]-->B5[python/espn_wbb_05_schedules_creation.py];
        B5[python/espn_wbb_05_schedules_creation.py]-->B6[python/espn_wbb_06_shots_creation.py];
        B6[python/espn_wbb_06_shots_creation.py]-->B7[python/espn_wbb_07_rosters_creation.py];
        B7[python/espn_wbb_07_rosters_creation.py]-->B8[python/espn_wbb_08_player_season_stats_creation.py];
        B8[python/espn_wbb_08_player_season_stats_creation.py]-->B9[python/espn_wbb_09_team_season_stats_creation.py];
        B9[python/espn_wbb_09_team_season_stats_creation.py]-->B10[python/espn_wbb_10_standings_creation.py];
        B10[python/espn_wbb_10_standings_creation.py]-->B11[python/espn_wbb_11_game_rosters_creation.py];
        B11[python/espn_wbb_11_game_rosters_creation.py]-->B12[python/espn_wbb_12_officials_creation.py];
        B12[python/espn_wbb_12_officials_creation.py]-->B13[python/espn_wbb_13_team_crosswalk_creation.py];
        B13[python/espn_wbb_13_team_crosswalk_creation.py]-->B14[python/espn_wbb_14_schedule_crosswalk_creation.py];
        B14[python/espn_wbb_14_schedule_crosswalk_creation.py]-->B15[python/espn_wbb_15_player_crosswalk_creation.py];
        B15[python/espn_wbb_15_player_crosswalk_creation.py]-->B16[python/espn_wbb_99_schedule_master_creation.py];
    end;

    subgraph C[sportsdataverse-data Releases];
        direction TB;
        C1[espn_womens_college_basketball_schedules];
        C2[espn_womens_college_basketball_pbp];
        C3[espn_womens_college_basketball_team_boxscores];
        C4[espn_womens_college_basketball_player_boxscores];
        C5[espn_womens_college_basketball_rosters];
        C6[espn_womens_college_basketball_game_rosters];
        C7[espn_womens_college_basketball_player_core];
        C8[espn_womens_college_basketball_player_season_stats];
        C9[espn_womens_college_basketball_team_season_stats];
        C10[espn_womens_college_basketball_standings];
        C11[espn_womens_college_basketball_officials];
        C12[espn_womens_college_basketball_shots];
        C13[wbb_crosswalk];
    end;

    A-->B;
    B-->C;
```

`scripts/daily_wbb_scraper.sh` and `scripts/daily_wbb_data_processor.sh` are the
daily drivers (the `00` role); stage numbers are intended build order, not run order.
On the raw side `05` (draft) is WNBA-only and intentionally vacant;
`espn_wbb_00_all_scrape.py` sweeps every stage in one call.

[wehoop-wbb-raw repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wbb-raw)

[wehoop-wbb-data repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wbb-data)

[wehoop-wnba-raw repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wnba-raw)

[wehoop-wnba-data repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wnba-data)

[wehoop-wnba-stats-raw repository (source: WNBA Stats)](https://github.com/sportsdataverse/wehoop-wnba-stats-raw)

[wehoop-wnba-stats-data repository (source: WNBA Stats)](https://github.com/sportsdataverse/wehoop-wnba-stats-data)

[ncaa-wbb-hoops-raw repository (source: stats.ncaa.org)](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw)

[ncaa-wbb-hoops-data repository (source: stats.ncaa.org)](https://github.com/sportsdataverse/ncaa-wbb-hoops-data)

## Pipeline

Script numbers are the **ecosystem-wide dataset identity**, not a strict
execution sequence: `NN` means the same dataset in every ESPN `-raw` repo
(nba / mbb / wnba / wbb) — 01 schedules, 02 pbp, 03 standings, 04 game_rosters,
05 draft, 06 player_stats, 07 team_stats, 08 team_rosters, 09 player_core,
10+ league extras, 99 master. `05` is an intentional hole here (no WBB draft);
holes are preserved rather than compacted so a number never means two things.
Execution order lives in `python/espn_wbb_00_all_scrape.py` and
`scripts/daily_wbb_scraper.sh` — the real dependencies are `01` before `02`
(the schedule enumerates games) and `99` last (it unions the per-season files);
the middle stages are independent, so the driver does not run strictly
ascending (the nba/mbb/wnba drivers don't either).

Numbers are **per-repo-family**: `wehoop-wbb-data`'s `espn_wbb_NN_*_creation.R`
stages have their own build-order numbering and do NOT correspond to these.

This repo publishes **no release tags**; it is the archive.
Release tags are published by
[`wehoop-wbb-data`](https://github.com/sportsdataverse/wehoop-wbb-data).

| # | Script | Raw tree written | Feeds the `-data` dataset |
|---:|---|---|---|
| 01 | `python/espn_wbb_01_schedules_scrape.py` | `wbb/schedules/{parquet,rds}/` | `schedules` |
| 02 | `python/espn_wbb_02_pbp_scrape.py` | `wbb/json/{raw,final}/` | `pbp`, `team_box`, `player_box`, `shots` |
| 03 | `python/espn_wbb_08_team_rosters_scrape.py` | `wbb/team_rosters/json/` | `rosters` |
| 04 | `python/espn_wbb_09_player_core_scrape.py` | `wbb/player_core/json/` | `player_core` |
| 05 | `python/espn_wbb_06_player_season_stats_scrape.py` | `wbb/player_season_stats/json/` | `player_season_stats` |
| 06 | `python/espn_wbb_07_team_season_stats_scrape.py` | `wbb/team_stats/json/` | `team_season_stats` |
| 07 | `python/espn_wbb_03_standings_scrape.py` | `wbb/standings/json/` | `standings` |
| 08 | `python/espn_wbb_04_game_rosters_scrape.py` | `wbb/game_rosters/json/` | `game_rosters` |
| 09 | `python/espn_wbb_10_officials_scrape.py` | `wbb/officials/json/` | `officials` |

Run everything for a season:

```sh
bash scripts/daily_wbb_scraper.sh -s 2026 -e 2026
```

`-r` defaults to **false**: payloads already on disk are skipped, because the
raw tree is the scrape checkpoint.

## Women's Basketball Data Releases

[ESPN Women's College Basketball Schedules](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_womens_college_basketball_schedules)

[ESPN Women's College Basketball PBP](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_womens_college_basketball_pbp)

[ESPN Women's College Basketball Team Boxscores](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_womens_college_basketball_team_boxscores)

[ESPN Women's College Basketball Player Boxscores](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_womens_college_basketball_player_boxscores)

[ESPN WNBA Schedules](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_schedules)

[ESPN WNBA PBP](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_pbp)

[ESPN WNBA Team Boxscores](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_team_boxscores)

[ESPN WNBA Player Boxscores](https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores)


## Repository layout

<!-- BEGIN GENERATED: layout -->

```
wehoop-wbb-raw/
├── logs/   # per-run logs (gitignored where large)
├── ops/   # cron definitions and runbooks
│   └── oneoff/
├── python/   # Python pipeline stages, numbered in build order
│   ├── wbb_raw_scrape/
│   ├── wehoop_wbb_raw_scrape.egg-info/
│   ├── espn_wbb_00_all_scrape.py
│   ├── espn_wbb_01_schedules_scrape.py
│   ├── espn_wbb_02_pbp_scrape.py
│   ├── espn_wbb_03_standings_scrape.py
│   ├── espn_wbb_04_game_rosters_scrape.py
│   ├── espn_wbb_06_player_season_stats_scrape.py
│   ├── espn_wbb_07_team_season_stats_scrape.py
│   ├── espn_wbb_08_team_rosters_scrape.py
│   ├── espn_wbb_09_player_core_scrape.py
│   ├── espn_wbb_10_officials_scrape.py
│   └── espn_wbb_99_schedule_master_creation.py
├── scripts/   # bash drivers (the daily/weekly entry points)
│   ├── _venv.sh
│   └── daily_wbb_scraper.sh
├── tests/   # test suite
│   ├── test_cli_contract.py
│   ├── test_payload_schemas.py
│   ├── test_persist_guard.py
│   ├── test_schedule_master.py
│   └── test_scripts_importable.py
└── wbb/
    ├── game_rosters/
    ├── json/
    ├── officials/
    ├── player_core/
    ├── player_season_stats/
    ├── schedules/
    ├── standings/
    ├── team_rosters/
    └── team_stats/
```

<!-- END GENERATED: layout -->

## Reports & explainers

<!-- BEGIN GENERATED: reports -->

| Report | What it is | Last updated |
|---|---|---|
| _none yet_ | — | — |

<!-- END GENERATED: reports -->

## Automation & status

<!-- BEGIN GENERATED: status -->

| workflow | schedule | last run |
|---|---|---|
| [![orphan_scripts.yml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/orphan_scripts.yml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/orphan_scripts.yml) | on push / PR / dispatch | 2026-08-24 |
| [![tests.yml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/tests.yml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/tests.yml) | on push / PR / dispatch | 2026-08-24 |
| [![wehoop_wbb_data_trigger.yaml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/wehoop_wbb_data_trigger.yaml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/wehoop_wbb_data_trigger.yaml) | on push / dispatch | 2026-08-24 |

<!-- END GENERATED: status -->

## Consumers

The packages that read what this repo produces:

- **R:** [wehoop](https://wehoop.sportsdataverse.org) — docs at <https://wehoop.sportsdataverse.org>
- **Python:** [`sportsdataverse.wbb`](https://github.com/sportsdataverse/sportsdataverse-py) — docs at <https://py.sportsdataverse.org>

## Stage inventory

Every numbered pipeline stage in `python/` (auto-listed; run subsets with the `scripts/*.sh` drivers by number or name):

- `python/espn_wbb_00_all_scrape.py`
- `python/espn_wbb_01_schedules_scrape.py`
- `python/espn_wbb_02_pbp_scrape.py`
- `python/espn_wbb_03_standings_scrape.py`
- `python/espn_wbb_04_game_rosters_scrape.py`
- `python/espn_wbb_06_player_season_stats_scrape.py`
- `python/espn_wbb_07_team_season_stats_scrape.py`
- `python/espn_wbb_08_team_rosters_scrape.py`
- `python/espn_wbb_09_player_core_scrape.py`
- `python/espn_wbb_10_officials_scrape.py`
- `python/espn_wbb_99_schedule_master_creation.py`

## License

The data in this repository and its releases is licensed under the [Creative Commons Attribution 4.0 International license (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); see [LICENSE](LICENSE). You may share and adapt SportsDataverse's part of it for any purpose, including commercially, as long as you give credit. Suggested credit: "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0."

The license covers SportsDataverse's rights in the data: how it was collected, cleaned, joined and modeled. It doesn't grant rights a source holds itself, such as league or team names and logos or a provider's own terms, and it doesn't cover betting lines or odds that appear in the data.

How this applies to private research, commercial use and upstream providers' terms: see [DATA-USE.md](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md).
