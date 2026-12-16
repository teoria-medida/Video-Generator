# Diseño «pacman»

> Noche neón: píldoras de sección, ciudad y plano con brillo, DejaVu Sans Bold. Para resolver problemas paso a paso.

Es el lenguaje visual de `dron-ruta-mas-corta.mp4` y del ejemplo `ejemplo/taxista-vs-euclidiana`. Todo lo que sigue ya está en `disenos/pacman/` (`tema.py`, `fondo.py`, `componentes.py`, `EscenaPacman` en `__init__.py`) y se aplica solo. Videos con este diseño: `videos/topologia-espacios-metricos`.

En una escena: `from disenos.pacman import EscenaPacman` · `from disenos.pacman.componentes import Panel, Punto, ecuacion, neon, texto` · `from disenos.pacman.tema import CIAN, VERDE, Y_ECUACIONES`.

## Formato y composición
- **9:16** (por defecto): 1080×1920, 30 fps, lienzo de 9 × 16 unidades. **16:9**: 1920×1080, lienzo de 28.4 × 16 (misma altura; ver *Composición en 16:9*).
- **Franja superior (y de 5.9 a -1.6):** el dibujo del problema (ciudad, plano, figura), con la píldora de sección arriba.
- **Franja media (y de -2.9 a -5.2):** las ecuaciones, que aparecen término a término, y una píldora inferior opcional con la conclusión.
- **Franja baja (y < -6.1):** solo los subtítulos.
- **Esquinas superiores:** marca de agua a la izquierda (12 % del ancho, 85 % de opacidad) y luna a la derecha, a la misma altura.
- Una sola idea en pantalla a la vez: lo viejo se atenúa (opacidad de 0.3 a 0.4) o se va con un desvanecimiento hacia abajo.

### Composición en 16:9
- Las zonas **y** no cambian: píldora arriba (y = 5.9), dibujo, ecuaciones y la franja de subtítulos (y < -6.1).
- El ancho crece a x ∈ [-14.2, 14.2]. Usa **dos columnas**: el dibujo del problema a la izquierda (x ≈ -7) y las ecuaciones y conclusiones a la derecha (x ≈ +7), las dos a la altura del dibujo (y de 4.5 a -4.5). La píldora queda centrada.
- No estires figuras al ancho: una ciudad o un plano se ve mejor de 9 a 12 unidades de ancho, con aire alrededor.

## Fondo
- Degradado de azul casi negro: `#060816` → `#090B19`.
- **Cuadrícula** tenue cada 60 px (`#1A2244`, alfa de ~20 %).
- **Bokeh:** 3 o 4 círculos grandes muy difuminados en morado `#1E1A3C`, teal `#0F2A38` y granate `#22142A`.
- **Estrellas** pequeñas en la mitad superior y **luna** con halo arriba a la derecha.
- Se genera una vez como imagen fija, así que no hace más lento el render.

## Paleta y significado
Cada magnitud conserva su color durante todo el video. Ese color se usa en la etiqueta, la cota, la ecuación y la figura.

| Color | Hex | Uso típico |
|---|---|---|
| Cian | `#22D3EE` | Títulos de pregunta, ángulos, dron |
| Azul | `#5B8CFF` | Punto de partida A, Δy |
| Teal | `#2DD4BF` | Destino B |
| Verde | `#3EF0A0` | Resultado correcto, ✓, distancia euclidiana |
| Rojo | `#F2626A` | Error, obstáculo, ✗, choque |
| Naranja | `#FF993D` | Pendiente, segunda métrica, conclusión |
| Morado | `#9B7FFF` | Segundo tramo, punto auxiliar P |
| Amarillo | `#FACC15` | Reto, valores clave, unidad |
| Rosa | `#F472B6` | Δx |
| Blanco | `#F1F5F9` | Texto base, coordenadas |
| Gris | `#8A94AD` | Texto secundario, números de los ejes |

## Geometría
- **Contornos neón:** trazo de 2.5 a 6 px con un brillo detrás formado por 2 o 3 copias más gruesas y transparentes. Los rellenos son oscuros (`#141B3A`), nunca planos ni brillantes.
- **Edificios y cuadras** con "ventanas" en `#987A40`, algunas encendidas, y bordes de acento variados (azul, morado, teal).
- **Puntos** blancos o de color con halo, y **etiquetas** `A (0, 15)`: la letra en color y las coordenadas en blanco sobre un fondo oscuro tenue.
- **Cotas** punteadas con su valor (`24 m`, `4`) en el color de la magnitud.
- **Ángulos** con arco y valor (`42°`), en cian.
- Figuras limpias y bien definidas: rectas, rutas en L o en escalera, triángulos rectángulos, círculos y rombos. Nada a mano alzada.
- Íconos simples hechos con figuras básicas, como el dron, el taxi o la bandera de destino.

## Paneles y recuadros
- **Píldora de sección:** caja redondeada oscura con borde y texto del mismo color, en mayúsculas. Es una pregunta o un paso del problema: `¿PUEDE PASAR SIN CHOCAR?`, `MARGEN DE SEGURIDAD`. Cambia en cada momento y entra con un pequeño rebote.
- **Píldora inferior:** la conclusión o regla del momento, como `COMPROBAR QUE FUNCIONA` o `¡LOS CÍRCULOS SON CUADRADOS!`.
- **Panel de zoom:** recuadro con título `ZOOM · …` que amplía un detalle (1 m de pendiente, el borde de un edificio). En rojo si muestra un error y en verde si muestra la solución.
- **Tarjeta de reto:** panel amarillo con los datos (puntos, obstáculos, márgenes), las preguntas numeradas y un "?" grande.
- **Tarjeta de comparación:** dos elementos frente a frente ("DRON VS TAXI") o barras proporcionales.

## Tipografía
- **DejaVu Sans Bold** para títulos, etiquetas y subtítulos.
- **LaTeX** (Computer Modern) para las ecuaciones, con color por término: `Δy = 39 − 15 = 24`, con cada número en el color de su magnitud y el resultado en verde.
- **Subtítulos:** blancos con contorno oscuro. La palabra que se dice se ilumina en cian (estilo karaoke) y aparecen en bloques de 2 a 4 palabras.

## Dinámica y efectos
- **Entrada en cascada:** la escena se arma de golpe con elementos que aparecen escalonados desde el centro (`LaggedStart`).
- **Trazo sincronizado:** la línea se dibuja mientras el objeto (dron, taxi) la recorre, con su contador de distancia en vivo.
- **Escritura progresiva** de cada ecuación, término a término, con transformación al resultado (`= 5`).
- **Énfasis:** destello radial (`Flash`) en el resultado, resaltado o circunscrito en la ecuación clave, y pulso de escala en las píldoras.
- **Error:** borde rojo, ✗, destello rojo y **sacudida de cámara**. Después el objeto retrocede.
- **Acierto:** ✓ verde animado y destello verde en el destino.
- **Variantes simultáneas:** varios objetos de colores distintos recorriendo rutas paralelas a la vez.
- **Transformación entre figuras** (círculo → rombo, recta → ruta), que es el momento "wow".
- **Zoom** de cámara o panel de zoom sobre el detalle que se explica.
- **Cada efecto visual fuerte lleva su sonido.** Ver el [catálogo](../../setup/SONIDOS.md).

## Estructura narrativa
1. **Gancho:** una pregunta concreta y visual ("¿Puede pasar sin chocar?", "¿Quién recorre menos?").
2. **Planteamiento:** el escenario en un plano, con puntos y coordenadas.
3. **Intento ingenuo:** la solución obvia (la línea recta).
4. **Falla:** se muestra por qué no funciona (choque, 31 m > 30 m).
5. **Corrección:** margen, desvío, cambio de trayectoria o regla nueva.
6. **Cálculo** paso a paso, con ecuaciones de colores.
7. **Comprobación:** ✓ y la ruta completa.
8. **Comparación:** cuánto cuesta la solución contra la ideal (40.32 contra 40 m, 7 contra 5).
9. **Idea sorprendente o generalización** (opcional): "los círculos son cuadrados".
10. **Reto:** un nivel 2 con datos y preguntas para comentar.
