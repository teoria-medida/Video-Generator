# Bolas abiertas y conjuntos abiertos

Formato: cada beat empieza con `## <n> | <PÍLDORA> | <color>`.
Las líneas normales son la narración y las que empiezan con `>` describen lo visual (no se leen en voz alta).

## 1 | ¿UNA BOLA ES REDONDA? | cian
¿Una bola siempre es redonda? Depende de cómo midas la distancia. Hoy: bolas abiertas y conjuntos abiertos.
> Círculo neón que se transforma en cuadrado y en rombo. Título "BOLAS ABIERTAS".

## 2 | BOLA ABIERTA | cian
En un espacio métrico con distancia d, la bola abierta de centro x cero y radio r reúne los puntos a distancia menor que r. El borde queda fuera.
> Centro x0, radio r, disco con borde punteado. Puntos dentro en verde, fuera en rojo, un punto hueco en el borde. B_r(x0) = {x : d(x,x0) < r}.

## 3 | CON UNA NORMA | azul
Si la distancia viene de una norma, basta conocer la bola centrada en el origen: cualquier otra es esa misma bola, trasladada por x cero.
> Ejes, B_r(0) en el origen, vector x0 y la copia que se traslada. B_r(x0) = x0 + B_r(0).

## 4 | MÉTRICA DISCRETA | morado
Con la métrica discreta, dos puntos distintos siempre están a distancia uno. Si el radio es a lo más uno, la bola es solo su centro. Si es mayor que uno, es todo el espacio.
> Puntos sueltos; líneas con "1". r ≤ 1: anillo solo en x0. r > 1: un marco encierra todo, B_r(x0) = X.

## 5 | NORMAS p | naranja
En el plano con la norma p, la bola unitaria cambia de forma. Con p igual a uno es un rombo; con p igual a dos, un círculo; y con p infinito, un cuadrado.
> Rombo rosa, círculo verde, cuadrado naranja anidados; curva amarilla que barre p de 1 a 12. Fórmula de la norma p.

## 6 | BOLAS DE FUNCIONES | teal
¿Y si los puntos son funciones? Con la norma uniforme, f está en la bola de f cero si su gráfica cabe completa en una franja de radio r alrededor de f cero.
> Gráfica de f0, franja f0 ± r, f dentro con ✓. ‖f − f0‖∞ < r y |f(x) − f0(x)| < r para todo x.

## 7 | ¿Y SI SE SALE? | rojo
Pero si la gráfica se escapa de la franja, aunque sea en un solo punto, f ya no está en la bola.
> f se deforma con un pico que cruza la franja: rojo, ✗ y sacudida.

## 8 | CONJUNTO ABIERTO | morado
Ahora sí, los conjuntos abiertos. U es abierto si alrededor de cada uno de sus puntos cabe una bola completa dentro de U. Cerca del borde, el radio se achica.
> Mancha U con borde punteado; puntos con su bola dentro. Un punto viaja al borde y su bola se encoge.

## 9 | (a, b) ES ABIERTO | verde
En la recta real, el intervalo abierto de a a b es abierto: para cada x, tomamos como radio la menor distancia a los extremos, y la bola queda adentro.
> Recta con (a, b); cotas x − a y b − x; bola amarilla adentro que acompaña a x. r = min{x − a, b − x}.

## 10 | ¿Y (a, b]? | rojo
Pero si incluimos el extremo b, falla. Toda bola centrada en b, por pequeña que sea, se sale del intervalo. Así que este intervalo no es abierto.
> b se rellena; bolas cada vez más chicas en b con su parte exterior en rojo. ∀r > 0, B_r(b) ⊄ (a, b].

## 11 | LA MÉTRICA DECIDE | amarillo
El vacío y el espacio completo siempre son abiertos. Lo demás lo decide la métrica: con la métrica discreta, todo conjunto es abierto, porque la bola de radio un medio es solo el punto.
> Tarjetas ∅ y X con ✓. Puntos sueltos, un subconjunto con bolitas. B_{1/2}(p) = {p} ⊆ U.

## 12 | RETO | amarillo
Reto: en el plano, ¿es abierto el semiplano y mayor que cero? ¿Y un solo punto, con la distancia usual? Te leo en los comentarios.
> Semiplano sombreado con borde punteado y un punto aislado. Panel de reto con dos preguntas y "?".
