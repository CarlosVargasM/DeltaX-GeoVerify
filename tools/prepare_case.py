"""Prepare an offline GeoVerify case with the pinned Geo-Sleuth intake."""

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener


UPSTREAM_REVISION = "4f62919e0df45241148ccdd681bf51521a644534"


def prepare_case(photo: Path, upstream: Path, output: Path, blind: bool) -> None:
    revision = subprocess.check_output(
        ["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True
    ).strip()
    if revision != UPSTREAM_REVISION:
        raise ValueError(f"Se requiere la revisión {UPSTREAM_REVISION} de Geo-Sleuth.")

    output.mkdir(parents=True, exist_ok=False)
    if blind:
        register_heif_opener()
        with Image.open(photo) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")
            # Write only pixels, dropping EXIF, XMP and the original filename.
            blind_image = Image.frombytes("RGB", image.size, image.tobytes())
            photo = output / "photo.png"
            blind_image.save(photo)

    intake = output / "intake"
    subprocess.run(
        [
            "uv", "run", str(upstream / "skills/geo-sleuth/scripts/intake.py"),
            str(photo), "--out-dir", str(intake), "--no-rev", "--no-ocr",
        ],
        check=True,
    )
    report = json.loads((intake / "intake.json").read_text(encoding="utf-8"))
    if blind and "gps_wgs84" in report.get("exif", {}):
        raise ValueError("La imagen de la prueba ciega conserva GPS.")

    case_report = {
        "upstream_revision": revision,
        "blind": blind,
        "intake_status": report["status"],
        "recorded_gps": report.get("exif", {}).get("gps_wgs84"),
        "visual_geolocation": "pendiente",
    }
    (output / "case.json").write_text(
        json.dumps(case_report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    try:
        prepare_case(
            args.photo.resolve(), args.upstream.resolve(), args.out.resolve(), args.blind
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
