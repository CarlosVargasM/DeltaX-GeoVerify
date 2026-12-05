"""Local DeltaX GeoVerify web application."""

import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import Flask, jsonify, request

from tools.check_parcel import classify, load_parcel
from tools.prepare_case import UPSTREAM_REVISION

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(ROOT / "web"), static_url_path="/assets")
app.config["MAX_CONTENT_LENGTH"] = 24 * 1024 * 1024


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="La carga supera el límite de 24 MB."), 413


@app.post("/api/verify")
def verify():
    photo = request.files.get("photo")
    parcel_file = request.files.get("parcel")
    if not photo or not parcel_file:
        return jsonify(error="Carga una foto y una parcela GeoJSON."), 400

    try:
        parcel = load_parcel(json.load(parcel_file.stream))
    except (ValueError, TypeError, IndexError) as error:
        return jsonify(error=f"Parcela inválida: {error}"), 400

    upstream = app.config["GEO_SLEUTH"]
    with TemporaryDirectory() as directory:
        local_photo = Path(directory) / "photo"
        photo.save(local_photo)
        try:
            output = subprocess.check_output(
                [sys.executable, str(upstream / "skills/geo-sleuth/scripts/exif.py"), str(local_photo)],
                text=True,
                timeout=15,
            )
            exif = json.loads(output)
        except (OSError, subprocess.SubprocessError, ValueError):
            return jsonify(error="Geo-Sleuth no pudo procesar la foto."), 422
    if "error" in exif:
        return jsonify(error="No se pudo abrir la imagen."), 422

    rows = []
    if exif.get("gps_wgs84") is not None:
        lat, lon = exif["gps_wgs84"]
        try:
            relation = classify(parcel, lon, lat)
        except ValueError as error:
            return jsonify(error=f"GPS inválido: {error}"), 422
        rows.append({
            "id": 1, "fuente": "gps_registrado", "longitud": lon,
            "latitud": lat, "relacion_con_parcela": relation,
        })
    metadata = {
        key: exif[key]
        for key in ("DateTimeOriginal", "OffsetTimeOriginal", "DateTime", "make", "model")
        if key in exif
    }
    return jsonify(ubicaciones=rows, metadatos_exif=metadata)


def configure():
    upstream = Path(os.environ.get("GEO_SLEUTH_DIR", ROOT.parent / "geo-sleuth-upstream")).resolve()
    revision = subprocess.check_output(
        ["git", "-C", str(upstream), "rev-parse", "HEAD"], text=True
    ).strip()
    if revision != UPSTREAM_REVISION:
        raise SystemExit(f"GeoVerify requiere la revisión {UPSTREAM_REVISION} de Geo-Sleuth.")
    app.config["GEO_SLEUTH"] = upstream


if __name__ == "__main__":
    configure()
    app.run(host="127.0.0.1", port=5100)
