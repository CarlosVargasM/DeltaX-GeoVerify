import unittest

from geoverify import validar_coordenada, validar_poligono


EXTERIOR = [[-89, 13], [-88, 13], [-88, 14], [-89, 14], [-89, 13]]
INTERIOR = [
    [-88.8, 13.2], [-88.8, 13.4], [-88.6, 13.4], [-88.8, 13.2],
]


class CoordenadasTest(unittest.TestCase):
    def test_acepta_limites_y_altitud(self):
        for posicion in ([-180, -90], [180, 90], [-89.1, 13.5, -10]):
            with self.subTest(posicion=posicion):
                self.assertTrue(validar_coordenada(posicion))

    def test_rechaza_estructura_tipos_y_rangos_invalidos(self):
        posiciones = (
            None, {}, [], [0], [0, 0, 0, 0], ["0", 0], [0, True],
            [181, 0], [0, -91], [0, 120], [10**400, 0],
            [float("nan"), 0], [0, float("-inf")], [0, 0, float("inf")],
        )
        for posicion in posiciones:
            with self.subTest(posicion=posicion):
                self.assertFalse(validar_coordenada(posicion))


class PoligonosTest(unittest.TestCase):
    def test_acepta_exterior_y_hueco(self):
        for anillos in ([EXTERIOR], [EXTERIOR, INTERIOR]):
            with self.subTest(anillos=anillos):
                self.assertTrue(validar_poligono({"type": "Polygon", "coordinates": anillos}))

    def test_acepta_un_anillo_tridimensional(self):
        anillo = [[*posicion, 5] for posicion in EXTERIOR]
        self.assertTrue(validar_poligono({"type": "Polygon", "coordinates": [anillo]}))

    def test_rechaza_geometrias_invalidas(self):
        for geometria in (None, {}, {"type": "Polygon"}, {"type": "Feature"},
                          {"type": "MultiPolygon", "coordinates": [[EXTERIOR]]}):
            with self.subTest(geometria=geometria):
                self.assertFalse(validar_poligono(geometria))

    def test_rechaza_anillos_invalidos(self):
        for anillos in (
            None, {}, [], [{}],
            [EXTERIOR[:-1]], [[EXTERIOR[0], EXTERIOR[1], EXTERIOR[0]]],
            [[EXTERIOR[0], EXTERIOR[1], EXTERIOR[1], EXTERIOR[0]]],
            [[EXTERIOR[0], [181, 13], *EXTERIOR[2:]]],
            [[EXTERIOR[0], [*EXTERIOR[1], 5], *EXTERIOR[2:]]],
            [EXTERIOR, [[*posicion, 5] for posicion in INTERIOR]],
            [[[*posicion, 5] for posicion in EXTERIOR[:-1]] + [[*EXTERIOR[0], 6]]],
        ):
            with self.subTest(anillos=anillos):
                self.assertFalse(validar_poligono({"type": "Polygon", "coordinates": anillos}))
