# Plantilla JSON de un video

Copia el bloque de abajo **al inicio** de tu `videos/<slug>/narrativa_<slug>.md`, incluidas las líneas ```` ```json ```` y ```` ``` ````, y cambia los valores. Solo `diseno` es obligatorio: si borras un campo, se usa su valor por defecto.

## Opciones
| Parámetro | Opciones | Por defecto | Para qué |
|---|---|---|---|
| `diseno` | `"pacman"` · `"geometric_plane"` | obligatorio | **pacman**: noche neón con píldoras de sección, ideal para problemas paso a paso (ciudad, plano, rutas). **geometric_plane**: construcción geométrica con brillo, zoom de cámara y LaTeX, ideal para demostraciones |
| `formato` | `"9:16"` · `"16:9"` | `"9:16"` | **9:16**: vertical (reels, shorts, TikTok). **16:9**: horizontal (YouTube, clase, presentación) |
| `duracion_s` | entero de `30` a `300` | `90` | Duración objetivo en segundos (`90` ≈ 1:30, `120` = 2:00). El guion se ajusta a ella |
| `voz` | `"es-MX-DaliaNeural"` · `"es-MX-JorgeNeural"` · `"es-US-AlonsoNeural"` · `"es-US-PalomaNeural"` · `"es-CO-GonzaloNeural"` · `"es-ES-AlvaroNeural"` · [más](setup/voces/VOCES.md) | `"es-MX-DaliaNeural"` | Quién narra. Escucha las muestras en `setup/voces/muestras/` |
| `ritmo` | `"+0%"` · `"+8%"` · `"-5%"`… (de `-99%` a `+99%`) | `"+8%"` | Velocidad de la voz respecto a la normal |
| `logo` | `true` · `false` | `true` | Marca de agua (`setup/motor/marca/logo.webp`) |
| `subtitulos` | `true` · `false` | `true` | Subtítulos karaoke quemados en el video |

## Bloque para pegar
```json
{
  "diseno": "pacman",
  "formato": "9:16",
  "duracion_s": 90,
  "voz": "es-MX-DaliaNeural",
  "ritmo": "+8%",
  "logo": true,
  "subtitulos": true
}
```

## Notas
- Los valores de texto van entre comillas (`"pacman"`) y los booleanos sin ellas (`true`). No pongas coma después del último campo.
- Si algo está mal escrito, `verificar.py` y `producir.py` te dicen qué corregir.
- `video.schema.json` **no es una plantilla**: es el validador, las reglas con las que se revisa este bloque. No hace falta tocarlo.
- `bash setup/nuevo-video.sh <slug>` crea la carpeta con este mismo bloque ya pegado en la narrativa.
