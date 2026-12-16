# Taxista vs. euclidiana

Formato: cada beat empieza con `## <n> | <PÍLDORA> | <color>`.
Las líneas normales son la narración y las que empiezan con `>` describen lo visual (no se leen en voz alta).

## 1 | DRON VS TAXI | cian
Un dron y un taxi salen de la misma esquina y van al mismo destino. ¿Quién recorre menos?
> Ciudad nocturna vista desde arriba: las cuadras neón se encienden en cascada. Aparecen el dron y el taxi en A.

## 2 | LA CIUDAD EN UN PLANO | azul
Pongamos la ciudad en un plano. A está en cero, cero; el destino B, en cuatro, tres. Cada cuadra mide uno.
> Se dibujan los ejes sobre las calles. Etiquetas A (0, 0) y B (4, 3). Una cuadra se resalta con la cota "1".

## 3 | DISTANCIA EUCLIDIANA | verde
El dron vuela en línea recta. Avanza cuatro y sube tres: por Pitágoras, raíz de cuatro al cuadrado más tres al cuadrado, igual a cinco.
> El dron recorre la diagonal dejando una estela. Aparecen las cotas Δx = 4 y Δy = 3 formando el triángulo. Abajo: d_E = √(4² + 3²) = 5.

## 4 | ¿Y EL TAXI? | rojo
Pero el taxi no atraviesa edificios. Si intenta la recta, choca con la primera cuadra.
> El taxi sigue la diagonal, choca: destello rojo, ✗ y sacudida de cámara.

## 5 | DISTANCIA DEL TAXISTA | naranja
Tiene que ir por las calles: cuatro a la derecha y tres hacia arriba. Cuatro más tres, siete. Esto es la métrica del taxista: sumamos las diferencias en valor absoluto.
> Ruta en L por las calles con contador. Cotas 4 y 3. Abajo: d_T = |Δx| + |Δy| = 4 + 3 = 7.

## 6 | ¿Y SI ZIGZAGUEA? | morado
¿Y si el taxi zigzaguea? Mientras nunca retroceda, cualquier ruta mide exactamente siete.
> Tres taxis salen a la vez por rutas en escalera de distinto color, cada uno con su contador; los tres llegan con 7 ✓.

## 7 | COMPARACIÓN | cian
Comparemos: el dron, cinco; el taxi, siete. La recta nunca es más larga que el camino por las calles.
> Barras 5 y 7 creciendo. Abajo: d_E ≤ d_T. Panel de zoom sobre el triángulo.

## 8 | ¿CÓMO SE VE UN CÍRCULO? | verde
Ahora lo más sorprendente. Marquemos los puntos a distancia dos de un punto P. Con la regla del dron, forman un círculo.
> Se limpia la ruta. Aparece P (2, 2). Un radio gira y traza el círculo verde.

## 9 | UN CÍRCULO… CUADRADO | naranja
Con la regla del taxi, forman un rombo. ¡En la métrica del taxista, los círculos son cuadrados!
> Se encienden las esquinas a distancia 2 en taxi y se unen en un rombo naranja; el círculo se transforma en el rombo y vuelve, con pulso de brillo.

## 10 | RETO | amarillo
Reto: ¿cuántas rutas distintas de longitud siete tiene el taxi para ir de A a B? Déjalo en los comentarios.
> Tarjeta del reto como en la referencia: A (0, 0), B (4, 3), "solo calles, sin retroceder". Rutas fantasma parpadeando.
