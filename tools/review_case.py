"""Prepare a photo and review its recorded GPS and supplied candidates."""

import argparse
import csv
import json
import subprocess
from pathlib import Path

from check_parcel import classify, load_parcel, validate_point
from prepare_case import prepare_case


def coordinate_pair(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("Cada candidato requiere longitud y latitud.")
    if any(type(number) not in (int, float) for number in value):
        raise ValueError("La longitud y latitud deben ser numéricas.")
    lon, lat = value
    validate_point(lon, lat)
    return lon, lat


def review(photo, upstream, output, parcel_file, candidates_file, blind):
    parcel = load_parcel(json.loads(parcel_file.read_text(encoding="utf-8")))
    candidates = (
        json.loads(candidates_file.read_text(encoding="utf-8"))
        if candidates_file else []
    )
    if not isinstance(candidates, list):
        raise ValueError("El archivo de candidatos debe contener una lista de pares.")
    locations = [
        ("candidato_aportado", *coordinate_pair(candidate)) for candidate in candidates
    ]

    prepare_case(photo, upstream, output, blind)
    case = json.loads((output / "case.json").read_text(encoding="utf-8"))
    intake = json.loads((output / "intake" / "intake.json").read_text(encoding="utf-8"))
    exif = intake.get("exif", {})
    metadata = {
        key: exif[key]
        for key in ("DateTimeOriginal", "OffsetTimeOriginal", "DateTime", "make", "model")
        if key in exif
    }
    if case["recorded_gps"] is not None:
        lat, lon = case["recorded_gps"]
        locations.insert(0, ("gps_registrado", *coordinate_pair((lon, lat))))

    rows = [
        {
            "id": index,
            "fuente": source,
            "longitud": lon,
            "latitud": lat,
            "relacion_con_parcela": classify(parcel, lon, lat),
        }
        for index, (source, lon, lat) in enumerate(locations, start=1)
    ]
    status = "ubicaciones_para_revision" if rows else "sin_ubicacion_disponible"
    report = {
        "revision_geo_sleuth": case["upstream_revision"],
        "modo_ciego": blind,
        "parcela": parcel_file.name,
        "estado": status,
        "metadatos_exif": metadata,
        "ubicaciones": rows,
    }
    with (output / "ubicaciones.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        fields = ["id", "fuente", "longitud", "latitud", "relacion_con_parcela"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    (output / "revision.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--parcel", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, help="Lista JSON de pares [lon, lat]")
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    try:
        result = review(
            args.photo.resolve(), args.upstream.resolve(), args.out.resolve(),
            args.parcel, args.candidates, args.blind,
        )
    except (OSError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
