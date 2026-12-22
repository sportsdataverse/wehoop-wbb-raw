"""The date sweep, and the check of a season's schedule against its standings."""

from __future__ import annotations

import json
from pathlib import Path

import espn_wbb_01_schedules_scrape as scrape
import espn_wbb_99_schedule_master_creation as master
import pandas as pd
import polars as pl
import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "schedule_completeness"


def _schedule(season: int) -> pl.DataFrame:
    return pl.read_parquet(FIXTURES / f"wbb_schedule_{season}.parquet")


def _games(season: int) -> dict[int, int]:
    return master.standings_games(
        json.loads((FIXTURES / f"standings_{season}.json").read_text(encoding="utf-8"))
    )


def _eastern_days(season: int) -> list[str]:
    start = pl.col("date").str.to_datetime("%Y-%m-%dT%H:%MZ", time_zone="UTC")
    day = start.dt.convert_time_zone("America/New_York").dt.strftime("%Y-%m-%d")
    return _schedule(season).select(day=day)["day"].unique().sort().to_list()


def test_the_sweep_asks_for_the_days_the_2025_file_lacks():
    listed = _eastern_days(2025)
    swept = scrape.sweep_dates(pd.Series(listed))
    assert len(swept) - len(listed) == 38
    assert {f"202503{d}" for d in range(11, 19)} <= set(swept)
    assert (swept[0], swept[-1]) == ("20241104", "20250406")
    assert len(swept) == len(set(swept))


def test_download_schedule_keeps_games_on_days_the_calendar_leaves_out(tmp_path, monkeypatch):
    rows = _schedule(2026).head(3).to_pandas()
    by_day = {"20251103": rows[:1], "20251104": rows[1:2], "20251106": rows[2:]}
    asked = []

    def schedule(dates, **_):
        asked.append(dates)
        return by_day.get(dates, rows[:0].astype(object)).assign(season_type=2)

    calendar = pd.DataFrame({"dateURL": ["20251103", "20251106"]})
    monkeypatch.setattr(scrape.sdv.wbb, "espn_wbb_calendar", lambda *a, **k: calendar)
    monkeypatch.setattr(scrape.sdv.wbb, "espn_wbb_schedule", schedule)
    scrape.download_schedule(2026, str(tmp_path))
    out = pl.read_parquet(tmp_path / "parquet" / "wbb_schedule_2026.parquet")
    assert asked == ["20251103", "20251104", "20251105", "20251106"]
    assert out["game_id"].to_list() == rows["game_id"].astype(int).to_list()
    assert out["status_type_completed"].dtype == pl.Boolean


def test_the_2025_schedule_is_reported_incomplete():
    short = master.missing_team_games(_schedule(2025), _games(2025))
    assert (sum(short.values()), len(short)) == (634, 252)
    reason = master.schedule_shortfall(_schedule(2025), _games(2025))
    assert reason.startswith("634 of 11555 team games")


def test_a_complete_season_passes():
    assert len(_games(2026)) == 363
    assert master.missing_team_games(_schedule(2026), _games(2026)) == {}
    assert master.schedule_shortfall(_schedule(2026), _games(2026)) is None


def test_a_season_with_no_games_says_so_and_keeps_its_file(tmp_path, monkeypatch):
    calendar = pd.DataFrame({"dateURL": ["20251103", "20251104"]})
    monkeypatch.setattr(scrape.sdv.wbb, "espn_wbb_calendar", lambda *a, **k: calendar)
    monkeypatch.setattr(scrape.sdv.wbb, "espn_wbb_schedule", lambda **_: pd.DataFrame())
    with pytest.raises(ValueError, match="no games for season 2026"):
        scrape.download_schedule(2026, str(tmp_path))
    assert list(tmp_path.iterdir()) == []


@pytest.fixture
def master_step(tmp_path, monkeypatch):
    """Run step 99 on one season's real schedule and the given standings text."""

    def run(season: int, standings_text: str | None) -> int:
        seasons, standings = tmp_path / "parquet", tmp_path / "standings"
        seasons.mkdir()
        standings.mkdir()
        _schedule(season).write_parquet(seasons / f"wbb_schedule_{season}.parquet")
        if standings_text is not None:
            (standings / f"{season}.json").write_text(standings_text, encoding="utf-8")
        monkeypatch.setattr(master, "SEASON_DIR", seasons)
        monkeypatch.setattr(master, "STANDINGS_DIR", standings)
        monkeypatch.setattr(master, "MASTER_PATH", tmp_path / "master.parquet")
        monkeypatch.setattr(master, "COVERAGE_PATH", tmp_path / "coverage.parquet")
        monkeypatch.setattr(master, "add_capture_columns", lambda frame, **_: frame)
        monkeypatch.setattr(master, "build_master", lambda frames: pl.concat(frames))
        monkeypatch.setattr(master, "build_coverage", lambda frame: frame.select(pl.len()))
        return master.main(["-s", str(season), "-e", str(season)])

    return run


@pytest.mark.parametrize(
    ("season", "standings_text", "code", "marker"),
    [
        (2025, "real", 1, "::error ::"),
        (2026, "real", 0, None),
        (2026, None, 0, "::warning ::"),
        (2026, "{}", 0, "::warning ::"),
        (2026, '{"children": [', 1, "::error ::"),
    ],
    ids=["incomplete", "complete", "no-standings", "no-records", "truncated-standings"],
)
def test_the_master_step_reports_the_schedule_and_always_writes(
    season, standings_text, code, marker, master_step, tmp_path, capsys
):
    if standings_text == "real":
        standings_text = (FIXTURES / f"standings_{season}.json").read_text(encoding="utf-8")
    assert master_step(season, standings_text) == code
    assert (tmp_path / "master.parquet").exists()
    assert (tmp_path / "coverage.parquet").exists()
    # scrape_health.yml looks for ::error at the start of a line.
    lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("::")]
    assert [x.startswith(marker) for x in lines] == ([True] if marker else [])
