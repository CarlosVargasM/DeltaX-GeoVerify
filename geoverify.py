"""Validación básica de geometrías para evidencias de campo."""

from math import isfinite


def _numero_finito(valor):
    return type(valor) is int or (type(valor) is float and isfinite(valor))


def validar_coordenada(posicion):
    """Devuelve si la posición GeoJSON tiene longitud, latitud y altitud opcional."""
    if not isinstance(posicion, list) or len(posicion) not in (2, 3):
        return False
    if not all(_numero_finito(valor) for valor in posicion):
        return False
    longitud, latitud = posicion[:2]
    return -180 <= longitud <= 180 and -90 <= latitud <= 90


def validar_poligono(geometria):
    """Devuelve si un Polygon GeoJSON cumple las reglas estructurales básicas."""
    if not isinstance(geometria, dict) or geometria.get("type") != "Polygon":
        return False
    anillos = geometria.get("coordinates")
    if not isinstance(anillos, list) or not anillos:
        return False

    dimension = None
    for anillo in anillos:
        if not isinstance(anillo, list) or len(anillo) < 4:
            return False
        for posicion in anillo:
            if not validar_coordenada(posicion):
                return False
            if dimension is None:
                dimension = len(posicion)
            if len(posicion) != dimension:
                return False
        if anillo[0] != anillo[-1]:
            return False
        if len({(longitud, latitud) for longitud, latitud, *_ in anillo}) < 3:
            return False
    return True
