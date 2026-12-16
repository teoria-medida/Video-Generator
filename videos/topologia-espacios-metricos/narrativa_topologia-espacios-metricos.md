```json
{
  "diseno": "pacman",
  "formato": "9:16",
  "duracion_s": 120,
  "voz": "es-MX-DaliaNeural",
  "ritmo": "+8%",
  "logo": true,
  "subtitulos": true
}
```

# Generación de video mp4

Explora el directorio `docs` en el hay una secuencia de pasos para generar videos. De ese directorio, solo vas extraer la infraestructura para ejecutar el siguiente video, librerira, dependencias, venv, etc, Par la generación de este video no recibes ni una tabla, diagramas, detalles, solo la narrativa de alto nivel.

Vas a crear un vieo con los siguientes conceptos:

---

## Guion en formato narrativa, no literal.

## 6.2 Definición

Sea $(X,d)$ un espacio métrico. Una bola abierta de radio $r > 0$ y centrada en $x_0 \in X$ se define como el conjunto

$$B_r(x_0)=\{x \in X: d(x,x_0) < r\}$$

Si el espacio métrico proviene de un espacio vectorial normado $(V, \|\cdot\|)$, las bolas son

$$B_r(x_0)=\{x \in V:\;\|x-x_0\|<r\}$$

Gracias a la estructura de espacio vectorial, podemos expresar

$$
\begin{aligned}
B_r(x_0)&=x_0+B_r(0)  \\
&=\{x_0 + w \; : \; w \in B_r(0)\}
\end{aligned}
$$

<br>

<p align="center">
  <img src="B_r_esp_normado.webp" alt="Descripción" width="550">
</p>

<br>

### Ejempos de diferentes bolas dependiendo la métrica

1. La métrica discreta

    Recordamos que, para un conjunto cualquiera $X \neq \emptyset$, la métrica discreta en $X$ se define por

    $$
    d(x,y)=
    \begin{cases}
    0, & x=y,\\
    1, & x\ne y.
    \end{cases}
    $$

    - $r \in (0,1]$:

        $$B_r(x_0)=\{x_0\}$$

    - $r \in (1,\infty]$:

        $$B_r(x_0)=X$$

2. La familia de normas-$p$

    En el espacio vectorial normado $(\mathbb{R}^n, \|\cdot\|_p)$, con $p \in [1,\infty]$, la forma de la bola depende del parámetro $p$. La siguiente figura abajo muestra algunas bolas en $\mathbb{R}^2$, centradas en el origen.

<br>

  <p align="center">
  <img src="norma-p.webp" alt="Descripción" width="480">
  </p>

<br>

3. La norma uniforme o infinito

    Sea $X \neq \emptyset$ un conjunto cualquiera y considera el espacio vectorial normado de las funciones con valores reales, acotadas en $X$ y con la norma uniforme (o norma infinito), denotado $(\mathcal{B}(X), \|\cdot\|_\infty)$.

    Dibujar bolas abiertas en $(\mathcal{B}(X), \|\cdot\|_\infty)$ no es tan directo, pero tenemos cierta ayuda visual. En este caso una bola abierta es

    $$B_r(f_0)=\{f \in \mathcal{B}(X) : \|f-f_0\|_\infty < r\}$$

    donde $f, f_0$ son funciones acotadas sobre $X$ con valores reales. En el análisis de los límites en la norma uniforme notamos que la expresión $\|f-f_0\|_\infty < r$ implica

    $$|f(x)-f_0(x)| < r, \quad \text{para toda } x \in X$$

    En términos de las gráficas de $f$ y $f_0$ quiere decir que la gráfica de $f$ está encerrada en una franja de radio $r>0$ centrada en $f_0$. Por lo tanto podemos "dibujar" las bolas $B_r(f_0)$ como


  <p align="center">
  <img src="norma_uniforme.webp" alt="Descripción" width="550">
  </p>


$\left(C[a,b],\|\cdot\|\right)$, norma uniforme

$$\|f\|_{[a,b]}=\sup_{t \in [a,b]}\{|f(t)|\}$$

$$B_r(f_0)=\{f\;:\;\|f-f_0\|_{[a,b]}<r\}$$

$$\|f-f_0\|_[a,b]=max_{t \in [a,b]}\{|f(t)-f_0(t)|\}<r \iff f_0(t)-r<f(t)<f_0(t)+r$$

---

## 6.3 Definición

$(X,d)$ espacio metrico. $U \subseteq X$ es abierto si

$$\forall \; p \in U \; \exists \; r>0\;\text{tal que}\;B_r(p) \subseteq U$$

<br>

<p align="center">
<img src="abierto.webp" alt="Descripción" width="550">
</p>

<br>

Notas:

1. Dado $x \in U$ el radio $r$ que cumple $B_r(x) \subseteq U$ usualmente depende de $x$.
2. El cuantificador «$\forall$» es importante. Si existe algún punto $x \in U$ para el cual no se pueda encontrar $r>0$ que satisfaga $B_r(x) \subseteq U,\;$ entonces el conjunto no es abierto.

<br>

- En $\;(\mathbb{R},|\cdot|),\;(a,b)$ son subconjuntos abiertos 

    $$\forall \; x \in (a,b), \; \text{si tomamos,} \; r = \min\{x-a,b-x\}\; \implies \; B_r(x) \subseteq (a,b)$$

<br>

<p align="center">
<img src="intervalo.webp" alt="Descripción" width="550">
</p>

<br>

- El intervalo $(a,b]$ no es abierto ya que, para el elemento $b \in (a,b]$, simpre se tiene que, sin importar que radio $r > 0$ que se tome, 

    $$\left(B_r(b) \cap (a,b]^c\right) \neq \emptyset$$

    $$\implies \, \forall \; r > 0, \; B_r(b) \nsubseteq (a,b]$$

<br>

<p align="center">
<img src="no_contenido.webp" alt="Descripción" width="550">
</p>

<br>

- $\empty \; \land X\;$ son abiertos. Para cualquier otro conjunto la métrica $d$ «decide» si es abierto o no.

---

El bloque anterior no es un guion literal que tengas que seguir explicitamente, debes de extraer la narrativa, crear tu propio guion para adaptarlo a un video con formato 9:16
