```json
{
  "diseno": "geometric_plane",
  "formato": "9:16",
  "duracion_s": 105,
  "voz": "es-MX-DaliaNeural",
  "ritmo": "+8%",
  "logo": true,
  "subtitulos": true
}
```

# Guion demostración de que una bola abierta es abierta

La narrativa del video, voz, texto leido, ensamble es libre, yo te comparto una historia base, pero tu la optimizas con tu razonamiento y tus herramientas.

## Guion propuesto

Ya sabemos que es una bola abierta

Sea $(X,d)$ un espacio métrico. Una bola abierta de radio $r > 0$ y centrada en $x_0 \in X$ se define como el conjunto

$$B_r(x_0)=\{x \in X: d(x,x_0) < r\}$$

<p align="center">
  <img src="bola_abierta.webp" alt="Descripción" width="300">
</p>

Tambien que es un conjuto abierto

$(X,d)$ espacio metrico. $U \subseteq X$ es abierto si

$$\forall \; p \in U \; \exists \; r>0\;\text{tal que}\;B_r(p) \subseteq U$$

Ahora vamos a probar que una bola abierta es abierto. Y si aunque suene redunte esta prueba es legitima y sirve como primer ejemplo para saber cuando $X$ es abierto

Iniciemos enunciado el Lema.

$(X,d)$ espacio métrico, $x_0 \in X\;\text{y}\; r>0$

$$\implies \; \forall \; B_r(x_0) \text{ es un subconjunto abierto de } X$$

i.e., tiene que cumplier la definición de abierto que ya enunciamos, todo conjunto abierto $X$ permite que para cualquier $x_0 \in X$, exista un r > 0 con una bola de radio $r$ contenida en el conjunto y centro en $x_0$

---

**Importante**: El efecto visual relevante en este reel es la contrucción del dibujo basado en los pasos de la demostración, los efectors de zoom, con efectos de audio y transiciones debes ser atractivas. En la siguiente imagen estan todos los elementos, pero tu en el video los debes ir construyendo conforme avanza la demostración.

<p align="center">
<img src="B_r_es_abierto.webp" alt="Descripción" width="550">
</p>

---

**Demostración**

Sea $x \in B_r(x_0)$

$\text{p.d.} \; \exists \; s > 0 \; \text{tal que} \; B_s(x) \subseteq B_r(x_0)$

Sea $s:=r-d(x,x_0)$

$$
\begin{aligned}
x \in B_r(x_0) &\implies d(x,x_0)<r \\
&\implies 0<r-d(x,x_0) = s
\end{aligned}
$$

$\text{p.d} \; B_s(x) \subseteq B_r(x_0)$

Sea $y \in B_s(x)$

$$
\begin{aligned}
\implies \; d(y,x) &< s \\
&= r - d(x,x_0)
\end{aligned}
$$

$$
\begin{aligned}
    \implies \; d(y,x_0) &\leq d(y,x) + d(x,x_0) \\
    &< s + d(x,x_0) \\
    &= \big(r - d(x,x_0)\big) + d(x,x_0) \\
    &= r
\end{aligned}
$$

$$\therefore \; y \in B_r(x_0) \; \blacksquare .$$
