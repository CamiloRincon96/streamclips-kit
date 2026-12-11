---
name: streamclips
description: La puerta de streamclips-kit. De un directo (Twitch, Kick, YouTube, TikTok LIVE) o un video a clips verticales calificados, montados, publicados y medidos. Dice qué paso toca, qué comando o pestaña del panel usar, dónde queda cada archivo y qué otra skill llamar. Úsala con "haz clips de…", "saca clips de este directo", "configura streamclips", "¿dónde quedó el clip?", "/streamclips".
argument-hint: "[enlace, archivo o carpeta]"
---

# streamclips

Habla en el idioma de la persona. Si es su primera vez, ábrele el panel (`streamclips panel`): el asistente «Configurar» la guía sin comandos (`curso/GUIA-PASO-A-PASO.md`).

## El orden (y la skill de cada paso)

| Paso | Comando | Skill |
|---|---|---|
| 0. ¿Está todo? | `streamclips doctor` | — |
| 1. Bajar o grabar | `streamclips bajar <enlace>` · `grabar <enlace> --minutos 30` | — |
| 2-3. Oír y buscar momentos | `streamclips momentos <carpeta>` | `elegir-momentos` |
| 4. Títulos y textos | (salen con la calificación; se corrigen en `clip.json`) | `textos-para-redes` |
| 5. Montar | `streamclips cortar <carpeta> [m01 m03]` | — |
| 6. Revisar antes de publicar | mirar `clip.mp4`, `portada.jpg` y la hoja de cuadros | `revisar-clip` |
| 7. Música | `streamclips musica` | `sonido-y-musica` |
| 8. Publicar | `streamclips publicar <clip> tiktok\|youtube\|facebook\|instagram` | `conectar-redes` |
| 9. Medir | `streamclips metricas` · `streamclips calibrar` | `elegir-momentos` (pesos) |
| «Quiero que se vea como este» | `streamclips estilo <enlace>` | `estilo-de-referencia` |

`streamclips auto <enlace> [--publicar tiktok youtube]` hace del 1 al 5 (y el 8) de una.

## Dónde queda cada cosa

```
<proyecto>/
├─ config.toml            preferencias (las escribe el asistente)
├─ .env, .secretos/       claves y permisos: NUNCA se muestran ni se suben a git
├─ .streamclips/registros/  lo que hicieron los trabajos del panel
├─ estilos/<referencia>/  ESTILO.md, estilo.json y hojas de cuadros
├─ musica/                la música bajada, con CREDITOS.md
└─ clips/<fecha>-<directo>/
   ├─ fuente.mp4, palabras.json, candidatos.json, notas.json
   └─ clips/m01/ clip.mp4 · portada.jpg · clip.json
```

## Reglas que no se rompen

- Solo clips de quien dio permiso o de una campaña de clips que lo pida (`curso/11-reglas.md`). Con crédito.
- Nada sexual, nada de odio, ningún título que afirme algo falso de una persona real.
- Ningún texto encima de una cara.
- Las claves de la persona nunca se escriben en el chat, en un commit ni en un enlace.
- No se dice «quedó perfecto» sin haber mirado el clip (skill `revisar-clip`).
