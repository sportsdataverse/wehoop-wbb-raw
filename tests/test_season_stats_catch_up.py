"""The season-stats catch-up (``espn_wbb_06 --behind``) on real captures.

ESPN's career stats trail last night's games at the morning run. Fixtures and
their provenance: ``tests/fixtures/season_stats_catch_up/README.md``.
"""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests" / "fixtures" / "season_stats_catch_up"
SCRIPT = REPO / "python" / "espn_wbb_06_player_season_stats_scrape.py"
CURRENT, REFRESHED, BEHIND = 5106148, 5109368, 5174965


@pytest.fixture()
def scraper(tmp_path, monkeypatch):
    """The scraper module, run from an empty tree holding the morning's captures."""
    monkeypatch.chdir(tmp_path)  # it opens its log file in the working directory
    spec = importlib.util.spec_from_file_location("wbb_stats_scrape", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    box = (FIXTURES / "player_box_2027.parquet").read_bytes()
    monkeypatch.setattr(
        module, "download", lambda url: SimpleNamespace(status_code=200, content=box)
    )
    season_dir = tmp_path / module.PATH_TO_OUTPUT / "2027"
    season_dir.mkdir(parents=True)
    shutil.copy(FIXTURES / "2026-12-21" / f"{CURRENT}.json", season_dir)
    shutil.copy(FIXTURES / "2026-12-20" / f"{REFRESHED}.json", season_dir)
    shutil.copy(FIXTURES / "2026-12-21" / f"{BEHIND}.json", season_dir)
    module.season_dir = season_dir
    return module


def _serve(module, monkeypatch):
    """Answer ESPN calls with the 12-21 captures; returns the ids asked for."""
    asked = []

    def fake(athlete_id, season, **kwargs):
        asked.append(athlete_id)
        return module.json.loads(
            (FIXTURES / "2026-12-21" / f"{athlete_id}.json").read_text(encoding="utf-8")
        )

    monkeypatch.setattr(module, "espn_wbb_player_stats_v3", fake)
    return asked


def test_games_played_is_read_for_the_asked_season(scraper):
    path = scraper.season_dir / f"{CURRENT}.json"
    assert scraper.captured_games_played(path, 2027) == 2
    assert scraper.captured_games_played(path, 2025) == 35
    assert scraper.captured_games_played(path, 2026) == 0  # no 2025-26 season in the payload
    assert scraper.captured_games_played(scraper.season_dir / "1.json", 2027) == 0


def test_only_the_athletes_behind_are_fetched(scraper, monkeypatch, capsys):
    asked = _serve(scraper, monkeypatch)
    untouched = (scraper.season_dir / f"{CURRENT}.json").read_bytes()
    scraper.catch_up_season(2027, cores=2)
    assert sorted(asked) == [REFRESHED, BEHIND]
    assert scraper.captured_games_played(scraper.season_dir / f"{REFRESHED}.json", 2027) == 2
    assert (scraper.season_dir / f"{CURRENT}.json").read_bytes() == untouched
    # ESPN had still not added BEHIND's 12-20 game, and the run says so.
    assert "athletes=3 behind=2 still_behind=1" in capsys.readouterr().out


def test_an_athlete_without_a_capture_is_behind(scraper, monkeypatch):
    (scraper.season_dir / f"{CURRENT}.json").unlink()
    asked = _serve(scraper, monkeypatch)
    scraper.catch_up_season(2027, cores=1)
    assert CURRENT in asked


def test_unreadable_box_scores_stop_the_run(scraper, monkeypatch):
    """Otherwise a failed read looks like a day with nothing to catch up on."""
    monkeypatch.setattr(
        scraper, "download", lambda url: SimpleNamespace(status_code=503, content=b"")
    )
    with pytest.raises(RuntimeError, match="503"):
        scraper.catch_up_season(2027, cores=1)


def test_the_flag_reaches_the_catch_up(scraper, monkeypatch):
    """`--behind` runs the catch-up and never the full refetch."""
    seen = []
    monkeypatch.setattr(scraper, "catch_up_season", lambda season, cores: seen.append(season) or [])
    monkeypatch.setattr(scraper, "scrape_season", lambda *a: pytest.fail("full refetch ran"))
    monkeypatch.setattr(sys, "argv", ["scrape", "-s", "2027", "--behind"])
    scraper.main(scraper.parse_args())
    assert seen == [2027]
