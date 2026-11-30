---
title: "Detección automática de equipo de protección personal en obras de construcción mediante visión artificial"
lang: es
---

<div class="portada">
<p class="materia">IN1042 · Aprendizaje Automático III · Grupo A7</p>
<h1 class="titulo">Detección automática de equipo de protección personal en obras de construcción mediante visión artificial</h1>
<p class="subtitulo">Proyecto integrador · Entrega final (Avance 3)</p>
<div class="equipo">
<p><b>Equipo 7</b></p>
<p>Edgar Ivan Galvez Ortega</p>
<p>Santiago Romo Rubio</p>
</div>
<p class="datos">Profesor: Dr. Arturo Navarro Saucedo<br>Universidad Iberoamericana · Otoño 2026<br>1 de diciembre de 2026</p>
<p class="datos">Repositorio: <a href="https://github.com/SantRR/aa3-proyecto-final-equipo-7">https://github.com/SantRR/aa3-proyecto-final-equipo-7</a></p>
</div>

<div class="resumen">

## Resumen {.unnumbered .unlisted}

La verificación del uso de casco y chaleco en las obras de construcción suele ser manual e intermitente, en un sector que en México registró 44,474 riesgos de trabajo y 140 defunciones en 2024. Este trabajo presenta un sistema que, a partir de una fotografía de la obra, detecta al personal y su equipo de protección personal (EPP), asigna un nivel de riesgo mediante reglas explícitas y redacta un aviso breve en español para el supervisor de seguridad. El sistema tiene tres módulos: (1) un detector YOLOv8s ajustado por *fine-tuning* sobre 2,801 imágenes y diez clases, (2) un adaptador LoRA sobre Qwen2.5-0.5B-Instruct que convierte el resultado del detector en el aviso, con un validador que solo entrega redacciones correctas, y (3) una búsqueda de hiperparámetros con Optuna para continuar el ajuste del detector, comparada contra un control que solo agrega épocas. En las 82 imágenes de prueba, que se usaron una sola vez, el detector del Avance 2 alcanzó un mAP@0.5 de 0.820 y un mAP@0.5:0.95 de 0.524, contra 0.723 de mAP reportado por Nath et al. (2020) en otro conjunto de datos; la búsqueda con Optuna empató con ese detector (0.5245), mientras que el control que solo agregaba 10 épocas empeoró a 0.510. El adaptador produjo avisos completamente fieles al resultado del detector en el 98 % de las imágenes reales de prueba y en el 80 % de 30 casos difíciles, contra un máximo de 7 % del mismo modelo solo con instrucciones. La principal limitación es el recall de la clase «sin casco» (0.61), por lo que el aviso es una alerta para revisión humana y no un dictamen. Se incluye una aplicación de demostración en Gradio.

**Palabras clave:** equipo de protección personal, detección de objetos, YOLOv8, LoRA, optimización de hiperparámetros.

</div>

<div class="indice">

## Índice {.unnumbered .unlisted}

«TOC»

</div>

# Introducción

## La problemática y su contexto

La construcción es una de las actividades con mayor riesgo laboral en México y en el mundo. De acuerdo con datos del Instituto Mexicano del Seguro Social reportados por Zavala (2026), en 2024 el sector registró 44,474 riesgos de trabajo, de los cuales 37,864 fueron accidentes de trabajo, y 140 defunciones; entre 2020 y 2024 se acumularon 783 muertes, con un máximo de 219 en 2023. La construcción ocupa el cuarto lugar nacional en riesgos de trabajo, solo detrás de la manufactura, el comercio y los servicios. A escala global, la Organización Internacional del Trabajo estima al menos 60,000 accidentes mortales al año en obras de construcción, uno de cada seis accidentes laborales mortales (Organización Internacional del Trabajo [OIT], 2005).

Una parte de ese riesgo depende de algo tan simple como que cada trabajador porte su EPP. La NOM-031-STPS-2011 obliga al patrón a proporcionar el EPP básico según el puesto y, en su numeral 5.10, a supervisar que los trabajadores lo porten; en obras medianas y grandes incluso los visitantes deben usar al menos casco (Secretaría del Trabajo y Previsión Social [STPS], 2011). La selección, el uso y el manejo del EPP se regulan además en la NOM-017-STPS-2024, vigente desde septiembre de 2025 (STPS, 2025), y la Ley Federal del Trabajo prevé multas de 250 a 5,000 UMA al patrón que no observe las normas de seguridad e higiene (Ley Federal del Trabajo, 1970, art. 994, fr. V).

En la práctica, esa supervisión es manual, intermitente y depende de la atención de una persona que debe vigilar a decenas de trabajadores en un área amplia. Una omisión puede pasar inadvertida justo en el momento de mayor riesgo, por ejemplo, cuando un trabajador sin casco se acerca a maquinaria en operación. El problema afecta directamente a los trabajadores de obra, mayoritariamente hombres (33,450 de los 37,864 accidentes de 2024; Zavala, 2026), a las empresas constructoras, que enfrentan paros, incapacidades y responsabilidad legal, y a los supervisores de seguridad.

## Objetivos

**Objetivo general.** Desarrollar un sistema que, a partir de una imagen de una obra, verifique el uso de casco y chaleco de seguridad y entregue al supervisor una alerta breve, comprobable y en español, que le ayude a priorizar su revisión.

**Objetivos específicos.**

1. Ajustar un detector de objetos de una sola etapa que localice a las personas, su EPP y la ausencia de este, además del contexto de riesgo (maquinaria y vehículos), y medir su desempeño por clase en datos no vistos.
2. Traducir las detecciones a un resumen por imagen con un nivel de riesgo definido por reglas explícitas y auditables.
3. Ajustar un modelo de lenguaje pequeño y local que redacte el aviso a partir de ese resumen, compararlo con el mismo modelo solo con instrucciones y garantizar que ningún aviso incorrecto llegue al supervisor.
4. Optimizar los hiperparámetros del detector con Optuna y determinar, con un control, si la búsqueda aporta algo más que entrenar más épocas.
5. Entregar una aplicación de demostración que ejecute el sistema completo.

## Propuesta de solución

El sistema recibe una fotografía o un cuadro de video de la obra. Un detector YOLOv8s ajustado localiza diez clases (personas, cascos, chalecos, cubrebocas, sus ausencias, conos, maquinaria y vehículos). Con esas detecciones se construye un JSON con los conteos y un nivel de riesgo (BAJO, REVISAR, MEDIO o ALTO) que deciden reglas, no un modelo. Un adaptador LoRA sobre Qwen2.5-0.5B-Instruct convierte ese JSON en un aviso en español, y un validador solo lo entrega si es idéntico a una de las redacciones correctas para ese JSON; si no, entrega una plantilla determinista. Todo corre de forma local, sin enviar imágenes de la obra a servicios externos.

## Organización del documento

La sección 2 revisa los trabajos que atacan el mismo problema y los compara con esta solución. La sección 3 explica las técnicas utilizadas. La sección 4 describe el producto, su arquitectura y su interfaz. La sección 5 detalla los datos, los modelos, el entrenamiento y el protocolo de evaluación, y la sección 6 presenta los resultados con su análisis de errores. Las secciones 7 y 8 discuten los resultados, las limitaciones y los aspectos éticos, y la sección 9 concluye. El Anexo A contiene la infografía del proyecto.

# Estado del arte y trabajos relacionados

La verificación automática del EPP con visión por computadora es un problema activo en la literatura de ingeniería de la construcción desde que las redes convolucionales permitieron detectar objetos pequeños en escenas complejas. Los trabajos se distinguen por qué EPP detectan, si detectan su ausencia de forma directa o la infieren, la arquitectura del detector y los datos con los que se evalúan.

**Detección de la ausencia de casco.** Fang et al. (2018) abordaron la detección de trabajadores sin casco (*non-hardhat-use*) en videos de vigilancia de campo lejano, una condición en la que los métodos anteriores, pensados para cámaras cercanas, fallaban. Usaron Faster R-CNN, un detector de dos etapas, entrenado con más de 100,000 cuadros de trabajadores tomados de los videos de 25 obras durante más de un año. Según la síntesis de Ferdous y Ahsan (2022), su precisión y su recall fueron de aproximadamente 95.7 % y 94.9 % para los trabajadores sin casco. Su enfoque se parece al de este proyecto en que detecta la ausencia de casco como una clase propia, pero no detecta el casco ni el chaleco.

**Cascos y su color.** Wu et al. (2019) propusieron un sistema de una sola etapa que detecta si el personal porta casco e identifica su color, con un detector SSD al que agregaron una atención progresiva inversa para fusionar características de distintas escalas. Publicaron un conjunto de referencia de 3,174 imágenes y alcanzaron un mAP de 83.89 % con entradas de 512 × 512.

**Casco y chaleco en tiempo real.** Nath et al. (2020) compararon tres enfoques basados en YOLOv3 para verificar casco y chaleco: detectar trabajador, casco y chaleco por separado y luego clasificar con reglas aprendidas; detectar al trabajador y clasificar directamente su combinación de EPP; o detectar al trabajador y clasificar el recorte con una CNN. El mejor fue el segundo, con 72.3 % de mAP en su conjunto Pictor-v3, de imágenes obtenidas por *crowdsourcing* y de la web. Es el trabajo más cercano a este proyecto en el EPP verificado y en la arquitectura de una sola etapa.

**Varias clases de EPP con YOLO.** Wang et al. (2021) entrenaron y evaluaron ocho detectores YOLO (v3, v4 y v5) para seis clases: cascos de cuatro colores, persona y chaleco. Construyeron el conjunto CHV, de 1,330 imágenes de obras reales con distintos ángulos y distancias. YOLOv5x obtuvo el mejor mAP (86.55 %) y YOLOv5s la mayor velocidad (52 cuadros por segundo en GPU); además, mostraron que difuminar los rostros reduce en 7 % la exactitud en las clases de casco. Ferdous y Ahsan (2022) ampliaron ese conjunto a CHVG (1,699 imágenes y ocho clases, con lentes de seguridad y cabezas) y usaron YOLOX, una variante de YOLO sin anclas; YOLOX-m alcanzó 89.84 % de mAP, contra 86.24 % de YOLOv5x en el mismo conjunto.

**Las técnicas utilizadas.** Además de los trabajos anteriores, este proyecto se apoya en los artículos originales de sus técnicas: la detección de una sola etapa YOLO (Redmon et al., 2016) en su versión YOLOv8 (Jocher et al., 2023), preentrenada en COCO (Lin et al., 2014); la adaptación de bajo rango LoRA (Hu et al., 2022) sobre Qwen2.5 (Yang et al., 2024); y el marco de optimización de hiperparámetros Optuna (Akiba et al., 2019).

<div class="tabla-ancha">

| Trabajo | Problema y datos | Método | Resultados reportados | En qué se parece o difiere de este trabajo |
|---|---|---|---|---|
| Fang et al. (2018) | Trabajadores sin casco en videos de campo lejano; más de 100,000 cuadros de 25 obras | Faster R-CNN (dos etapas) | Precisión ≈ 95.7 % y recall ≈ 94.9 % en sin casco (según Ferdous y Ahsan, 2022) | Detecta la ausencia de casco como clase, igual que aquí; no detecta chaleco ni contexto, y no genera alertas |
| Wu et al. (2019) | Uso y color del casco; 3,174 imágenes propias | SSD con atención progresiva inversa (una etapa) | mAP 83.89 % (512 × 512) | Una sola etapa, como aquí; solo cascos, sin chaleco ni nivel de riesgo |
| Nath et al. (2020) | Casco y chaleco; Pictor-v3 (crowdsourcing y web) | Tres enfoques con YOLOv3 | mAP 72.3 % (mejor enfoque) | Mismo EPP y familia de detector; aquí se detectan diez clases y se agrega contexto, reglas y aviso en lenguaje natural |
| Wang et al. (2021) | Cascos de cuatro colores, persona y chaleco; CHV, 1,330 imágenes | Ocho detectores YOLO v3-v5 | mAP 86.55 % (YOLOv5x); 52 FPS (YOLOv5s) | Comparación de detectores YOLO similar; aquí se ajusta uno solo y se optimizan sus hiperparámetros con Optuna |
| Ferdous y Ahsan (2022) | Cascos, chaleco, lentes, persona y cabeza; CHVG, 1,699 imágenes | YOLOX (sin anclas) | mAP 89.84 % (YOLOX-m) | Más clases de EPP; no detecta la ausencia de EPP ni la maquinaria, y no genera alertas |
| **Este trabajo** | Casco, chaleco, cubrebocas, sus ausencias, conos, maquinaria y vehículos; 2,801 imágenes (Sanyal, 2023) | YOLOv8s + reglas + Qwen2.5-0.5B con LoRA + validador; Optuna | mAP@0.5 = 0.820 en prueba (Avance 2); Optuna: 0.819 (empate) | — |

: Tabla 1. Comparación con los trabajos relacionados.

</div>

**Síntesis.** Los trabajos previos coinciden en que los detectores de una sola etapa de la familia YOLO ofrecen el mejor equilibrio entre exactitud y velocidad para verificar el EPP, con mAP de entre 72 % y 90 % según el conjunto de datos. Este proyecto se parece a ellos en el núcleo: un detector YOLO ajustado por *fine-tuning*. Difiere en tres aspectos. Primero, detecta de forma directa tanto el EPP como su ausencia, además del contexto de riesgo (maquinaria y vehículos), lo que permite reglas como «sin casco cerca de maquinaria». Segundo, no se detiene en las cajas: convierte las detecciones en un nivel de riesgo auditable y en un aviso en español, redactado por un modelo de lenguaje local y verificado contra los datos antes de entregarse. Tercero, se enmarca en la normativa mexicana (NOM-031 y NOM-017) y en la restricción de correr en hardware modesto, sin enviar imágenes a la nube. Los resultados no son directamente comparables, porque cada trabajo usa sus propios datos y clases.

# Marco teórico

## Detección de objetos con YOLOv8

Un detector de objetos recibe una imagen y devuelve un conjunto de cajas delimitadoras, cada una con una clase y una confianza. Los detectores de dos etapas, como Faster R-CNN, primero proponen regiones y luego las clasifican; los de una sola etapa, como YOLO (Redmon et al., 2016), predicen cajas y clases en una sola pasada de la red, lo que los hace mucho más rápidos y aptos para tiempo real.

YOLOv8 (Jocher et al., 2023) tiene tres partes: una columna vertebral convolucional que extrae características a varias escalas, un cuello que las combina (para detectar objetos grandes y pequeños) y una cabeza desacoplada que predice, para cada punto de tres mallas de distinta resolución, la caja y la probabilidad de cada clase, sin cajas ancla predefinidas. La versión «s» (*small*) tiene 11.1 millones de parámetros. Su pérdida combina tres términos: la de localización (CIoU, que penaliza la falta de traslape y la diferencia de centro y proporción entre la caja predicha y la real), la de distribución focal (que refina los bordes de la caja) y la de clasificación (entropía cruzada binaria por clase):

$$\mathcal{L} = \lambda_{\text{box}}\,\mathcal{L}_{\text{CIoU}} + \lambda_{\text{dfl}}\,\mathcal{L}_{\text{DFL}} + \lambda_{\text{cls}}\,\mathcal{L}_{\text{BCE}}$$

Los pesos $\lambda$ son hiperparámetros; $\lambda_{\text{cls}}$ es uno de los que se exploran con Optuna en este trabajo.

**Ajuste fino (*fine-tuning*).** En lugar de entrenar desde cero, se parte de los pesos preentrenados en COCO (Lin et al., 2014), un conjunto de 80 clases cotidianas que incluye personas y vehículos, se reemplaza la cabeza por una de diez clases y se reentrena toda la red con los datos de obra.

**Métricas.** Una detección es un verdadero positivo si su intersección sobre la unión (IoU) con una caja real de la misma clase supera un umbral. La precisión es la fracción de detecciones correctas y el recall, la fracción de objetos reales encontrados. La precisión promedio (AP) es el área bajo la curva de precisión contra recall de una clase, y el mAP es su promedio entre clases. El mAP@0.5 usa un IoU de 0.5; el mAP@0.5:0.95 promedia los umbrales de 0.5 a 0.95 en pasos de 0.05 y, por lo tanto, exige cajas más exactas.

## Adaptación de bajo rango (LoRA)

Un modelo de lenguaje como Qwen2.5-0.5B-Instruct (Yang et al., 2024) tiene 494 millones de parámetros. Ajustarlos todos requiere más memoria de la que tiene una GPU de 6 GB. LoRA (Hu et al., 2022) congela los pesos originales $W_0 \in \mathbb{R}^{d \times k}$ de las capas elegidas y aprende solo una corrección de rango bajo:

$$h = W_0 x + \frac{\alpha}{r} B A x, \qquad B \in \mathbb{R}^{d \times r},\; A \in \mathbb{R}^{r \times k},\; r \ll \min(d, k)$$

Con $r = 8$, el número de parámetros entrenables es una fracción mínima del modelo (0.22 % en este trabajo). $A$ se inicializa al azar y $B$ en ceros, así que al principio el modelo se comporta exactamente como el original. El resultado es un adaptador de unos pocos megabytes que se carga sobre el modelo base.

## Optimización de hiperparámetros con Optuna

Optuna (Akiba et al., 2019) busca los hiperparámetros que maximizan una función objetivo, como el mAP en validación. Cada evaluación es un intento (*trial*). El muestreador TPE (*Tree-structured Parzen Estimator*) modela por separado la distribución de los hiperparámetros de los mejores intentos, $\ell(x)$, y la de los demás, $g(x)$, y propone el siguiente punto donde el cociente $\ell(x)/g(x)$ es mayor: es decir, donde es más probable encontrar un buen resultado. La poda (*pruning*) detiene un intento antes de terminar si sus valores intermedios van peor que los de intentos anteriores en el mismo paso; el `MedianPruner` lo corta si queda por debajo de la mediana. La importancia de cada hiperparámetro se estima con fANOVA, que descompone la varianza del objetivo explicada por cada uno.

# La solución

## Descripción del producto

**Quién lo usa.** El supervisor de seguridad de una obra mediana o grande, que debe verificar el uso de EPP de decenas de trabajadores, y el responsable de seguridad de la empresa constructora, que da seguimiento a los incumplimientos.

**Para qué.** Para priorizar la revisión: el sistema señala las imágenes con infracciones probables o con EPP que no pudo verificar, en lugar de que el supervisor tenga que revisar todas. No sustituye la supervisión presencial ni decide sanciones.

**Flujo de uso.** (1) El supervisor sube una fotografía de la obra o una cámara fija envía un cuadro de video. (2) El sistema muestra la imagen con las detecciones marcadas, el resumen en JSON y el aviso. (3) Si el nivel es MEDIO o ALTO, el supervisor acude a la zona; si es REVISAR, revisa la imagen él mismo; si es BAJO, no hace falta acción. La Tabla 2 define los niveles.

| Nivel | Regla | Qué dice el aviso |
|---|---|---|
| ALTO | Al menos una persona sin casco y maquinaria o vehículos en la imagen | Posible multa de gravedad alta |
| MEDIO | Al menos una persona sin casco o sin chaleco | Posible multa de gravedad media |
| REVISAR | Sin infracciones detectadas, pero con personas cuyo casco o chaleco no pudo verificarse | Se requiere revisión humana |
| BAJO | Sin infracciones y con el casco y el chaleco de todas las personas verificados | No se prevé multa |

: Tabla 2. Reglas para asignar el nivel de riesgo a cada imagen.

Se consideran riesgos únicamente las personas sin casco y sin chaleco; la falta de cubrebocas se menciona aparte y no suma. Una persona tiene el casco «sin verificar» cuando el detector encontró más personas que cascos y ausencias de casco juntos; lo mismo para el chaleco. La gravedad es una escala propia del equipo, sin validez oficial, y el sistema no calcula montos. Tampoco mide la distancia entre las personas y la maquinaria: las reglas solo comprueban que ambas aparezcan en la imagen.

## Arquitectura del sistema

La Figura 1 muestra el sistema completo. El módulo de visión recibe una imagen y entrega un JSON; el módulo de lenguaje recibe ese JSON como texto y entrega un aviso; el validador decide si el aviso del modelo se entrega o se sustituye por la plantilla. El JSON es la interfaz entre ambos módulos, por ejemplo:

```
{"personas": 2, "sin_casco": 2, "sin_chaleco": 2, "sin_cubrebocas": 2,
 "maquinaria": 2, "nivel_riesgo": "ALTO"}
```

con el aviso: «Se detectaron 2 trabajadores con 4 riesgos: 2 sin casco y 2 sin chaleco, con maquinaria o vehículos en la imagen. Es posible una multa de gravedad alta. Además, 2 sin cubrebocas (no cuenta para la multa).»

El módulo del Tercer Parcial (Optuna) no agrega una caja nueva al flujo: cambia los pesos del detector. Si la búsqueda encuentra un detector mejor en validación y en prueba, ese detector sustituye al del Avance 2 en el primer bloque.

![Figura 1. Arquitectura del sistema: qué entra, qué sale y cómo se conectan los módulos.](figuras/avance2_p4_0.png){width=100%}

## Interfaz y aplicación de demostración

La aplicación de demostración (`demo/demo_epp.py`) usa Gradio y ejecuta en vivo la cadena completa con los modelos entrenados: el detector, las reglas, el adaptador LoRA y el validador. El usuario sube una foto o elige uno de cinco ejemplos y pulsa «Analizar». La interfaz muestra la imagen con las detecciones, el JSON del detector, el aviso para el supervisor y su origen (LoRA o plantilla). La Figura 2 muestra la aplicación funcionando. En la GTX 1660 SUPER, cada imagen tarda de 1.3 a 3 s; la mayor parte es la generación del texto.

![Figura 2. Aplicación de demostración en Gradio: la foto de la obra, las detecciones, el JSON del detector, el aviso y su origen. El ejemplo es una imagen ALTO: dos personas sin casco ni chaleco junto a maquinaria.](../demo/captura_demo.png){width=88%}

# Metodología

## Datos

**Origen.** Se utilizó el Construction Site Safety Image Dataset (Sanyal, 2023), publicado en Kaggle y exportado desde Roboflow Universe (versión 28) con licencia CC BY 4.0. Contiene 2,801 imágenes de obras anotadas en formato YOLO, con 38,352 cajas en diez clases. Según su documentación, combina cuadros de videos públicos de obras y varios proyectos de Roboflow Universe dedicados a EPP, chalecos, excavadoras y personas, además de imágenes sin objetos de un conjunto de escenas interiores.

**Preparación.** Roboflow redimensionó las imágenes a 640 × 640 píxeles y generó versiones aumentadas mediante volteo horizontal, recortes de hasta 20 %, rotación de ±12° y variaciones de brillo, exposición y desenfoque. Durante el entrenamiento, Ultralytics aplica además aumento en línea: mosaico de cuatro imágenes, volteo, escala, traslación y color.

**División.** Se respetó la partición original del autor: 2,605 imágenes de entrenamiento (93.0 %), 114 de validación (4.1 %) y 82 de prueba (2.9 %). La prueba tiene 760 objetos. La Tabla 3 muestra las cajas por clase; las clases con prefijo NO- representan la ausencia de un elemento de EPP y son las que el sistema interpreta como infracciones. La Figura 3 muestra ejemplos de anotaciones.

| Clase | Significado | Entrenamiento | Validación | Prueba | Total | % |
|---|---|---:|---:|---:|---:|---:|
| Person | Persona | 9,532 | 166 | 174 | 9,872 | 25.7 |
| machinery | Maquinaria | 5,247 | 55 | 44 | 5,346 | 13.9 |
| NO-Safety Vest | Persona sin chaleco | 3,962 | 106 | 90 | 4,158 | 10.8 |
| Safety Cone | Cono de seguridad | 3,366 | 44 | 92 | 3,502 | 9.1 |
| Hardhat | Casco | 3,145 | 79 | 110 | 3,334 | 8.7 |
| NO-Mask | Persona sin cubrebocas | 3,097 | 74 | 79 | 3,250 | 8.5 |
| Safety Vest | Chaleco | 3,033 | 41 | 61 | 3,135 | 8.2 |
| NO-Hardhat | Persona sin casco | 2,317 | 69 | 41 | 2,427 | 6.3 |
| Mask | Cubrebocas | 1,651 | 21 | 28 | 1,700 | 4.4 |
| vehicle | Vehículo | 1,545 | 42 | 41 | 1,628 | 4.2 |

: Tabla 3. Cajas anotadas por clase y por conjunto.

![Figura 3. Ejemplos de imágenes de entrenamiento con sus anotaciones (verde: EPP presente; rojo: EPP ausente; gris: contexto).](figuras/nb/c07_0.png){width=100%}

**Datos del módulo de lenguaje.** No existen pares reales de JSON y aviso, así que se generaron con un generador determinista (semilla 42): cada JSON se muestrea con conteos verosímiles de 0 a 15 personas, incluidas inconsistencias que el detector produce en la práctica, como riesgos sin ninguna persona detectada, y su salida es una de tres redacciones correctas de una plantilla. Se generaron 200 pares de entrenamiento y 25 de validación por nivel de riesgo. Para la evaluación se usaron dos pruebas que el adaptador no vio: la prueba A, con los 82 JSON que el detector produce sobre las imágenes de prueba (59 distintos), y la prueba B, con 30 casos difíciles escritos aparte (más personas que el máximo del generador, personas ausentes con riesgos, combinaciones engañosas, singulares y casos de REVISAR o BAJO con mucho contexto). El cuaderno comprueba con una aserción que ningún JSON de prueba aparece en el entrenamiento ni en la validación, y el equipo revisó a mano 30 pares.

## Modelos

**Detector.** YOLOv8s (11,139,470 parámetros) preentrenado en COCO, con la cabeza reemplazada por una de diez clases y ajuste fino de toda la red. Se eligió la versión «s» como equilibrio entre exactitud y velocidad en una GPU de 6 GB y con vistas a un dispositivo de borde. La Tabla 4 resume su configuración.

| Parámetro | Avance 1 | Avance 2 |
|---|---|---|
| Épocas máximas / ejecutadas | 30 / 30 | 100 / 100 |
| Mejor época (máximo mAP@0.5:0.95 en validación) | 29 | 90 |
| Paciencia de *early stopping* | 10 épocas | 25 épocas |
| Tamaño de imagen / lote | 640 × 640 / 8 | Igual |
| Optimizador y tasa inicial | AdamW (selección automática), 0.000714 | Igual |
| Aumento de datos en línea | Mosaico, volteo, escala, traslación y color | Igual; mosaico apagado en las últimas 10 épocas |
| Semilla | 42 | 42 |
| Hardware | RTX 4070 SUPER (12 GB) | GTX 1660 SUPER (6 GB), sin precisión mixta |
| Tiempo | 0.33 h | 3.28 h |

: Tabla 4. Configuración del entrenamiento del detector.

**Umbral de confianza.** Se usa 0.25 en todas las predicciones del sistema: en una aplicación de seguridad es preferible una falsa alarma a una infracción no detectada.

**Modelo de lenguaje.** Qwen2.5-0.5B-Instruct con un adaptador LoRA de rango 8 ($\alpha$ = 16, *dropout* de 0.05) en las proyecciones de atención (`q_proj`, `k_proj`, `v_proj` y `o_proj`): 1,081,344 parámetros entrenables de 495,114,112 (0.22 %). Se eligió un modelo pequeño para que el sistema corra de forma local en una GPU de 6 GB. Los hiperparámetros (Tabla 5) son los valores habituales de LoRA en la Práctica 6 del curso; no se ajustaron, porque la pérdida de validación llegó a 0.024 sin señales de sobreajuste.

| Parámetro | Valor |
|---|---|
| r / lora_alpha / lora_dropout | 8 / 16 / 0.05 |
| Épocas / tamaño de lote | 4 / 4 |
| Tasa de aprendizaje / calentamiento | 0.0002 / 40 pasos |
| Pares de entrenamiento / validación | 800 / 100 |
| Precisión numérica | float32, con puntos de control de gradiente |
| Mejor pérdida de validación | 0.0239 (época 4) |
| Tiempo y hardware | 179.2 min en GTX 1660 SUPER |

: Tabla 5. Configuración del ajuste con LoRA.

**Validador.** El aviso del modelo solo se entrega si es idéntico a una de las tres redacciones correctas de la plantilla para ese JSON; si no, se entrega la plantilla. Una prueba en el cuaderno comprueba que rechaza una frase con las cifras correctas y un sentido falso («No se prevé una multa de gravedad alta» en un caso ALTO).

## Módulo del Tercer Parcial: ajuste del detector con Optuna

*Este es el módulo del Tercer Parcial (P7).* La debilidad principal del detector del Avance 2 es la clase NO-Hardhat (recall de 0.61), y su entrenamiento usó los hiperparámetros por defecto de Ultralytics. Reentrenar YOLOv8s desde COCO tarda 3.3 h en la GPU disponible, lo que permitiría a lo sumo uno o dos intentos. Por eso, cada intento de Optuna **continúa el ajuste fino** desde los pesos del Avance 2 durante 10 épocas con otros hiperparámetros.

Como continuar el ajuste también agrega épocas, el **intento 0** se fijó con los hiperparámetros del Avance 2 (tasa 0.000714, `cls` = 0.5, 640 px, mosaico 1.0, escala 0.5): es el **control** que separa el efecto de la búsqueda del efecto de entrenar más. La Tabla 6 resume la búsqueda.

| Elemento | Valor |
|---|---|
| Objetivo | Maximizar el mAP@0.5:0.95 en validación (114 imágenes) |
| Tasa de aprendizaje `lr0` | 1e-5 a 1e-3, escala logarítmica |
| Peso de la pérdida de clasificación `cls` | 0.3 a 2.0 |
| Tamaño de imagen `imgsz` | 640 o 768 píxeles |
| Probabilidad de mosaico `mosaic` | 0 a 1 |
| Rango de escala `scale` | 0.2 a 0.7 |
| Fijos | 10 épocas, AdamW, sin calentamiento, mosaico apagado en las 3 últimas, lote de 8 (6 a 768 px), semilla 42 |
| Muestreador y poda | TPE (semilla 42) y `MedianPruner` (desde el intento 3 y la época 4) |
| Intentos | 10: 5 completos y 5 podados (2.8 h de GPU en total) |
| Regla de elección | El intento completo con el mayor mAP@0.5:0.95 en validación |

: Tabla 6. Diseño de la búsqueda con Optuna.

Una primera corrida con una época de calentamiento (Ultralytics arranca el sesgo con una tasa de 0.1) llevó al control de 0.583 a 0.49 de mAP@0.5:0.95 en validación en la primera época. Se supuso que la causa era el calentamiento, se quitó y la búsqueda se reinició desde cero. La suposición resultó equivocada: sin calentamiento, el control volvió a caer a 0.485 (Figura 6). La causa más probable es la combinación de una tasa alta (0.000714, la que eligió Ultralytics para entrenar desde COCO) con el mosaico encendido, que el Avance 2 había apagado en sus últimas 10 épocas; los intentos con tasa menor de 1e-4 y poco mosaico no cayeron. Se conservó la búsqueda sin calentamiento, porque la condición es igual para todos los intentos.

## Entrenamiento

La Figura 4 muestra las curvas del detector en la corrida de 100 épocas. La pérdida de validación sigue bajando casi hasta el final y las métricas se estabilizan alrededor de la época 90. El descenso brusco de la pérdida de entrenamiento en esa época coincide con el apagado del mosaico, que vuelve las imágenes de entrenamiento más parecidas a las de validación.

![Figura 4. Curvas de entrenamiento y validación del detector YOLOv8s (100 épocas).](figuras/nb/c18_0_sin_titulo.png){width=100%}

En el adaptador LoRA, las etiquetas enmascaran el *prompt* con −100, de modo que la pérdida se calcula solo sobre el aviso, y se conserva la época con menor pérdida de validación. La pérdida cae rápidamente durante la primera época y se estabiliza, sin señales de sobreajuste (Figura 5). Esa pérdida es muy baja porque la validación comparte plantillas con el entrenamiento; por eso la evidencia principal son las pruebas A y B.

![Figura 5. Curvas de entrenamiento del adaptador LoRA (escala logarítmica).](figuras/nb/c31_0_sin_titulo.png){width=62%}

## Protocolo de evaluación

**Detector.** Precisión, recall, mAP@0.5 y mAP@0.5:0.95, globales y por clase, en las 82 imágenes de prueba. La línea base es el detector del Avance 1 (30 épocas), y se agrega una corrida de control de 30 épocas en la misma máquina para separar el efecto de las épocas del efecto del hardware. Para el módulo de Optuna, la línea base es el detector del Avance 2 y el control es el intento 0. Los hiperparámetros se eligen solo con la validación; la prueba se usa **una sola vez** al final, para los tres detectores.

**Módulo de lenguaje.** La línea base es el mismo Qwen2.5-0.5B-Instruct sin ajuste, solo con *prompt*, en dos variantes: con las reglas, y con las reglas más un ejemplo resuelto. Las tres variantes reciben el mismo *prompt* de reglas y usan temperatura 0, así que lo único que cambia es el adaptador. Un analizador de texto compara cada aviso con su JSON en trabajadores, riesgos, detalle, gravedad, ausencia de números inventados y uso exclusivo del español. La métrica principal es **fiel**: todo lo anterior a la vez, porque un aviso con un solo dato equivocado ya no sirve. Se mide la salida directa de cada modelo, antes del validador.

**Sistema completo.** El nivel de riesgo asignado por el sistema se compara con el que darían las mismas reglas aplicadas a las etiquetas reales de cada imagen de prueba.

# Resultados

## Detector

La Tabla 7 compara las corridas en las 82 imágenes de prueba. La corrida de control de 30 épocas se parece al Avance 1, así que la mejora se atribuye principalmente a las épocas adicionales: en la misma máquina, el mAP@0.5:0.95 sube de 0.467 a 0.524. La inferencia tomó 12.9 ms por imagen en la GTX 1660 SUPER.

| Métrica | Avance 1 (30 épocas) | Control (30 épocas) | Avance 2 (100 épocas) |
|---|---:|---:|---:|
| Precisión | 0.8736 | 0.8855 | 0.9032 |
| Recall | 0.7170 | 0.7265 | 0.7544 |
| mAP@0.5 | 0.7665 | 0.7752 | 0.8195 |
| mAP@0.5:0.95 | 0.4543 | 0.4674 | 0.5242 |

: Tabla 7. Detector en las 82 imágenes de prueba.

La Tabla 8 desglosa el detector de 100 épocas por clase. La precisión es de al menos 0.85 en las diez clases: cuando el modelo reporta una infracción, casi siempre es real. El mAP@0.5 mejoró en nueve de las diez clases respecto al Avance 1. Las clases más débiles son NO-Hardhat y Safety Cone.

| Clase | Precisión | Recall | mAP@0.5 | mAP@0.5:0.95 | mAP@0.5 Avance 1 |
|---|---:|---:|---:|---:|---:|
| Hardhat | 0.961 | 0.886 | 0.943 | 0.613 | 0.926 |
| Safety Vest | 0.946 | 0.855 | 0.917 | 0.636 | 0.848 |
| machinery | 0.858 | 0.822 | 0.902 | 0.680 | 0.909 |
| Person | 0.902 | 0.845 | 0.901 | 0.601 | 0.859 |
| NO-Mask | 0.879 | 0.825 | 0.871 | 0.443 | 0.780 |
| NO-Safety Vest | 0.945 | 0.767 | 0.839 | 0.564 | 0.782 |
| vehicle | 0.894 | 0.683 | 0.836 | 0.512 | 0.740 |
| Mask | 0.910 | 0.750 | 0.822 | 0.579 | 0.783 |
| NO-Hardhat | 0.854 | 0.610 | 0.613 | 0.367 | 0.571 |
| Safety Cone | 0.885 | 0.503 | 0.553 | 0.248 | 0.466 |
| **Todas** | **0.903** | **0.754** | **0.820** | **0.524** | **0.766** |

: Tabla 8. Métricas por clase en prueba del detector de 100 épocas, ordenadas por mAP@0.5.

## Ajuste con Optuna (Tercer Parcial)

La Figura 6 muestra la búsqueda en validación y la Tabla 9 sus intentos completos. El control cayó a 0.485 en la primera época y terminó en 0.565, por debajo del 0.583 con el que empezó. Los tres mejores intentos (1, 4 y 7) comparten una tasa de aprendizaje entre 4e-5 y 7e-5, un mosaico de 0.12 a 0.29 y 640 px: no pierden lo aprendido y terminan entre 0.583 y 0.585. Los intentos de 768 px quedaron por debajo, y el podador detuvo cinco intentos en la época 4 a 6, con lo que la búsqueda costó 2.8 h en lugar de unas 4. Según fANOVA, la escala fue el hiperparámetro más importante (0.58), seguida del tamaño de imagen (0.16) y la tasa (0.13); con 10 intentos esa estimación es poco estable.

![Figura 6. Búsqueda con Optuna en validación. Izquierda: mAP@0.5:0.95 por época de cada intento (gris: podados). Derecha: resultado final de los intentos completos.](figuras/optuna_intentos.png){width=100%}

| Intento | `lr0` | `cls` | `imgsz` | `mosaic` | `scale` | mAP@0.5:0.95 val | mAP@0.5 val | Recall NO-Hardhat val | Minutos |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 (control) | 7.1e-4 | 0.50 | 640 | 1.00 | 0.50 | 0.565 | 0.858 | 0.672 | 23.1 |
| 1 | 5.6e-5 | 1.92 | 640 | 0.16 | 0.28 | 0.5849 | 0.863 | 0.710 | 19.3 |
| 2 | 1.3e-5 | 1.77 | 768 | 0.02 | 0.68 | 0.556 | 0.863 | 0.696 | 27.8 |
| **4 (elegido)** | **7.3e-5** | **0.80** | **640** | **0.29** | **0.38** | **0.5849** | **0.862** | **0.681** | **19.6** |
| 7 | 4.1e-5 | 0.47 | 640 | 0.12 | 0.45 | 0.583 | 0.858 | 0.670 | 18.9 |

: Tabla 9. Intentos completos de la búsqueda, en validación (114 imágenes). El intento 4 supera al 1 en la cuarta cifra decimal (0.58489 contra 0.58486).

La regla de elección, fijada antes de ver la prueba, eligió el intento 4. La Tabla 10 compara los tres detectores en las 82 imágenes de prueba, usadas una sola vez.

| Métrica | Avance 2 (100 épocas) | Control (+10 épocas) | Optuna (intento 4) |
|---|---:|---:|---:|
| Precisión | 0.9032 | **0.9203** | 0.9069 |
| Recall | 0.7544 | 0.7364 | **0.7674** |
| mAP@0.5 | **0.8195** | 0.8031 | 0.8186 |
| mAP@0.5:0.95 | 0.5242 | 0.5103 | **0.5245** |
| Recall NO-Hardhat | 0.610 | 0.585 | **0.634** |
| mAP@0.5 NO-Hardhat | 0.613 | 0.615 | **0.632** |

: Tabla 10. Detector del Avance 2, control y elegido por Optuna en las 82 imágenes de prueba.

**Optuna empata con el Avance 2.** El detector elegido iguala el mAP@0.5:0.95 (0.5245 contra 0.5242) y el mAP@0.5 (0.819 contra 0.820), y sube el recall global de 0.754 a 0.767. En NO-Hardhat el recall pasa de 0.610 a 0.634: con 41 personas sin casco en prueba, es **una persona más** detectada. Son diferencias del tamaño del ruido de una prueba de 82 imágenes. Lo que sí es claro es el efecto del control: seguir entrenando con los hiperparámetros originales **empeora** el detector (0.510 de mAP@0.5:0.95, 0.585 de recall en NO-Hardhat); la búsqueda encontró cómo continuar el ajuste sin perder lo aprendido, pero no cómo mejorarlo. La Figura 7 muestra que el cambio por clase es pequeño en todas.

![Figura 7. mAP@0.5 por clase en prueba de los tres detectores.](figuras/optuna_por_clase.png){width=100%}

Como el elegido no es peor en ninguna métrica global por más de 0.001 y detecta una persona sin casco más, la aplicación de demostración usa `detector_optuna.pt`; el resto de los resultados del sistema (Tablas 12 y 13) se obtuvieron con el detector del Avance 2.

## Módulo de lenguaje

La Tabla 11 compara la línea base y el adaptador con las mismas métricas y los mismos JSON no vistos. Ninguna variante de solo *prompt* es utilizable: agregar un ejemplo ayuda a copiar el formato (trabajadores sube de 68 % a 99 % en la prueba A), pero no a razonar sobre los datos (el detalle baja de 29 % a 22 %). La gravedad es la mayor diferencia: pasa de 30-41 % a 100 % en la prueba A, aunque la regla era explícita en el *prompt*. El adaptador entrena el 0.22 % del modelo y no tarda más que la línea base.

<div class="tabla-ancha">

| Prueba | Modelo | Trabaj. | Riesgos | Detalle | Gravedad | Sin núm. inv. | Español | **Fiel** | s/aviso |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | Solo *prompt* (reglas) | 68 % | 52 % | 29 % | 41 % | 100 % | 100 % | **6 %** | 0.33 |
| A | Solo *prompt* (reglas + ejemplo) | 99 % | 49 % | 22 % | 30 % | 100 % | 100 % | **0 %** | 0.42 |
| A | LoRA | 100 % | 98 % | 99 % | 100 % | 100 % | 100 % | **98 %** | 0.33 |
| B | Solo *prompt* (reglas) | 83 % | 37 % | 7 % | 43 % | 100 % | 100 % | **7 %** | 0.36 |
| B | Solo *prompt* (reglas + ejemplo) | 83 % | 23 % | 7 % | 50 % | 90 % | 100 % | **0 %** | 0.43 |
| B | LoRA | 100 % | 80 % | 83 % | 100 % | 97 % | 100 % | **80 %** | 0.36 |

: Tabla 11. Línea base y adaptador LoRA con las mismas métricas sobre datos no vistos (prueba A: 82 JSON reales; prueba B: 30 casos difíciles). Sin núm. inv.: sin números inventados; s/aviso: segundos por aviso en lotes de 16.

</div>

![Figura 8. Línea base contra LoRA, con la salida directa de cada modelo.](figuras/nb/c34_0_sin_titulo.png){width=100%}

Por lo reducido de las muestras, los intervalos de confianza de Wilson al 95 % de la métrica «fiel» son amplios: de 92 % a 99 % en la prueba A y de 63 % a 91 % en la B. **Auditoría de la métrica.** Se comparó cada aviso con las redacciones correctas exactas: los 104 avisos del adaptador marcados como fieles son idénticos a una redacción correcta, y ninguno idéntico quedó marcado como fallo. En la línea base, ningún aviso es idéntico; el 6-7 % corresponde a imágenes BAJO sin personas que pasan porque la métrica compara cifras y gravedad, así que ese porcentaje está inflado.

**Validador.** El aviso del adaptador se entregó en 80 de los 82 casos de la prueba A (respaldo con plantilla en 2 %) y en 24 de los 30 de la prueba B (20 %). La fidelidad final del sistema es de 100 % por construcción, por lo que no se reporta como desempeño del modelo.

## Sistema completo

Sobre las 82 imágenes de prueba, el sistema detectó 191 personas: 110 con casco, 30 sin casco y 56 (29 %) cuyo casco no pudo verificarse; 62 con chaleco, 80 sin chaleco y 53 (28 %) sin verificar. La Tabla 12 compara el nivel de riesgo asignado por el sistema con el que dan las mismas reglas sobre las etiquetas reales. El nivel coincide en 73 de las 82 imágenes (89 %) y ninguna imagen marcada como BAJO contradice sus etiquetas. Con una sola imagen a la vez, el sistema completo tarda 2.5 s en promedio. La Figura 9 muestra un ejemplo por nivel.

| Etiquetas (filas) / Sistema (columnas) | BAJO | REVISAR | MEDIO | ALTO |
|---|---:|---:|---:|---:|
| BAJO | 28 | 3 | 1 | 0 |
| REVISAR | 0 | 10 | 1 | 0 |
| MEDIO | 0 | 1 | 33 | 1 |
| ALTO | 0 | 1 | 1 | 2 |

: Tabla 12. Nivel de riesgo según las etiquetas y según el sistema en las 82 imágenes de prueba.

![Figura 9. Detecciones del sistema completo sobre una imagen de prueba por nivel de riesgo (de izquierda a derecha: ALTO, MEDIO, REVISAR y BAJO).](figuras/nb/c43_0_sin_titulo.png){width=100%}

## Análisis de errores

**Personas sin casco que no se detectan.** NO-Hardhat es la clase crítica con peor desempeño: su recall de 0.610 significa que no se detectan cerca de 4 de cada 10 personas sin casco, y apenas cambia frente a 0.594 en el Avance 1 y 0.634 en el control de 30 épocas. Más épocas no resolvieron el problema. Una causa probable es que la ausencia de un casco no tiene apariencia propia: el modelo debe inferirla de una cabeza descubierta, que en imágenes lejanas ocupa pocos píxeles. Consecuencia directa en el sistema: de las 4 imágenes ALTO según las etiquetas, el sistema marca 2 como ALTO, 1 como MEDIO y 1 como REVISAR (Tabla 12).

**Duplicados y falsos positivos.** El sistema cuenta más personas (191) y vehículos (50) que las cajas anotadas en prueba (174 y 41). En la imagen REVISAR de la Figura 9, dos cajas NO-Mask sobre una sola cara producen «3 sin cubrebocas» con 2 trabajadores, y un vehículo falso puede elevar una imagen de MEDIO a ALTO. Además, 9 de los 82 JSON de prueba tienen más cascos o chalecos que personas.

**Infracciones que pasan como «revisar».** En la imagen REVISAR de la Figura 9, las etiquetas indican 2 personas sin chaleco que el detector no marcó. La regla de verificación evita que el aviso diga «no se prevé multa» y pide revisión humana, pero tampoco reporta la infracción.

**Errores del adaptador.** LoRA produjo 8 avisos no fieles de 112 (Tabla 13). Los más graves son los del primer grupo: el aviso niega que haya riesgos en casos MEDIO y ALTO. En esta corrida la gravedad siempre fue correcta, pero un adaptador de una corrida anterior dijo «no se prevé multa» en dos casos ALTO de este mismo tipo; por eso el aviso nunca debe entregarse sin validar. La línea base falla de otra forma: confunde «con casco» con «sin casco» («14 riesgos: 14 sin casco» con 14 trabajadores protegidos), dice «con maquinaria o vehículos» aunque no los haya y asigna una gravedad «baja» que no existe en las reglas.

<div class="tabla-ancha">

| Tipo de error | Casos | Ejemplo | Causa probable |
|---|---|---|---|
| Sin personas detectadas, pero con riesgos | 6 de 6 casos de este tipo (5 en B, 1 en A) | `sin_casco: 2`, ALTO → «No se detectaron trabajadores ni riesgos. Es posible una multa de gravedad alta.» | Solo 8 de 800 pares de entrenamiento tienen esta forma: el modelo aprendió el atajo «0 personas = sin riesgos» |
| Suma equivocada | 2 (1 en B, 1 en A) | 8 sin casco y 13 sin chaleco → «25 riesgos», en lugar de 21 | El modelo no calcula la suma: la aproxima a partir de los patrones que vio |

: Tabla 13. Errores del adaptador LoRA en las pruebas A y B.

</div>

# Discusión

**Qué significan los resultados.** El detector es preciso (0.90 de precisión global y al menos 0.85 en cada clase), así que sus alertas casi siempre son reales; su debilidad es lo que no encuentra, sobre todo personas sin casco. Por eso el sistema no puede usarse como prueba de cumplimiento: un aviso BAJO significa que no se encontró ninguna infracción, no que no la haya. Las reglas compensan parte de esa debilidad con el nivel REVISAR, que evita la falsa seguridad cuando el EPP no se pudo verificar. El modelo de lenguaje muestra que el ajuste con LoRA enseña a un modelo pequeño un comportamiento que no logra solo con instrucciones (de 0-7 % a 98 % de avisos fieles), pero también que generaliza peor fuera de su distribución (80 % en casos difíciles), y que el validador es indispensable.

**Qué aportó Optuna.** La búsqueda no mejoró el detector: el elegido empata con el del Avance 2 en prueba. Su aporte fue otro: mostró que el detector del Avance 2 ya estaba en su techo con estos datos y que continuar el ajuste es delicado. Sin el control, la conclusión habría sido engañosa: comparado con el control, Optuna «mejora» el mAP@0.5:0.95 de 0.510 a 0.525, pero esa mejora solo recupera lo que el control perdió. La lección práctica es que, para reajustar un modelo que ya convergió, la tasa de aprendizaje debe ser un orden de magnitud menor y el aumento de datos más suave que al entrenarlo desde COCO. Que ni 70 épocas más (del Avance 1 al 2) ni la búsqueda muevan el recall de NO-Hardhat más allá de 0.61-0.63 refuerza que el límite está en los datos.

**Comparación con la literatura.** El mAP@0.5 del detector (0.820) está en el rango de los trabajos revisados: por encima del 72.3 % de Nath et al. (2020) y del 83.89 % de Wu et al. (2019) en un caso, y por debajo del 86.55 % de Wang et al. (2021) y el 89.84 % de Ferdous y Ahsan (2022). La comparación es solo orientativa: cada trabajo usa sus propios datos, clases y criterios. En particular, este proyecto detecta diez clases, incluidas tres ausencias de EPP, que son más difíciles que detectar el EPP presente: en la Tabla 8, Hardhat alcanza 0.943 de mAP@0.5 y NO-Hardhat solo 0.613. Fang et al. (2018) reportan precisión y recall cercanos a 95 % para trabajadores sin casco, muy por encima del 0.61 de recall de este trabajo, pero con más de 100,000 cuadros de entrenamiento de cámaras fijas, contra 2,317 cajas NO-Hardhat aquí. Esa diferencia sugiere que el cuello de botella de esta clase son los datos, no la arquitectura.

**Qué aporta esta solución.** Ninguno de los trabajos revisados va más allá de las cajas. Este proyecto convierte las detecciones en una decisión auditable (el nivel de riesgo, definido por reglas que un supervisor puede leer) y en un aviso en español verificado contra los datos, con un modelo que corre localmente en hardware modesto. También documenta, con un control explícito, qué parte de la mejora del detector se debe a la optimización de hiperparámetros y qué parte a entrenar más.

# Limitaciones, riesgos y ética

**Sesgos de los datos.** Las imágenes provienen de videos públicos y de proyectos de Roboflow Universe, y no se evaluó su representatividad para obras mexicanas. El conjunto no incluye etiquetas demográficas, por lo que no se pudo medir si el desempeño varía entre grupos de personas. Las clases están desbalanceadas, y la validación (114 imágenes) y la prueba (82) son pequeñas, así que las diferencias de uno o dos puntos entre modelos deben tomarse con cautela. En el módulo de lenguaje, los pares son sintéticos y la prueba B fue escrita por el mismo equipo; la prueba A solo contiene 3 imágenes de riesgo ALTO.

**Consecuencias de los errores.** El error más costoso es el falso negativo: con un recall de 0.61 en NO-Hardhat, un aviso de «no se prevé multa» puede dar una falsa seguridad. Un falso positivo, en cambio, puede señalar injustamente a una cuadrilla. El validador no corrige ninguno de los dos, porque compara el aviso con el JSON, no con la obra: la fidelidad al JSON no es fidelidad a la imagen.

**Limitaciones técnicas.** El sistema no asocia cada casco y chaleco con la persona que lo porta, así que cuenta por imagen y no por trabajador; no mide distancias a la maquinaria; y la escala de gravedad no tiene validez legal. La búsqueda con Optuna se hizo con una sola semilla, continuando el ajuste por 10 épocas y con un objetivo medido en solo 114 imágenes.

**Privacidad.** Las imágenes de una obra pueden mostrar a personas identificables y constituir datos personales en el sentido de la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (2025, art. 2). El sistema no reconoce rostros ni identifica individuos, el JSON solo contiene conteos y ambos modelos corren localmente. En un despliegue real se debería informar a los trabajadores sobre la captura, conservar las imágenes el menor tiempo posible y limitar quién puede consultarlas.

**Decisiones que no deben depender solo del modelo.** El aviso es una alerta para revisión humana, no un dictamen. Ninguna sanción, multa, medida disciplinaria o decisión de personal debería basarse únicamente en este sistema, y la ausencia de una alerta no debe reemplazar la supervisión presencial. La gravedad no sustituye la evaluación de la autoridad o de un especialista en seguridad.

# Conclusiones y trabajo futuro

Se desarrolló un sistema completo que, a partir de una fotografía de una obra, detecta el EPP y su ausencia, asigna un nivel de riesgo con reglas explícitas y entrega al supervisor un aviso en español verificado. El detector YOLOv8s alcanzó un mAP@0.5 de 0.820 y una precisión de 0.90 en prueba, comparable con la literatura; el adaptador LoRA llevó la fidelidad de los avisos de 0-7 % a 98 % en datos reales, y el validador garantiza que ningún aviso incorrecto llegue al supervisor. La búsqueda con Optuna (10 intentos, 2.8 h) empató con el detector del Avance 2 en prueba (mAP@0.5:0.95 de 0.5245 contra 0.5242), mientras que el control que solo agregaba épocas empeoró a 0.510: el detector ya estaba en su techo con estos datos. La principal limitación sigue siendo el recall de la clase sin casco (0.61), que ni más épocas ni la búsqueda de hiperparámetros resolvieron, y que define el uso adecuado del sistema: una herramienta para priorizar la revisión humana, no para sustituirla.

**Trabajo futuro.**

1. **Más datos de la clase crítica.** Agregar imágenes de personas sin casco, en particular de cámaras lejanas y de obras mexicanas, y ponderar esa clase en la pérdida.
2. **EPP por trabajador.** Asociar cada casco y chaleco con la persona que lo porta, por ejemplo con el traslape de las cajas, para reportar el EPP por trabajador y evitar duplicados.
3. **Pares sin personas y con riesgos** para el adaptador, que atiendan su error principal, con una prueba nueva.
4. **Despliegue en borde.** Exportar el detector a ONNX y cuantizarlo para ejecutarlo en una cámara o un teléfono, con las reglas y la plantilla, que no requieren GPU.
5. **Validación en campo** con supervisores reales y varias semillas de entrenamiento.

# Referencias {.unnumbered}

<div class="referencias">

Akiba, T., Sano, S., Yanase, T., Ohta, T., & Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. En *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining* (pp. 2623–2631). Association for Computing Machinery. https://doi.org/10.1145/3292500.3330701

Fang, Q., Li, H., Luo, X., Ding, L., Luo, H., Rose, T. M., & An, W. (2018). Detecting non-hardhat-use by a deep learning method from far-field surveillance videos. *Automation in Construction, 85*, 1–9. https://doi.org/10.1016/j.autcon.2017.09.018

Ferdous, M., & Ahsan, S. M. M. (2022). PPE detector: A YOLO-based architecture to detect personal protective equipment (PPE) for construction sites. *PeerJ Computer Science, 8*, e999. https://doi.org/10.7717/peerj-cs.999

Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L., & Chen, W. (2022). LoRA: Low-rank adaptation of large language models. En *International Conference on Learning Representations*. https://arxiv.org/abs/2106.09685

Jocher, G., Chaurasia, A., & Qiu, J. (2023). *Ultralytics YOLOv8* (Versión 8.0.0) [Software]. https://github.com/ultralytics/ultralytics

Ley Federal de Protección de Datos Personales en Posesión de los Particulares. Diario Oficial de la Federación, 20 de marzo de 2025 (México). https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf

Ley Federal del Trabajo. Diario Oficial de la Federación, 1 de abril de 1970 (México). Última reforma: 14 de mayo de 2026. https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf

Lin, T.-Y., Maire, M., Belongie, S., Hays, J., Perona, P., Ramanan, D., Dollár, P., & Zitnick, C. L. (2014). Microsoft COCO: Common objects in context. En *European Conference on Computer Vision* (pp. 740–755). Springer. https://doi.org/10.1007/978-3-319-10602-1_48

Nath, N. D., Behzadan, A. H., & Paal, S. G. (2020). Deep learning for site safety: Real-time detection of personal protective equipment. *Automation in Construction, 112*, 103085. https://doi.org/10.1016/j.autcon.2020.103085

Organización Internacional del Trabajo. (2005). *Facts on safety at work* [Hoja informativa]. https://www.ilo.org/media/319841/download

Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You only look once: Unified, real-time object detection. En *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition* (pp. 779–788). https://doi.org/10.1109/CVPR.2016.91

Sanyal, S. (2023). *Construction Site Safety Image Dataset Roboflow* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/snehilsanyal/construction-site-safety-image-dataset-roboflow

Secretaría del Trabajo y Previsión Social. (2011). *NOM-031-STPS-2011, Construcción – Condiciones de seguridad y salud en el trabajo*. Diario Oficial de la Federación. https://dof.gob.mx/normasOficiales/4376/stps/stps.htm

Secretaría del Trabajo y Previsión Social. (2025). *NOM-017-STPS-2024, Equipo de protección personal – Selección, uso y manejo en los centros de trabajo*. Diario Oficial de la Federación. https://dof.gob.mx/website/normasOficiales/9496/stps/stps.html

Wang, Z., Wu, Y., Yang, L., Thirunavukarasu, A., Evison, C., & Zhao, Y. (2021). Fast personal protective equipment detection for real construction sites using deep learning approaches. *Sensors, 21*(10), 3478. https://doi.org/10.3390/s21103478

Wu, J., Cai, N., Chen, W., Wang, H., & Wang, G. (2019). Automatic detection of hardhats worn by construction personnel: A deep learning approach and benchmark dataset. *Automation in Construction, 106*, 102894. https://doi.org/10.1016/j.autcon.2019.102894

Yang, A., Yang, B., Zhang, B., Hui, B., Zheng, B., Yu, B., Li, C., Liu, D., Huang, F., Wei, H., Lin, H., Yang, J., Tu, J., Zhang, J., Yang, J., Yang, J., Zhou, J., Lin, J., Dang, K., … Qiu, Z. (2024). *Qwen2.5 technical report* [Preprint]. arXiv. https://arxiv.org/abs/2412.15115

Zavala, D. (2026, 21 de enero). La construcción es uno de los trabajos más peligrosos en México: los accidentes laborales más comunes. *Expansión Obras*. https://obras.expansion.mx/construccion/2026/01/21/construccion-trabajos-mas-peligrosos-mexico-accidentes

**Repositorio del proyecto:** https://github.com/SantRR/aa3-proyecto-final-equipo-7

</div>

# Anexo A · Infografía {.unnumbered .anexo}

![Infografía del proyecto para un público no técnico.](figuras/infografia.png){width=82%}
