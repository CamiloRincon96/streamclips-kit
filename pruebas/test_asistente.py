"""El asistente del panel, los ajustes, Meta y el servidor, sin internet: `python -m unittest discover -s pruebas`."""
import json
import os
import sys
import tempfile
import threading
import tomllib
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from streamclips import ajustes, asistente, config  # noqa: E402
from streamclips.subir import meta  # noqa: E402


class EnCarpeta(unittest.TestCase):
    """Cada prueba corre en una carpeta de proyecto vacía."""
    def setUp(self):
        self.antes = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        Path("config.toml").write_text("", encoding="utf-8")
        self.env = mock.patch.dict(os.environ, {}, clear=False)
        self.env.start()
        for k in ("META_APP_ID", "META_APP_SECRET", "ANTHROPIC_API_KEY", "TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET"):
            os.environ.pop(k, None)

    def tearDown(self):
        self.env.stop()
        os.chdir(self.antes)
        self.tmp.cleanup()


class Ajustes(EnCarpeta):
    def test_lo_que_escribe_se_vuelve_a_leer_igual(self):
        datos = {"proyecto": {"idioma": "es", "carpeta": 'mis "clips"'}, "vigilar": {"urls": ["a", "b"], "cada": 7.5},
                 "pesos": {"juicio": 25}, "x": {"si": True}}
        self.assertEqual(tomllib.loads(ajustes.dumps(datos)), datos)

    def test_poner_no_borra_lo_demas(self):
        ajustes.poner("proyecto", idioma="en")
        ajustes.poner("oido", modelo_whisper="tiny")
        cfg = config.cargar()
        self.assertEqual(cfg["proyecto"]["idioma"], "en")
        self.assertEqual(cfg["oido"]["modelo_whisper"], "tiny")
        self.assertIn("plataforma", cfg["proyecto"])  # lo que no se tocó sale de defaults

    def test_env_cambia_una_clave_y_un_vacio_no_borra(self):
        Path(".env").write_text("A=1\nB=2\n", encoding="utf-8")
        ajustes.poner_env(B="3", C="4", A="")
        self.assertEqual(Path(".env").read_text().splitlines(), ["A=1", "B=3", "C=4"])
        if os.name != "nt":
            self.assertEqual(oct(Path(".env").stat().st_mode & 0o777), "0o600")


class Asistente(EnCarpeta):
    def test_las_fases_dicen_donde_queda_cada_cosa_y_no_traen_claves(self):
        ajustes.poner_env(TIKTOK_CLIENT_SECRET="secreto-que-no-sale", ANTHROPIC_API_KEY="sk-ant-no-sale")
        fases = asistente.fases()
        self.assertEqual([f["id"] for f in fases][:3], ["herramientas", "carpeta", "idioma"])
        for f in fases:
            self.assertTrue(f["donde"], f["id"])
        texto = json.dumps(fases)
        self.assertNotIn("secreto-que-no-sale", texto)
        self.assertNotIn("sk-ant-no-sale", texto)
        tik = next(f for f in fases if f["id"] == "tiktok")
        self.assertTrue(tik["datos"]["client_secret"])  # solo dice que está

    def test_una_fase_queda_lista_cuando_se_guarda(self):
        self.assertFalse(next(f for f in asistente.fases() if f["id"] == "idioma")["listo"])
        r = asistente.accion("idioma", "guardar", {"idioma": "en", "plataforma": "youtube", "modelo_whisper": "base"})
        self.assertTrue(r["ok"])
        self.assertTrue(next(f for f in asistente.fases() if f["id"] == "idioma")["listo"])
        self.assertEqual(config.cargar()["proyecto"]["plataforma"], "youtube")

    def test_la_carpeta_no_acepta_rutas(self):
        asistente.accion("carpeta", "guardar", {"carpeta": "../../etc"})
        self.assertEqual(config.cargar()["proyecto"]["carpeta"], "etc")

    def test_el_json_de_youtube_tiene_que_ser_de_escritorio(self):
        self.assertFalse(asistente.accion("youtube", "cliente", {"json": '{"web": {}}'})["ok"])
        self.assertFalse(asistente.accion("youtube", "cliente", {"json": "no es json"})["ok"])
        self.assertTrue(asistente.accion("youtube", "cliente", {"json": '{"installed": {"client_id": "x"}}'})["ok"])
        self.assertTrue((config.secretos_dir() / "youtube-cliente.json").exists())

    def test_vigilar_guarda_solo_redes_conocidas(self):
        asistente.accion("auto", "guardar", {"urls": "https://a\n\n https://b ", "cada": "5", "minutos": "20",
                                             "publicar": ["tiktok", "myspace"]})
        v = config.cargar()["vigilar"]
        self.assertEqual(v["urls"], ["https://a", "https://b"])
        self.assertEqual(v["publicar"], ["tiktok"])

    def test_el_mapa_dice_que_ventana_queda_abierta(self):
        self.assertIn("abierta", " ".join(" ".join(x) for x in asistente.mapa()))


class Meta(EnCarpeta):
    def test_del_token_corto_a_las_paginas(self):
        ajustes.poner_env(META_APP_ID="1", META_APP_SECRET="s")
        llamadas = []

        def falso(url, datos=None, **k):
            llamadas.append(url)
            if "oauth/access_token" in url:
                return {"access_token": "LARGO"}
            if "me/accounts" in url:
                self.assertIn("access_token=LARGO", url)
                return {"data": [{"id": "9", "name": "Mi página", "access_token": "PAG",
                                  "instagram_business_account": {"id": "17", "username": "yo"}},
                                 {"id": "8", "name": "Otra", "access_token": "PAG2"}]}
            raise AssertionError(url)
        with mock.patch.object(meta, "_pedir", falso):
            ps = meta.paginas_con_token(" corto ")
        self.assertEqual(ps[0], {"id": "9", "nombre": "Mi página", "token": "PAG", "instagram_id": "17",
                                 "instagram_usuario": "yo"})
        self.assertIsNone(ps[1]["instagram_id"])
        self.assertIn("fb_exchange_token=corto", llamadas[0])

    def test_sin_app_pide_las_claves(self):
        with self.assertRaises(SystemExit):
            meta.paginas_con_token("x")

    def test_reel_de_facebook_en_tres_fases(self):
        meta.guardar({"id": "9", "nombre": "P", "token": "PAG"})
        Path("v.mp4").write_bytes(b"0" * 10)
        pasos = []

        def falso(url, datos=None, metodo=None, headers=None, cuerpo=None):
            pasos.append((url, (datos or {}).get("upload_phase"), headers))
            return {"video_id": "55"} if (datos or {}).get("upload_phase") == "start" else {"success": True}
        with mock.patch.object(meta, "_pedir", falso):
            r = meta.subir_facebook("v.mp4", "hola")
        self.assertEqual(r["id"], "55")
        self.assertEqual(pasos[0][1], "start")
        self.assertIn("rupload.facebook.com/video-upload/", pasos[1][0])
        self.assertEqual(pasos[1][2]["file_size"], "10")
        self.assertEqual(pasos[2][1], "finish")

    def test_instagram_espera_a_que_termine_y_publica(self):
        meta.guardar({"id": "9", "nombre": "P", "token": "PAG", "instagram_id": "17"})
        Path("v.mp4").write_bytes(b"0" * 10)
        estados = iter(["IN_PROGRESS", "FINISHED"])

        def falso(url, datos=None, metodo=None, headers=None, cuerpo=None):
            if url.endswith("/17/media"):
                self.assertEqual(datos["media_type"], "REELS")
                return {"id": "C1", "uri": "https://rupload.facebook.com/ig-api-upload/v27.0/C1"}
            if "ig-api-upload" in url:
                return {"success": True}
            if "status_code" in url:
                return {"status_code": next(estados)}
            if url.endswith("/media_publish"):
                return {"id": "M1"}
            if "permalink" in url:
                return {"permalink": "https://instagram.com/reel/x"}
            raise AssertionError(url)
        with mock.patch.object(meta, "_pedir", falso), mock.patch.object(meta.time, "sleep"):
            r = meta.subir_instagram("v.mp4", "hola")
        self.assertEqual(r, {"id": "M1", "url": "https://instagram.com/reel/x"})

    def test_sin_instagram_unido_lo_dice(self):
        meta.guardar({"id": "9", "nombre": "P", "token": "PAG"})
        with self.assertRaises(SystemExit):
            meta.subir_instagram("v.mp4", "x")


def _vivo(pid):
    if sys.platform == "win32":
        import subprocess
        r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in r.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:  # un hijo ya muerto pero sin recoger (zombi) no cuenta como vivo
        import subprocess
        estado = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout
        return bool(estado.strip()) and not estado.strip().startswith("Z")
    except OSError:
        return True


class Trabajos(EnCarpeta):
    def test_parar_tambien_para_lo_que_arranco(self):
        """Si no, ffmpeg seguiría grabando aunque el panel diga que se paró (pasa en Windows y en Mac)."""
        import subprocess
        import time
        from streamclips import trabajos
        nieto_f = Path("nieto.pid")
        codigo = ("import subprocess, sys, time, pathlib\n"
                  "n = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\n"
                  f"pathlib.Path({str(nieto_f.resolve())!r}).write_text(str(n.pid))\n"
                  "time.sleep(60)\n")
        p = subprocess.Popen([sys.executable, "-c", codigo], **trabajos.opciones_grupo())
        for _ in range(100):
            if nieto_f.exists() and nieto_f.read_text():
                break
            time.sleep(0.1)
        nieto = int(nieto_f.read_text())
        self.assertTrue(_vivo(nieto))
        trabajos._VIVOS["prueba"] = p
        trabajos.parar("prueba")
        for _ in range(50):
            if not _vivo(nieto):
                break
            time.sleep(0.1)
        self.assertFalse(_vivo(nieto), "el proceso hijo siguió vivo")


class Estilo(unittest.TestCase):
    FILAS = [{"duracion": 20.0, "vertical": True, "cortes_por_10s": 4.0, "primer_corte": 0.8, "plano_medio_s": 2.5,
              "palabras_por_s": 3.5, "empieza_a_hablar": 0.2, "lufs": -14.0, "titulo": "no puede ser lo que hizo",
              "hashtags": ["Clips", "gaming"], "vistas": 900, "url": "a"},
             {"duracion": 30.0, "vertical": True, "cortes_por_10s": 6.0, "primer_corte": 1.2, "plano_medio_s": 1.7,
              "palabras_por_s": 3.0, "empieza_a_hablar": 0.4, "lufs": -15.0, "titulo": "el peor intento de la historia",
              "hashtags": ["clips"], "vistas": 5000, "url": "b"}]

    def test_la_firma_son_medianas_y_saca_el_que_mas_pego(self):
        from streamclips import estilo
        r = estilo.resumen(self.FILAS)
        self.assertEqual(r["duracion"], 25.0)
        self.assertEqual(r["duracion_rango"], [20, 30])
        self.assertTrue(r["titulos_en_minuscula"])
        self.assertEqual(r["hashtags_frecuentes"][0], "clips")
        self.assertEqual(r["el_que_mas_pego"]["url"], "b")

    def test_las_sugerencias_son_cosas_que_el_kit_sabe_hacer(self):
        from streamclips import estilo
        s = estilo.sugerencias(estilo.resumen(self.FILAS))
        a, b = s["estilo"]["duracion"]
        self.assertLessEqual(a, 20)
        self.assertGreaterEqual(b, 30)
        self.assertEqual(s["video"]["palabras_por_linea"], 2)  # hablan rápido → líneas cortas
        self.assertIn("minúscula", s["estilo"]["notas"])
        self.assertTrue(set(s) <= {"estilo", "video", "subir"})


class Musica(EnCarpeta):
    def test_el_catalogo_solo_trae_lo_que_se_puede_compartir(self):
        from streamclips import musica
        c = musica.catalogo()
        self.assertTrue(c["cc_by"])
        for p in c["cc_by"]:
            self.assertEqual(p["licencia"], "CC BY 4.0")
            self.assertTrue(p["url"].startswith("https://incompetech.com/"))
        for p in c["youtube"]:
            self.assertNotIn("url", p)  # de la Biblioteca de YouTube solo el nombre: no se redistribuye

    def test_elegir_por_animo_y_el_credito_va_en_la_descripcion(self):
        from streamclips import musica, publicar
        self.assertEqual(musica.elegir("", "tension"), (None, None))
        self.assertEqual(musica.elegir("auto", "tension"), (None, None))  # nada bajado: sin música, sin error
        p = next(x for x in musica.catalogo()["cc_by"] if "tension" in x["animos"])
        musica.carpeta().mkdir()
        musica.archivo_de(p).write_bytes(b"x")
        ruta, pista = musica.elegir("animo:tension")
        self.assertEqual(pista["titulo"], p["titulo"])
        d = {"titulo": "algo pasa", "musica": {"credito": musica.credito(p)}}
        self.assertIn("CC BY 4.0", publicar.descripcion(d, config.cargar()))


class Servidor(EnCarpeta):
    def test_el_panel_responde_y_rechaza_otro_origen(self):
        from http.server import ThreadingHTTPServer
        from streamclips.panel import servidor
        servidor.Panel.cfg = config.cargar()
        s = ThreadingHTTPServer(("127.0.0.1", 0), servidor.Panel)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{s.server_port}"
        try:
            fases = json.loads(urllib.request.urlopen(base + "/api/asistente").read())["fases"]
            self.assertTrue(fases)
            self.assertIn("Configurar", urllib.request.urlopen(base + "/").read().decode())
            req = urllib.request.Request(base + "/api/asistente", data=b'{"fase":"idioma","que":"guardar"}',
                                         headers={"Origin": "https://malo.example", "Content-Type": "application/json"})
            with self.assertRaises(urllib.error.HTTPError) as e:
                urllib.request.urlopen(req)
            self.assertEqual(e.exception.code, 403)
            req = urllib.request.Request(base + "/api/trabajos/empezar", data=b"{}",
                                         headers={"Origin": base, "Content-Type": "application/json"})
            self.assertFalse(json.loads(urllib.request.urlopen(req).read())["ok"])
        finally:
            s.shutdown()
            s.server_close()


if __name__ == "__main__":
    unittest.main()
