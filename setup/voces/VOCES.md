# Voces

La voz la genera **edge-tts** (voces neuronales de Microsoft, gratis y con internet). Se elige en el bloque JSON de la narrativa del video:

```json
{ "diseno": "pacman", "voz": "es-MX-JorgeNeural", "ritmo": "+0%" }
```

Si no pones nada se usa `es-MX-DaliaNeural` a `+8%`, la de los videos actuales. `ritmo` acelera (`+8%`) o frena (`-5%`) la voz respecto a la velocidad normal.

## Recomendadas
| Voz | Tipo | Nota |
|---|---|---|
| `es-MX-DaliaNeural` | mujer, México | La de siempre: clara, neutra y buena con la notación |
| `es-MX-JorgeNeural` | hombre, México | La alternativa masculina natural |
| `es-US-AlonsoNeural` / `es-US-PalomaNeural` | hombre / mujer, EE. UU. (latino) | Acento neutro |
| `es-CO-GonzaloNeural` | hombre, Colombia | Cálida y pausada |
| `es-ES-AlvaroNeural` / `es-ES-XimenaNeural` | hombre / mujer, España | Si buscas acento peninsular |
| `en-US-AndrewMultilingualNeural` / `en-US-EmmaMultilingualNeural` | multilingües | Leen español con otro timbre; prueba antes de usarlas |

También hay voces en español de AR, BO, CL, CR, CU, DO, EC, GQ, GT, HN, NI, PA, PE, PR, PY, SV, UY y VE. La lista completa:

```bash
.venv/bin/edge-tts --list-voices | grep -E "^es-"
```

## Escuchar antes de elegir
`setup/voces/muestras/` ya trae un **catálogo de referencia** (va en git): 10 voces, cada una a `+0%` (`_r0.mp3`) y a `+8%` (`_r8.mp3`), leyendo el mismo fragmento. Escúchalo para comparar timbres.

Para oír las voces con el texto de **tu** video, cuando ya existe `videos/<slug>/guion.md`:

```bash
.venv/bin/python setup/herramientas/muestras_voz.py <slug>
```

Lee los beats 1 y 3 con esas mismas 10 voces y escribe los mp3 en `setup/voces/muestras/<slug>/` (las subcarpetas no van a git). Elige una, ponla en el JSON y vuelve a producir **sin** `--reusar-audio`.
