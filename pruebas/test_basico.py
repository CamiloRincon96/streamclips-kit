"""Pruebas sin internet ni video: `python -m unittest discover -s pruebas`."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from streamclips import calibrar, config, fuentes, momentos, pesos, render  # noqa: E402
from streamclips.subir import tiktok  # noqa: E402

PESOS = config.cargar()["pesos"]


class Pesos(unittest.TestCase):
    def test_la_fuerza_va_de_0_a_100(self):
        self.assertEqual(pesos.fuerza({k: 10 for k in PESOS}, PESOS), 100)
        self.assertEqual(pesos.fuerza({}, PESOS), 0)

    def test_el_pico_solo_no_hace_suave_un_momento(self):
        """En la prueba con 69 Shorts, los que más despegaron tenían poco pico pero mucho juicio y discusión."""
        self.assertFalse(pesos.es_suave({"pico": 4, "juicio": 9, "comentable": 8}))
        self.assertTrue(pesos.es_suave({"pico": 4, "juicio": 3, "comentable": 5}))
        self.assertFalse(pesos.es_suave({"pico": 4}))  # sin las tres notas no se descarta

    def test_ordenar_deja_los_suaves_al_final(self):
        ms = [{"id": "a", "notas": {"pico": 2, "juicio": 2, "comentable": 2, "promesa": 10}},
              {"id": "b", "notas": {"pico": 5, "juicio": 8, "comentable": 8}}]
        self.assertEqual([m["id"] for m in pesos.ordenar(ms, PESOS)], ["b", "a"])


class Calibrar(unittest.TestCase):
    def test_spearman_y_auc(self):
        self.assertEqual(calibrar.spearman(list(range(10)), list(range(10))), 1.0)
        self.assertIsNone(calibrar.spearman([1, 2], [2, 1]))
        self.assertEqual(calibrar.auc([9, 8, 1], [True, True, False]), 1.0)

    def test_propone_pesos_entre_5_y_40(self):
        res = {"juicio": {"auc": 0.8}, "comentable": {"auc": 0.8}, "pico": {"auc": 0.5}}
        prop = calibrar.proponer(res, {"juicio": 1, "comentable": 1, "pico": 1})
        self.assertTrue(all(5 <= v <= 40 for v in prop.values()))
        self.assertEqual(prop["pico"], 5)


class Render(unittest.TestCase):
    def test_la_palabra_clave_va_en_otro_color(self):
        t = render.tokens("Ana roba un *caza* hoy", "b", "c")
        self.assertEqual(t, [("Ana", "b"), ("roba", "b"), ("un", "b"), ("caza", "c"), ("hoy", "b")])

    def test_estados_marcan_la_palabra_activa(self):
        palabras = [{"w": "no", "s": 3.0, "e": 3.3}, {"w": "puede", "s": 3.3, "e": 3.6}, {"w": "ser", "s": 3.6, "e": 4.0}]
        e = render.estados(palabras, "caja", "GANCHO", 6.0, 3)
        self.assertEqual(e[0][2]["gancho"], "GANCHO")
        activas = [[w for w, act in x[2]["subs"] if act] for x in e if x[2]["subs"]]
        self.assertEqual(activas, [["no"], ["puede"], ["ser"]])
        self.assertAlmostEqual(e[-1][1], 6.0)

    def test_dibuja_una_capa(self):
        v = config.cargar()["video"]
        img = render.capa({"caja": "Hola *mundo*", "gancho": "YA", "subs": [("hola", True)]}, v, 1200)
        self.assertEqual(img.size, (v["ancho"], v["alto"]))
        self.assertIsNotNone(img.getbbox())

    def test_la_pila_pone_la_camara_arriba(self):
        v = {**config.cargar()["video"], "camara": [0, 0, 0.25, 0.3]}
        g, y = render.filtro_video("pila", 1920, 1080, v)
        self.assertIn("vstack", g)
        self.assertGreater(y, 0)


class Momentos(unittest.TestCase):
    def test_los_picos_quedan_separados(self):
        p = [0] * 300
        p[50], p[55], p[200] = 5, 4, 3
        self.assertEqual(momentos.elegir_picos(p, 2, 60), [50, 200])
        self.assertNotIn(55, momentos.elegir_picos(p, 3, 60))

    def test_las_palabras_fuertes_suman(self):
        palabras = [{"w": "no", "s": 10, "e": 10.2}, {"w": "puede", "s": 10.2, "e": 10.4}, {"w": "ser", "s": 10.4, "e": 10.6}]
        p = momentos.puntaje_por_segundo([-30.0] * 30, palabras, ["no puede ser"])
        self.assertEqual(max(range(30), key=lambda i: p[i]), 10)


class TikTok(unittest.TestCase):
    def test_pkce_en_hexadecimal(self):
        import hashlib
        v, reto = tiktok.reto_pkce()
        self.assertTrue(43 <= len(v) <= 128)
        self.assertEqual(reto, hashlib.sha256(v.encode()).hexdigest())

    def test_partes_del_video(self):
        self.assertEqual(tiktok.partes_de(3_000_000), (3_000_000, 1))
        parte, total = tiktok.partes_de(150 * tiktok.MB)
        self.assertEqual((parte, total), (10 * tiktok.MB, 15))


class Config(unittest.TestCase):
    def test_config_toml_pisa_los_valores_por_defecto(self):
        d = tempfile.mkdtemp()
        Path(d, "config.toml").write_text('[pesos]\njuicio = 50\n', encoding="utf-8")
        cfg = config.cargar(Path(d, "config.toml"))
        self.assertEqual(cfg["pesos"]["juicio"], 50)
        self.assertEqual(cfg["pesos"]["comentable"], 25)

    def test_nombre_de_carpeta(self):
        self.assertEqual(fuentes.nombre_de("https://www.tiktok.com/@alguien/live"), "tiktok-alguien")
        self.assertTrue(fuentes.nombre_de("https://www.twitch.tv/videos/123456").startswith("twitch"))

    def test_las_plataformas_tienen_duracion(self):
        for p in config.plataformas().values():
            self.assertEqual(len(p["duracion_sugerida"]), 2)


if __name__ == "__main__":
    unittest.main()
