# Video-Generator

Fábrica de videos de matemáticas, verticales (9:16, 1080×1920) u horizontales (16:9, 1920×1080), a 30 fps: animación Manim, voz en español (edge-tts), subtítulos karaoke, efectos de sonido y marca de agua. **Tú escribes la historia en narrativa libre y eliges un diseño; Claude escribe el guion y la animación y produce el video.**

```
setup/              motor común y portable: escena por beats, voz, subtítulos, SFX, herramientas (setup/README.md)
  voces/            catálogo y muestras de voces (VOCES.md)
disenos/            estilos intercambiables: pacman, geometric_plane (disenos/README.md)
videos/<slug>/      un video = una carpeta autocontenida
plantilla-json.md   ← el bloque JSON para copiar y pegar, con todas las opciones
video.schema.json   validador de ese bloque (no se edita)
```

## 1 · Instalar (una vez por máquina)
```bash
bash setup/instalar.sh
```
Revisa ffmpeg, LaTeX y las fuentes, crea `.venv` y genera los sonidos. Requiere Linux, Python ≥ 3.11 e internet (la voz es de Microsoft). Detalles y solución de problemas en `setup/README.md`.

## 2 · Crear un video nuevo
```bash
bash setup/nuevo-video.sh caida_libre
```
Crea `videos/caida_libre/narrativa_caida_libre.md` con el bloque JSON de [`plantilla-json.md`](plantilla-json.md) ya pegado. También puedes crear la carpeta a mano (`mkdir videos/caida_libre`), crear la narrativa (`narrativa_caida_libre.md` o `narrativa-caida_libre.md`) y pegarle el bloque. Luego:

1. **Ajusta el JSON**: diseño, formato, duración, voz… Es el único lugar donde se eligen.
2. **Escribe la historia** en `narrativa_<tema>.md`, en narrativa libre: definiciones, la idea clave, el ejemplo, qué debe quedar claro. No hace falta tabla ni cuadro por cuadro: Claude la reinterpreta para un reel de 9:16.
3. **Pon las imágenes** (`.webp`, `.png`) en la misma carpeta y cítalas por nombre en la narrativa: `<img src="dibujo.webp" width="400">`.
4. **Pídele a Claude:** *"Haz el video de `videos/caida_libre`"*. Escribe `guion.md` y `escena.py` según el manual del diseño (`disenos/<diseno>/DISENO.md`), verifica y genera una vista previa.

```
videos/caida_libre/
  narrativa_caida_libre.md   ← tú: bloque JSON + la historia
  plano.webp, ...            ← tú: imágenes
  guion.md, escena.py        ← Claude
  audio/                     ← voz por beat + manifest.json (generado; va a git)
  salida/                    ← mp4, preview, subtítulos .ass, render de Manim (generado; fuera de git)
```

## 3 · El bloque JSON de configuración
Va al inicio de la narrativa. Solo `diseno` es obligatorio; lo demás toma el valor por defecto. **Cópialo de [`plantilla-json.md`](plantilla-json.md)**, que también explica cada opción. `video.schema.json` no es una plantilla: son las reglas con las que se valida el bloque.

```json
{
  "diseno": "geometric_plane",
  "formato": "9:16",
  "duracion_s": 90,
  "voz": "es-MX-DaliaNeural",
  "ritmo": "+8%",
  "logo": true,
  "subtitulos": true
}
```

| Campo | Qué hace | Por defecto |
|---|---|---|
| `diseno` | Estilo: `pacman` (noche neón con píldoras; problemas paso a paso) o `geometric_plane` (construcción geométrica con brillo, zoom y LaTeX; demostraciones) | obligatorio |
| `formato` | `9:16` vertical (reels, shorts) o `16:9` horizontal (YouTube, clase). Se elige al crear el video: cambiarlo después implica reescribir la escena | `9:16` |
| `duracion_s` | Duración objetivo en segundos (30 a 300). Claude ajusta el guion a ella; `verificar.py` avisa si la voz se aleja más de ±15 % | `90` |
| `voz` | Voz de edge-tts: ver [`setup/voces/VOCES.md`](setup/voces/VOCES.md) | `es-MX-DaliaNeural` |
| `ritmo` | Velocidad de la voz: `+0%`, `+8%`, `-5%`… | `+8%` |
| `logo` | Marca de agua `setup/motor/marca/logo.webp` | `true` |
| `subtitulos` | Subtítulos karaoke quemados, con el estilo del diseño | `true` |

Si el JSON tiene un error (diseño inexistente, campo desconocido, tipo equivocado), `verificar.py` y `producir.py` dicen exactamente qué corregir. Las opciones de la línea de órdenes (`--voz`, `--ritmo`, `--formato`, `--sin-logo`, `--sin-subtitulos`) tienen prioridad sobre el JSON.

## 4 · Marcas opcionales en la narrativa
No son necesarias, pero fijan un momento exacto. Cita la palabra tal como se dirá:

- `[sfx: ding cuando diga "siete"]`: un sonido en esa palabra (catálogo: `setup/SONIDOS.md`).
- `[efecto: sacudida cuando diga "choca"]`: un efecto visual en esa palabra.
- `[zoom: triángulo]` … `[fin zoom]`: la cámara se acerca y vuelve.
- `[pausa 1s]`: silencio para que se aprecie la animación.
- `[color: Δx=rosa, Δy=azul]`: color fijo de una magnitud en todo el video.

**Ritmo** (lo aplica Claude): momentos de 6 a 12 s con una sola idea; la animación nunca dura más que la voz; entre 8 y 12 momentos para ~1:30.

## 5 · Producir
| Paso | Orden | Resultado en `videos/<slug>/salida/` |
|---|---|---|
| Comprobar | `.venv/bin/python setup/herramientas/verificar.py` (`--rapido` sin render) | diseños, videos, JSON, guiones, sonidos |
| Vista previa (~2 min) | `.venv/bin/python setup/herramientas/producir.py <slug> --calidad preview` | `<slug>_preview.mp4` (540×960 o 960×540) |
| Final (~10 min) | `.venv/bin/python setup/herramientas/producir.py <slug> --reusar-audio` | `<slug>.mp4` (1080×1920 o 1920×1080) |
| Solo cambiar logo o subtítulos (~2 min) | `… producir.py <slug> --reusar-render` | rehace el post sobre el último render |
| Variante sin pisar el original | `… producir.py <slug> --reusar-render --sin-logo --sufijo sin_logo` | `<slug>_sin_logo.mp4` |

- `--reusar-audio` no regenera la voz. Quítalo si cambió la narración del guion o la voz (`verificar.py` avisa).
- Para cambiar de diseño o de formato, edita el JSON; la escena se reescribe con las piezas y la composición nuevas.

## 6 · Archivar y recuperar un video
Un video pesa ~100 MB en disco (sobre todo el render de Manim). Lo fuente pesa poco y vive en git; el mp4 final se guarda en una **Release** de GitHub (`video-<slug>`).

```bash
bash setup/archivo.sh lista                  # qué está en local, qué está archivado, qué tiene Release
bash setup/archivo.sh archivar <slug>        # sube los mp4 a la Release y quita la carpeta de tu disco
bash setup/archivo.sh recuperar <slug>       # trae la carpeta de git y los mp4 de la Release
```
Archivar exige que el video esté commiteado y subido. Usa `git sparse-checkout`: la carpeta sigue en el repositorio y `git status` queda limpio. Tras recuperar, puedes editar y volver a producir con `--reusar-audio` (el audio está en git).

## 7 · Git
- Repositorio: `git@github.com:teoria-medida/Video-Generator.git`. Todo va directo a `main`: `git push origin main`, sin ramas.
- Fuera de git (`.gitignore`): `.venv/`, `videos/*/salida/`, cachés de diseños, sonidos generados y las muestras de voz por video. Todo eso se regenera con `instalar.sh` o `producir.py`.
