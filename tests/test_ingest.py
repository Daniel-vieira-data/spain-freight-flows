import urllib.error

import pytest

from pipeline import http
from pipeline.http import FetchError, fetch_text
from pipeline.ingest import ingest_source, parse_years, years_to_fetch
from pipeline.sources import SOURCES, province_codes

HEADER = "geo,TIME_PERIOD,OBS_VALUE,OBS_FLAG\n"
SOURCE = SOURCES[0]


def test_first_run_asks_for_every_year():
    assert years_to_fetch(2020, 2023, existing=set()) == [2020, 2021, 2022, 2023]


def test_later_runs_ask_for_gaps_and_recent_years_only():
    assert years_to_fetch(2019, 2023, existing={2019, 2021, 2022, 2023}) == [2020, 2022, 2023]


def test_unexpected_columns_are_rejected():
    with pytest.raises(FetchError, match="Unexpected columns"):
        parse_years("<html>maintenance</html>", "some-url")


def test_running_twice_leaves_the_same_files(tmp_path):
    calls = []

    def fake_fetch(url):
        calls.append(url)
        year = "2010" if "lastNObservations" in url else url.split("startPeriod=")[1][:4]
        return f"{HEADER}ES425,{year},100,\n"

    assert ingest_source(SOURCE, tmp_path, ["ES425"], fake_fetch) == 3
    first = {path.name: path.read_text() for path in (tmp_path / SOURCE.name).iterdir()}
    assert ingest_source(SOURCE, tmp_path, ["ES425"], fake_fetch) == 2
    assert {path.name: path.read_text() for path in (tmp_path / SOURCE.name).iterdir()} == first
    assert sorted(first) == ["2008.csv", "2009.csv", "2010.csv"]


def test_a_wrong_year_is_not_written(tmp_path):
    with pytest.raises(FetchError, match="Expected only 2008"):
        ingest_source(SOURCE, tmp_path, ["ES425"], lambda url: f"{HEADER}ES425,2010,100,\n")
    assert not list(tmp_path.rglob("*.csv"))


def http_error(code):
    return urllib.error.HTTPError("url", code, "error", {}, None)


@pytest.mark.parametrize(("code", "expected_calls"), [(503, 3), (404, 1)])
def test_only_temporary_errors_are_retried(monkeypatch, code, expected_calls):
    calls = []

    def fail(*args, **kwargs):
        calls.append(1)
        raise http_error(code)

    monkeypatch.setattr(http.urllib.request, "urlopen", fail)
    monkeypatch.setattr(http.time, "sleep", lambda seconds: None)
    with pytest.raises(FetchError):
        fetch_text("https://example.org", attempts=3)
    assert len(calls) == expected_calls


def test_the_seed_lists_every_area_once():
    codes = province_codes()
    assert len(codes) == len(set(codes)) == 59
