"""Compare a reported or estimated WGS84 point with one GeoJSON parcel."""

import argparse
import json
from pathlib import Path

from shapely import Point, get_coordinates, is_valid_reason
from shapely.geometry import shape


def load_parcel(document):
    """Read one Polygon or MultiPolygon in longitude/latitude order."""
    if document.get("type") == "Feature":
        document = document.get("geometry")
    if not isinstance(document, dict) or document.get("type") not in {
        "Polygon", "MultiPolygon"
    }:
        raise ValueError("Se requiere un polígono o multipolígono GeoJSON.")
    parcel = shape(document)
    if parcel.is_empty or not parcel.is_valid:
        raise ValueError(f"Polígono inválido: {is_valid_reason(parcel)}")
    for lon, lat in get_coordinates(parcel):
        validate_point(lon, lat)
    return parcel


def validate_point(lon, lat):
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError("Coordenadas fuera del rango WGS84.")


def classify(parcel, lon, lat):
    validate_point(lon, lat)
    point = Point(lon, lat)
    if parcel.contains(point):
        return "dentro"
    if parcel.boundary.covers(point):
        return "en_el_limite"
    return "fuera"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parcel", type=Path)
    parser.add_argument("--lon", type=float, required=True)
    parser.add_argument("--lat", type=float, required=True)
    parser.add_argument(
        "--source", choices=("gps_registrado", "candidato_visual"), required=True
    )
    args = parser.parse_args()
    try:
        parcel = load_parcel(json.loads(args.parcel.read_text(encoding="utf-8")))
        result = classify(parcel, args.lon, args.lat)
    except (OSError, TypeError, ValueError, AttributeError, IndexError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps({
        "parcela": args.parcel.name,
        "longitud": args.lon,
        "latitud": args.lat,
        "fuente": args.source,
        "relacion_con_parcela": result,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
