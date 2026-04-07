"""GeoDjango helpers — basic geo utilities without requiring GDAL.

For full GeoDjango (PointField, PolygonField, etc.), install Django's
contrib.gis app and configure GDAL. This module provides plain Python
helpers that work without those dependencies.
"""

from __future__ import annotations

import math


def haversine_distance(
    lat1: float, lon1: float, lat2: float, lon2: float, unit: str = "km"
) -> float:
    """Compute great-circle distance between two points on Earth.

    Args:
        lat1, lon1: First point in degrees
        lat2, lon2: Second point in degrees
        unit: 'km' (default) or 'mi'

    Returns:
        Distance in the requested unit.
    """
    R = 6371.0 if unit == "km" else 3959.0

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def bbox_contains(
    bbox: tuple[float, float, float, float], lat: float, lon: float
) -> bool:
    """Check if a point is within a bounding box.

    Args:
        bbox: (min_lat, min_lon, max_lat, max_lon)
        lat, lon: Point to test
    """
    return bbox[0] <= lat <= bbox[2] and bbox[1] <= lon <= bbox[3]


def to_geojson_point(lat: float, lon: float, properties: dict | None = None) -> dict:
    """Convert a lat/lon to a GeoJSON Point feature."""
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": properties or {},
    }
