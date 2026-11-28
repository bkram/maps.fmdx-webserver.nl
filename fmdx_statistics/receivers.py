from __future__ import annotations

import math
import re
from typing import Any

Coordinates = tuple[float | None, float | None]

# Administrative prefixes in the upstream ``city`` field ("Gemeente Zwolle",
# "Dimos Patras", "Okres Senec", "Township of Egelston"). Only prefixes are
# stripped: suffixes such as "Rayon" or "Jaras" follow an adjective form.
_CITY_PREFIX = re.compile(r"^(?:gemeente|dimos|okres|(?:township|city|town) of)\s+", re.I)
_TRAILING_PARENTHESES = re.compile(r"\s*\([^)]*\)\s*$")


def clean_city_name(value: object) -> str | None:
    """Return the upstream city name without administrative prefixes."""

    if not isinstance(value, str):
        return None
    text = _TRAILING_PARENTHESES.sub("", value.strip())
    cleaned = _CITY_PREFIX.sub("", text).strip()
    return cleaned or text or None


def clean_city_names(items: list[dict]) -> None:
    """Normalise the ``city`` field of every receiver in place."""

    for item in items:
        if "city" in item:
            item["city"] = clean_city_name(item.get("city"))


def _coerce_float(value: Any) -> float | None:
    """Return ``value`` as a finite float when possible."""

    try:
        as_float = float(value)
    except (TypeError, ValueError):
        return None

    return as_float if math.isfinite(as_float) else None


def parse_coordinates(item: dict) -> Coordinates:
    """Extract latitude/longitude values from *item* when present."""

    coords = item.get("coords")
    if not isinstance(coords, (list, tuple)):
        return None, None

    if len(coords) < 2:
        return None, None

    lat = _coerce_float(coords[0])
    lng = _coerce_float(coords[1])

    if lat is None or lng is None:
        return None, None

    return lat, lng


def normalize_url(value: object) -> str | None:
    """Canonicalise receiver URLs for reliable comparisons."""

    if value is None:
        return None

    text = str(value).strip()
    if not text:
        return None

    normalized = text.rstrip("/")
    if not normalized:
        return None

    return normalized.lower()
