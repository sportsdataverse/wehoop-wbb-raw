# **wehoop-wbb-raw** <a href='https://wehoop.sportsdataverse.org/'><img alt="wehoop hex logo" src='https://raw.githubusercontent.com/sportsdataverse/wehoop/main/logo.png' align="right" width="20%" min-width="100px"/></a>

**Raw ESPN women's college basketball data: one JSON file per game plus schedules, rosters, standings and season statistics, saved daily in season and built into tables by `wehoop-wbb-data`.**

<!-- badges: start -->

[![tests](https://img.shields.io/github/actions/workflow/status/sportsdataverse/wehoop-wbb-raw/tests.yml?branch=main&label=tests&logo=github&style=for-the-badge)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/tests.yml?query=branch%3Amain)
[![orphan scripts](https://img.shields.io/github/actions/workflow/status/sportsdataverse/wehoop-wbb-raw/orphan_scripts.yml?branch=main&label=orphan%20scripts&logo=github&style=for-the-badge)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/orphan_scripts.yml?query=branch%3Amain)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-blue.svg?style=for-the-badge)](https://github.com/sportsdataverse/wehoop-wbb-raw/blob/main/LICENSE)
[![Contributors](https://img.shields.io/github/contributors/sportsdataverse/wehoop-wbb-raw?style=for-the-badge)](https://github.com/sportsdataverse/wehoop-wbb-raw/graphs/contributors)
[![GitHub stars](https://img.shields.io/github/stars/sportsdataverse/wehoop-wbb-raw?logo=github&style=for-the-badge)](https://github.com/sportsdataverse/wehoop-wbb-raw)
[![X Follow](https://img.shields.io/twitter/follow/SportsDataverse?color=blue&label=%40SportsDataverse&logo=x&style=for-the-badge)](https://x.com/SportsDataverse)

<!-- badges: end -->

## **wehoop ESPN WBB workflow diagram**

This repository scrapes ESPN and stores what it returns, one JSON file per game.
[`wehoop-wbb-data`](https://github.com/sportsdataverse/wehoop-wbb-data) compiles those files into one table per season and publishes them as
GitHub releases on [`sportsdataverse-data`](https://github.com/sportsdataverse/sportsdataverse-data/releases).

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

## **What it produces**

The files are committed here. This repository publishes no releases. A season is the year it ends in: 2027 is 2026-27.
Schedules start in 2000-01; the other files start when ESPN's own coverage does.

| Folder or file | What it holds |
|---|---|
| `wbb/wbb_schedule_master.parquet` | Every season's schedule in one table: regular-season and postseason games only. 2002 and 2025 are missing some game days |
| `wbb/schedules/` | One schedule per season, as `parquet` and `rds` |
| `wbb/json/raw/` | Each game as ESPN returned it, one file per game id |
| `wbb/json/final/` | Each game after cleaning: play-by-play, box scores and game details. The build reads these |
| `wbb/game_rosters/` | Who was on each roster, by game |
| `wbb/team_rosters/` | Team rosters, by season. ESPN always sends the current roster, so each file is the roster on the day it was fetched |
| `wbb/player_core/` | One file per player: name, position, size, birth date |
| `wbb/player_season_stats/` | Season statistics by player |
| `wbb/team_stats/` | Season statistics by team |
| `wbb/standings/` | Standings, by season |
| `wbb/officials/` | The officials who worked each game |

## **Usage**

### **Use the data**

Most people want the finished tables, not these files. [`wehoop`](https://wehoop.sportsdataverse.org/) loads them in R, and
[`sportsdataverse`](https://py.sportsdataverse.org/) loads them in Python. To read one stored game yourself:

```python
import requests

base = "https://raw.githubusercontent.com/sportsdataverse/wehoop-wbb-raw/main"
game = requests.get(f"{base}/wbb/json/final/401940406.json").json()
```

Other game ids are in `wbb/wbb_schedule_master.parquet`.

### **Run the scrapers**

| Command | What it does |
|---|---|
| `bash scripts/daily_wbb_scraper.sh` | Scrapes every dataset for the current season, commits and **pushes** |
| `bash scripts/daily_wbb_scraper.sh -s 2027 -e 2027 -r false` | The same for a range of seasons, skipping files already saved |
| `bash scripts/daily_wbb_scraper.sh --print-season` | Prints the seasons it would scrape, and stops |
| `bash scripts/daily_wbb_scraper.sh --catch-up` | Fetches season statistics again for players ESPN hadn't updated at the morning run |

- **Reprocess or recreate:** `-r true`, the default, asks ESPN for every file again. `-r false` skips files already saved, so use it to resume a run that stopped. A game counts as saved once its file is in `wbb/json/final/`: if a run died while writing one, delete that file first, and if only the raw file is missing, delete the final one to fetch both.
- **Rosters:** ESPN ignores the season you ask for, so don't run a past season with `-r true` unless you mean to replace its saved rosters with today's.
- **Player statistics** take their player ids from the published player box score release, so a player new to it appears only after that release is rebuilt.
- **One dataset at a time:** each numbered script in `python/` except stage 99 takes the same `-s`, `-e` and `-r` options and doesn't commit. Stage 99 rebuilds the combined schedule and takes `-s` and `-e` only.
- **A push to `main` that changes `wbb/` starts the data build** through `wehoop_wbb_data_trigger.yaml`.

### **Run order**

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

Numbers are **per-repo-family**: the `espn_wbb_NN_*_creation.py`
stages in `wehoop-wbb-data` have their own build-order numbering and do NOT correspond to these.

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

## **Repository layout**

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

## **Reports & explainers**

<!-- BEGIN GENERATED: reports -->

| Report | What it is | Last updated |
|---|---|---|
| _none yet_ | — | — |

<!-- END GENERATED: reports -->

## **Automation & status**

<!-- BEGIN GENERATED: status -->

| workflow | schedule | last run |
|---|---|---|
| [![orphan_scripts.yml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/orphan_scripts.yml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/orphan_scripts.yml) | on push / PR / dispatch | 2026-08-24 |
| [![tests.yml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/tests.yml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/tests.yml) | on push / PR / dispatch | 2026-08-24 |
| [![wehoop_wbb_data_trigger.yaml](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/wehoop_wbb_data_trigger.yaml/badge.svg)](https://github.com/sportsdataverse/wehoop-wbb-raw/actions/workflows/wehoop_wbb_data_trigger.yaml) | on push / dispatch | 2026-08-24 |

<!-- END GENERATED: status -->

## **Consumers**

The packages that read what this repo produces:

- **R:** [wehoop](https://wehoop.sportsdataverse.org): docs at <https://wehoop.sportsdataverse.org>
- **Python:** [`sportsdataverse.wbb`](https://github.com/sportsdataverse/sportsdataverse-py): docs at <https://py.sportsdataverse.org>

Related repositories:

- [wehoop-wbb-data repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wbb-data)
- [wehoop-wnba-raw repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wnba-raw)
- [wehoop-wnba-data repository (source: ESPN)](https://github.com/sportsdataverse/wehoop-wnba-data)
- [wehoop-wnba-stats-raw repository (source: WNBA Stats)](https://github.com/sportsdataverse/wehoop-wnba-stats-raw)
- [wehoop-wnba-stats-data repository (source: WNBA Stats)](https://github.com/sportsdataverse/wehoop-wnba-stats-data)
- [ncaa-wbb-hoops-raw repository (source: stats.ncaa.org)](https://github.com/sportsdataverse/ncaa-wbb-hoops-raw)
- [ncaa-wbb-hoops-data repository (source: stats.ncaa.org)](https://github.com/sportsdataverse/ncaa-wbb-hoops-data)

## **Stage inventory**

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

## **Maintainer setup**

- **Python 3 with [uv](https://docs.astral.sh/uv/).** These are the checks `tests.yml` runs:

  ```sh
  uv sync --frozen --dev
  uv run pytest -q -m "not archive"
  uv run ruff check python tests
  ```

- **Secrets (names only):** `SDV_GH_TOKEN` lets the trigger workflow start the build in [`wehoop-wbb-data`](https://github.com/sportsdataverse/wehoop-wbb-data).
- Contributions are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) has the commit and pull request rules; run the checks above instead of its R package steps.

## **The SportsDataverse**

`wehoop-wbb-raw` is part of the [SportsDataverse](https://sportsdataverse.org/), a set of
open-source packages for sports data. It stores the raw ESPN data behind the women's college basketball tables that `wehoop` and the Python package load.

| Package | Sport / Scope |
|---|---|
| [**cfbfastR**](https://cfbfastR.sportsdataverse.org/) | College football |
| [**hoopR**](https://hoopR.sportsdataverse.org/) | Men's basketball (NBA and NCAA) |
| [**wehoop**](https://wehoop.sportsdataverse.org/) | Women's basketball (WNBA and NCAA) |
| [**fastRhockey**](https://fastRhockey.sportsdataverse.org/) | Hockey (NHL and PWHL) |
| [**baseballr**](https://billpetti.github.io/baseballr/) | Baseball (MLB, MiLB, NCAA) |
| [**softballR**](https://github.com/sportsdataverse/softballR) | College softball |
| [**oddsapiR**](https://oddsapiR.sportsdataverse.org/) | Sports betting odds |
| [**recruitR**](https://recruitR.sportsdataverse.org/) | College football recruiting |
| [**usfootballR**](https://usfootballR.sportsdataverse.org/) | US soccer |
| [**cfbseedR**](https://cfbseedR.sportsdataverse.org/) · [**cfb4th**](https://cfb4th.sportsdataverse.org/) | CFB playoff simulation · fourth-down decisions |
| [**cfbplotR**](https://cfbplotR.sportsdataverse.org/) · [**sdvplotR**](https://sdvplotR.sportsdataverse.org/) · [**sportyR**](https://sportyR.sportsdataverse.org/) | Logos, colors, tables · playing surfaces |
| [**sportsdataverse-R**](https://r.sportsdataverse.org/) | Umbrella R metapackage |
| [**sportsdataverse-py**](https://py.sportsdataverse.org/) · [**sportsdataverse.js**](https://js.sportsdataverse.org/) | Python and Node.js |

See the full ecosystem at [sportsdataverse.org](https://sportsdataverse.org/).

## **Follow [wehoop](https://x.com/wehoop) and the [SportsDataverse](https://x.com/SportsDataverse) on X and star this repo**

[![X Follow](https://img.shields.io/twitter/follow/wehoop?color=blue&label=%40wehoop&logo=x&style=for-the-badge)](https://x.com/wehoop)
[![X Follow](https://img.shields.io/twitter/follow/SportsDataverse?color=blue&label=%40SportsDataverse&logo=x&style=for-the-badge)](https://x.com/SportsDataverse)

[![GitHub stars](https://img.shields.io/github/stars/sportsdataverse/wehoop-wbb-raw.svg?color=eee&logo=github&style=for-the-badge&label=Star%20wehoop--wbb--raw&maxAge=2592000)](https://github.com/sportsdataverse/wehoop-wbb-raw)

## **Our Authors**

- [Saiem Gilani](https://x.com/saiemgilani)
  <a href="https://x.com/saiemgilani" target="blank"><img src="https://img.shields.io/twitter/follow/saiemgilani?color=blue&label=%40saiemgilani&logo=x&style=for-the-badge" alt="@saiemgilani" /></a>
  <a href="https://github.com/saiemgilani" target="blank"><img src="https://img.shields.io/github/followers/saiemgilani?color=eee&logo=Github&style=for-the-badge" alt="@saiemgilani" /></a>

- [Geoffery Hutchinson](https://x.com/hutchngo)
  <a href="https://x.com/hutchngo" target="blank"><img src="https://img.shields.io/twitter/follow/hutchngo?color=blue&label=%40hutchngo&logo=x&style=for-the-badge" alt="@hutchngo" /></a>
  <a href="https://github.com/hutchngo" target="blank"><img src="https://img.shields.io/github/followers/hutchngo?color=eee&logo=Github&style=for-the-badge" alt="@hutchngo" /></a>

## **Code of Conduct**

This project has a [Code of Conduct](CODE_OF_CONDUCT.md). By contributing, you agree to follow it.

## **Citations**

To cite this data in publications, please use:

```bibtex
@misc{wehoop_wbb_raw,
  author = {Gilani, Saiem and Hutchinson, Geoffery},
  title = {wehoop-wbb-raw: raw ESPN women's college basketball data for the SportsDataverse},
  url = {https://github.com/sportsdataverse/wehoop-wbb-raw},
  year = {2023}
}
```

## **License**

The data in this repository and its releases is licensed under the [Creative Commons Attribution 4.0 International license (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/); see [LICENSE](LICENSE). You may share and adapt SportsDataverse's part of it for any purpose, including commercially, as long as you give credit. Suggested credit: "Data: SportsDataverse (sportsdataverse.org), CC BY 4.0."

The license covers SportsDataverse's rights in the data: how it was collected, cleaned, joined and modeled. It doesn't grant rights a source holds itself, such as league or team names and logos or a provider's own terms, and it doesn't cover betting lines or odds that appear in the data.

How this applies to private research, commercial use and upstream providers' terms: see [DATA-USE.md](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md).
