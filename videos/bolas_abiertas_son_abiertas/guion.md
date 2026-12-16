# Una bola abierta es abierta

Formato: cada beat empieza con `## <n> | <TÍTULO> | <color>`.
Las líneas normales son la narración y las que empiezan con `>` describen lo visual (no se leen en voz alta).
Colores con significado: azul = B_r(x0), x0 y r · teal = B_s(x) y x · ámbar = s, lo que se construye · dorado = y y el resultado.

## 1 | Una bola abierta, ¿es abierta? | dorado
Una bola abierta… ¿es un conjunto abierto? Suena redundante, pero no es obvio: hay que demostrarlo. Vamos a construir la prueba, paso a paso.
> Portada en versalitas. Una bola azul con energía eléctrica sobre la pizarra y un "?" dorado que late.

## 2 | La bola abierta | azul
En un espacio métrico, la bola abierta de centro x cero y radio r reúne los puntos que están a distancia menor que r de x cero. El borde no entra; por eso va punteado.
> Aparece x0; una flecha r gira y va trazando el borde punteado. Panel: B_r(x0) = {x ∈ X : d(x, x0) < r}.

## 3 | Conjunto abierto | teal
Y un conjunto U es abierto si, para cada uno de sus puntos, existe un radio positivo con el que la bola queda completa dentro de U.
> Mancha U con borde punteado; en varios puntos brotan bolitas teal (escalonado), más chicas cerca del borde. Panel: ∀p ∈ U ∃r > 0 : B_r(p) ⊆ U.

## 4 | El lema | ambar
El lema dice: si X es un espacio métrico, x cero está en X y r es mayor que cero, entonces la bola de centro x cero y radio r es un subconjunto abierto de X.
> Vuelve la bola azul. Panel "Lema" con el enunciado; golpe en "abierto".

## 5 | Sea x en la bola | teal
Sea x cualquier punto de la bola. Por demostrar: existe un radio s, mayor que cero, tal que la bola de centro x y radio s cabe dentro de la bola grande.
> Aparece x; zoom de cámara hacia x. Panel "Sea": x ∈ B_r(x0); p.d. ∃ s > 0, B_s(x) ⊆ B_r(x0).

## 6 | El radio que sobra | ambar
¿Qué radio elegimos? Lo que le falta a x para llegar al borde: s igual a r menos la distancia de x a x cero. Como x está dentro, esa distancia es menor que r, así que s es positivo.
> Segmento x0–x con d(x, x0); el tramo ámbar de x al borde es s (láser). s := r − d(x, x0); x ∈ B_r(x0) ⟹ d(x, x0) < r ⟹ 0 < s.

## 7 | La bola pequeña | teal
Con ese radio dibujamos la bola de centro x y radio s. Toca el borde por dentro, pero no lo cruza. Falta probar que cabe completa.
> La bola teal crece desde x hasta tocar el borde azul por dentro. Panel: p.d. B_s(x) ⊆ B_r(x0).

## 8 | Sea y en la bola pequeña | dorado
Tomemos cualquier punto y de la bola pequeña. Su distancia a x es menor que s, que a su vez es r menos la distancia de x a x cero.
> Aparece y (dorado) dentro de B_s(x); segmento y–x. d(y, x) < s = r − d(x, x0).

## 9 | Desigualdad del triángulo | ambar
Ahora, la desigualdad del triángulo: la distancia de y a x cero es a lo más la de y a x, más la de x a x cero. Eso es menor que s más esa distancia, que da exactamente r.
> Triángulo y–x–x0 iluminado con láser. Cadena línea por línea: d(y, x0) ≤ d(y, x) + d(x, x0) < s + d(x, x0) = r. Golpe en "r".

## 10 | Por lo tanto | dorado
Por lo tanto, y está en la bola grande. Como y era cualquiera, la bola pequeña cabe completa. Y como x también, toda bola abierta es un conjunto abierto.
> ∴ y ∈ B_r(x0). Zoom hacia atrás; bolitas teal brotan en muchos puntos. Estallido dorado: "B_r(x0) es abierto ∎".
