"""Tests for receiver statistics aggregation."""

from fmdx_statistics.stats import aggregate_stats, available_country_counts

_DATASET = [
    {"name": "A", "url": "https://a.test", "coords": [56.05, 10.02], "country": "dk", "status": 1},
    {"name": "B", "url": "https://b.test", "coords": [52.5, 6.1], "country": "nl", "status": 2},
    {"name": "C", "url": "https://c.test", "coords": [52.2, 5.1], "country": "nl", "status": 0},
]


def test_country_comes_from_upstream_country_field():
    assert available_country_counts(_DATASET) == {"DK": 1, "NL": 2}


def test_country_scope_filters_on_upstream_country():
    stats = aggregate_stats(_DATASET, scope="nl")
    assert stats["summary"]["total"] == 2
    assert stats["summary"]["status"] == {"locked": 1, "unreachable": 1}
    assert "subdivisions" not in stats
