"""Tests for receiver metadata helpers."""

from fmdx_statistics.receivers import (
    clean_city_name,
    clean_city_names,
    normalize_url,
    parse_coordinates,
)


def test_parse_coordinates_accepts_numeric_strings():
    lat, lng = parse_coordinates({"coords": ["52.1", "4.3"]})
    assert lat == 52.1
    assert lng == 4.3


def test_parse_coordinates_rejects_invalid_payloads():
    assert parse_coordinates({}) == (None, None)
    assert parse_coordinates({"coords": ["x", "4.3"]}) == (None, None)


def test_normalize_url_lowercases_and_trims_trailing_slash():
    assert normalize_url(" HTTPS://Example.COM/path/ ") == "https://example.com/path"
    assert normalize_url("") is None


def test_clean_city_name_strips_administrative_prefixes():
    assert clean_city_name("Gemeente Zwolle") == "Zwolle"
    assert clean_city_name("Dimos Ilida (Dimos Ilidas)") == "Ilida"
    assert clean_city_name("Okres Spisska Nova Ves") == "Spisska Nova Ves"
    assert clean_city_name("Township of Egelston") == "Egelston"
    assert clean_city_name("City of Yonkers") == "Yonkers"


def test_clean_city_name_keeps_real_names_and_suffixes():
    assert clean_city_name("Skanderborg") == "Skanderborg"
    assert clean_city_name("Johnson City") == "Johnson City"
    assert clean_city_name("Kirovskiy Rayon") == "Kirovskiy Rayon"
    assert clean_city_name("") is None
    assert clean_city_name(None) is None


def test_clean_city_names_updates_items_in_place():
    items = [{"city": "Gemeente Veendam"}, {"name": "no city"}]
    clean_city_names(items)
    assert items == [{"city": "Veendam"}, {"name": "no city"}]
