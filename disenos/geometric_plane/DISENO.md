# Diseño «geometric_plane»

> Construcción geométrica en el plano: brillo eléctrico, zoom de cámara y tipografía LaTeX. Para demostraciones.

Extraído de `referencia/replicar_diseño.mp4`: **solo** el estilo, la paleta y los efectos, no su contenido. Los sonidos son el [catálogo común](../../setup/SONIDOS.md). Video de ejemplo: `videos/bolas_abiertas_son_abiertas`.

En una escena:
```python
from disenos.geometric_plane import EscenaGeometrica, CAPA_FINAL
from disenos.geometric_plane.componentes import Bola, Punto, Panel, ec, tex, texto, flecha, segmento, alinear_en
from disenos.geometric_plane.efectos import Laser, energia, destello, particulas, estallar, flotar
from disenos.geometric_plane.tema import AZUL, TEAL, AMBAR, DORADO, CIAN, BLANCO
```

## Formato y composición
- **9:16** (por defecto): 1080×1920, 30 fps, lienzo de 9 × 16 unidades. **16:9**: 1920×1080, lienzo de 28.4 × 16 (misma altura; ver *Composición en 16:9*).
- **Título de sección** arriba (y ≈ 6.75): serif blanco con una línea fina del color del beat. El gancho usa una **portada en versalitas** (`titulo_principal`).
- **Dibujo** al centro (y ≈ 5.5 a −1.2): vive en coordenadas del plano y la cámara se mueve sobre él.
- **Panel de ecuaciones** abajo (y ≈ −1.5 a −5.4), con pestaña ("Sea", "Lema", "p.d.").
- **Subtítulos** debajo de y = −6.1. Marca de agua arriba a la izquierda, pequeña.
- El título, el panel, la banda superior y el fondo están **fijos en pantalla** (`self.hud(mob, capa)`): el zoom no los mueve, y el dibujo ampliado pasa por debajo de ellos (z_index).

### Composición en 16:9
- Las zonas **y** no cambian (título en y ≈ 6.75, subtítulos debajo de y = -6.1).
- Usa el ancho en **dos columnas**: el dibujo a la izquierda (centro en x ≈ -7) y el panel de ecuaciones a la derecha, con `self.panel(…, x=7, y=1.0)`. El panel sube a la altura del dibujo y deja libre la franja baja.
- `self.zoom(centro, ancho)`: sin zoom, el ancho es `ANCHO_U` (28.4). Un zoom sobre una figura usa anchos de 10 a 16; por debajo de eso el HUD (título, panel) se encoge con la cámara de la misma forma que en 9:16.

## Fondo
- Pizarra azul-verdosa muy oscura con viñeta: centro `#232A31`, bordes `#11161B`.
- Cuadrícula fina uniforme cada 72 px (`#33404B`, alfa ~27 %).
- Piso de cuadrícula en perspectiva en el 30 % inferior que se desvanece hacia el horizonte.
- Reflejos muy difusos azul (izquierda) y teal (derecha), y polvo tenue. Sin luna ni estrellas.

## Paleta y significado
| Color | Hex | Uso |
|---|---|---|
| Azul eléctrico | `#4DA3FF` (núcleo `#A9DCFF`) | Objeto principal (la bola grande, su centro y su radio) |
| Teal / menta | `#5ED6B5` (núcleo `#B5F3E2`) | Objeto secundario (la bola pequeña, el punto x) |
| Cian | `#7FD3E6` | Rótulos explicativos, conjuntos auxiliares |
| Ámbar | `#F5A54A` | Lo que se construye o resalta: tramos, cuadros, láser naranja |
| Dorado | `#F4C76B` | El resultado, el punto clave, ∎, partículas finales |
| Blanco hueso | `#E9ECEF` | Ejes, puntos, texto base |
| Gris / gris-teal | `#8C97A3` / `#6F8C92` | Texto secundario, punteados de construcción |
| Coral | `#FF7A6B` | Lo que falla (contraejemplos) |
| Banda | `#3F7D8C` | Relleno translúcido de regiones |

En el guion: `azul teal cian ambar dorado blanco gris coral` (también `naranja`, `amarillo`, `rojo` y `verde` como alias).

## Geometría
- **Brillo eléctrico:** cada trazo lleva 2 o 3 copias más gruesas y transparentes detrás (`brillo`). Rellenos translúcidos (opacidad 0.12–0.2), nunca planos.
- **Bolas abiertas** (`Bola`): relleno translúcido, anillo interior tenue y **borde punteado** (la frontera no pertenece a la bola).
- **Energía** (`energia`): un filamento que tiembla sobre el borde, como las bolas "vivas" de la referencia.
- **Puntos** con halo; **flechas** finas para radios; **segmentos** punteados para distancias.
- **Rótulos** en LaTeX junto a cada figura, del color del objeto.

## Tipografía
- **LaTeX** (Computer Modern) para todas las fórmulas, coloreadas por símbolo con `ec(*trozos, mapa={"x_0": AZUL, ...})`.
- **Latin Modern Roman** para la prosa; **Latin Modern Roman Caps** en cursiva para la portada.
- **Subtítulos:** Latin Modern Roman en negrita, blanco hueso con contorno oscuro; la palabra dicha se enciende en teal.

## Dinámica y efectos
- **Construcción progresiva:** el dibujo se arma conforme avanza el razonamiento (la flecha del radio gira y va trazando el borde; las figuras crecen desde su centro).
- **Zoom de cámara** (`self.zoom(centro, ancho)`): golpe de zoom sobre el detalle y luego un encuadre de trabajo; al final, zoom hacia atrás. Lleva `whoosh`.
- **Láser** (`Laser`): línea brillante con filamento eléctrico para resaltar un tramo o barrer una región.
- **Destello** (`destello`): núcleo de luz con raya horizontal para un instante clave (tangencia, resultado).
- **Cascada** (`LaggedStart`) con `escalonado` cuando aparecen muchas figuras.
- **Ecuaciones** que se escriben línea por línea en el panel y se alinean por su relación (`alinear_en`).
- **Cierre:** estallido de partículas doradas y cian (`particulas` + `estallar`, luego `flotar`), destello y el resultado grande en dorado.

## Sonido (catálogo común)
| Momento | Sonido |
|---|---|
| Cambio de sección, zoom | `whoosh` |
| Abre un panel, crece una figura | `despliegue` |
| Aparece un punto | `pop` |
| Se escribe una fórmula | `tic` |
| Cascada de figuras | `escalonado` |
| Tangencia, resultado correcto | `ding` |
| Golpe en la palabra clave | `impacto` |
| Antes del cierre / en el cierre | `subida` → `caida` |
