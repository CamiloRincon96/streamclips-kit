"""Oír el directo: lo que se dice, palabra por palabra (Whisper, gratis y en tu computador), y dónde sube el volumen."""
import array
import json
import math
import os
import wave
from pathlib import Path

from .herramientas import correr


def extraer_audio(carpeta):
    carpeta = Path(carpeta)
    wav = carpeta / "audio.wav"
    if not wav.exists():
        correr(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(carpeta / "fuente.mp4"),
                "-ac", "1", "-ar", "16000", str(wav)])
    return wav


def transcribir(carpeta, cfg):
    """→ palabras.json: [{"w": palabra, "s": inicio, "e": fin}] del directo entero."""
    carpeta = Path(carpeta)
    salida = carpeta / "palabras.json"
    if salida.exists():
        return json.loads(salida.read_text(encoding="utf-8"))
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # Windows sin modo desarrollador: copia en vez de enlazar
    wav = extraer_audio(carpeta)
    o = cfg["oido"]
    idioma = cfg["proyecto"].get("idioma")
    idioma = None if idioma in (None, "", "auto") else idioma
    disp = o.get("dispositivo", "auto")
    print(f"Oyendo con Whisper «{o.get('modelo_whisper')}» (la primera vez baja el modelo)…")
    try:
        segmentos = _oir(wav, o, disp, idioma)
    except (RuntimeError, OSError) as e:
        if disp == "cpu":
            raise
        # una tarjeta NVIDIA sin CUDA 12 / cuDNN 9 instalados (lo normal en Windows) falla aquí: se sigue con el procesador
        print(f"La tarjeta gráfica no sirvió ({str(e)[:120]}); sigo con el procesador (más lento, igual de bien).")
        segmentos = _oir(wav, o, "cpu", idioma)
    palabras = []
    for seg in segmentos:
        for w in seg.words or []:
            palabras.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    salida.write_text(json.dumps(palabras, ensure_ascii=False), encoding="utf-8")
    return palabras


def _oir(wav, o, disp, idioma):
    from faster_whisper import WhisperModel
    modelo = WhisperModel(o.get("modelo_whisper", "small"), device=disp,
                          compute_type="int8" if disp in ("auto", "cpu") else "float16")
    segmentos, _ = modelo.transcribe(leer_wav(wav), language=idioma, word_timestamps=True, vad_filter=True)
    return list(segmentos)  # se oye aquí, para que un fallo de la tarjeta salga dentro del try


def leer_wav(wav):
    """El wav de 16 kHz como arreglo de numpy (así Whisper no depende de la versión de PyAV para leer el audio)."""
    import numpy as np
    with wave.open(str(wav), "rb") as w:
        datos = w.readframes(w.getnframes())
    return np.frombuffer(datos, dtype=np.int16).astype(np.float32) / 32768.0


def volumen_por_segundo(carpeta):
    """[dB por segundo] del audio, para encontrar gritos y risas. Sin numpy: lee el wav de 16 kHz a mano."""
    carpeta = Path(carpeta)
    cache = carpeta / "volumen.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    wav = extraer_audio(carpeta)
    niveles = []
    with wave.open(str(wav), "rb") as w:
        tasa = w.getframerate()
        while True:
            datos = w.readframes(tasa)
            if not datos:
                break
            m = array.array("h", datos)
            rms = math.sqrt(sum(x * x for x in m[::8]) / max(1, len(m[::8])))
            niveles.append(round(20 * math.log10(rms / 32768 + 1e-9), 1))
    cache.write_text(json.dumps(niveles))
    return niveles


def texto_entre(palabras, a, b):
    return " ".join(p["w"] for p in palabras if a <= p["s"] < b)
